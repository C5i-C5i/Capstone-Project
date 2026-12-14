"""Exactly one raw-question embedding and one unfiltered top-four vector query."""
import math
from .embeddings import validate_vectors

def retrieve(question,collection,embedder):
    if not isinstance(question,str) or not question.strip() or len(question)>4000:
        raise ValueError('Enter a policy question of at most 4000 characters.')
    count=collection.count()
    if not count:raise ValueError('The index is empty. Run synthetic ingestion first.')
    vectors=embedder.embed([question])
    validate_vectors(vectors,1)
    try:
        response=collection.query(query_embeddings=vectors,n_results=min(4,count),
                                  include=['documents','metadatas','distances'])
        identifiers=response['ids'][0];texts=response['documents'][0]
        metadata=response['metadatas'][0];distances=response['distances'][0]
        if not identifiers or len(identifiers)>4 or len({len(identifiers),len(texts),len(metadata),len(distances)})!=1:raise ValueError()
        results=[]
        for i,(identifier,text,meta,distance) in enumerate(zip(identifiers,texts,metadata,distances),1):
            if not isinstance(text,str) or not text.strip() or meta.get('synthetic') is not True:raise ValueError()
            if type(distance) not in (int,float) or not math.isfinite(distance) or not -0.00001<=distance<=2.00001:raise ValueError()
            results.append({'source_id':'S'+str(i),'id':identifier,'text':text,'metadata':dict(meta),
                            'distance':float(distance),'similarity':1-float(distance)})
        return results
    except Exception:
        raise ValueError('Vector retrieval failed or returned invalid synthetic evidence. No fallback was used.') from None

