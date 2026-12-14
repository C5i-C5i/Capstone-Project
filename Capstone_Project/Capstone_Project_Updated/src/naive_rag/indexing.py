"""Immutable complete Chroma generations and atomic active-snapshot selection."""
import hashlib
import json
from pathlib import Path
from .chunking import chunk_documents,VERSION
from .embeddings import Embedder,validate_vectors
from .loading import seed_corpus,load_documents,_atomic_json

class IndexLease:
    def __init__(self,collection,owner):self.collection=collection;self.owner=owner
    def __getattr__(self,name):return getattr(self.collection,name)
    def close(self):self.owner.close()

def _client(settings):
    try:
        import chromadb
        from chromadb.config import Settings
        return chromadb.PersistentClient(path=str(settings.index_dir),settings=Settings(anonymized_telemetry=False))
    except Exception:
        raise ValueError('Chroma is unavailable. Use the approved, tested RAG environment.') from None

def open_index(settings,client=None):
    owner=None
    try:
        path=settings.index_dir/'active.json'
        if path.is_symlink():raise ValueError()
        manifest=json.loads(path.read_text(encoding='utf-8'))
        if manifest['embedding_model']!=settings.embedding_model or manifest['chunker_version']!=VERSION:raise ValueError()
        if client is None:owner=_client(settings);client=owner
        collection=client.get_collection(name=manifest['collection'],embedding_function=None)
        if collection.count()!=manifest['chunks'] or manifest['chunks']<1:raise ValueError()
        return (IndexLease(collection,owner) if owner is not None else collection),manifest
    except Exception:
        if owner is not None:owner.close()
        raise ValueError('No compatible complete index is available. Run synthetic ingestion first.') from None

def ingest(settings,embedder=None,client=None):
    owned=client is None
    client=client or _client(settings)
    try:return _ingest(settings,embedder,client)
    finally:
        if owned:client.close()

def _ingest(settings,embedder,client):
    seed_corpus(settings.corpus_dir)
    documents=load_documents(settings.corpus_dir)
    chunks=chunk_documents(documents)
    if not chunks:raise ValueError('No synthetic chunks are available to index.')
    identity={'ids':[c['id'] for c in chunks],'embedding_model':settings.embedding_model,'chunker_version':VERSION,'size':800,'overlap':150}
    snapshot=hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    client=client or _client(settings)
    try:
        active,manifest=open_index(settings,client)
        if manifest['snapshot']==snapshot and set(active.get(include=[])['ids'])==set(identity['ids']):
            return {**manifest,'reused':True}
    except ValueError:pass
    try:
        vectors=(embedder or Embedder(settings)).embed([c['text'] for c in chunks])
        dimension=validate_vectors(vectors,len(chunks))
        name='naive_'+snapshot[:48]
        collection=client.get_or_create_collection(name=name,embedding_function=None,
            configuration={'hnsw':{'space':'cosine'}},
            metadata={'synthetic':True,'embedding_model':settings.embedding_model,'embedding_dimension':dimension})
        for start in range(0,len(chunks),100):
            batch=chunks[start:start+100]
            collection.upsert(ids=[c['id'] for c in batch],documents=[c['text'] for c in batch],
                              metadatas=[c['metadata'] for c in batch],embeddings=vectors[start:start+100])
        if collection.count()!=len(chunks):raise ValueError()
        manifest={'snapshot':snapshot,'collection':name,'chunks':len(chunks),'documents':len({d['metadata']['source'] for d in documents}),
                  'embedding_model':settings.embedding_model,'embedding_dimension':dimension,'chunker_version':VERSION,
                  'distance':'cosine','synthetic':True}
        _atomic_json(settings.index_dir/'active.json',manifest)
        return {**manifest,'reused':False}
    except Exception:
        raise ValueError('Ingestion failed; the previous complete index remains active. No fallback was used.') from None
