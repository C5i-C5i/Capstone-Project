"""Explicit provider embeddings; no local-model or alternate-provider fallback."""
import math
from survey_agent.model import http_transport

def validate_vectors(vectors,expected):
    if not isinstance(vectors,list) or len(vectors)!=expected or not vectors:raise ValueError('Invalid embedding response.')
    dimension=None
    for vector in vectors:
        if not isinstance(vector,list) or not vector or any(type(v) not in (int,float) or not math.isfinite(v) for v in vector):
            raise ValueError('Invalid embedding vector.')
        if not any(v!=0 for v in vector):raise ValueError('Zero embedding vector is not valid for cosine retrieval.')
        dimension=dimension or len(vector)
        if len(vector)!=dimension:raise ValueError('Embedding dimensions do not match.')
    return dimension

class Embedder:
    def __init__(self,settings,transport=None):
        self.settings=settings
        self.transport=transport or http_transport

    def embed(self,texts):
        self.settings.require_provider()
        if not isinstance(texts,list) or not texts or any(not isinstance(t,str) or not t.strip() for t in texts):
            raise ValueError('Embedding input must contain nonempty synthetic text.')
        vectors=[]
        # Small batches stay inside the existing bounded HTTP response reader.
        for start in range(0,len(texts),4):
            batch=texts[start:start+4]
            body={'model':self.settings.embedding_model,'input':batch,'encoding_format':'float'}
            try:
                response=self.transport('https://api.openai.com/v1/embeddings',body,
                    {'Authorization':'Bearer '+self.settings.api_key,'Content-Type':'application/json'},30)
                data=response['data']
                if response.get('model')!=self.settings.embedding_model or len(data)!=len(batch):raise ValueError()
                if sorted(row['index'] for row in data)!=list(range(len(batch))):raise ValueError()
                ordered=[row['embedding'] for row in sorted(data,key=lambda row:row['index'])]
                validate_vectors(ordered,len(batch));vectors.extend(ordered)
            except Exception:
                raise ValueError('Embedding request failed or returned invalid vectors. No fallback was used.') from None
        validate_vectors(vectors,len(texts))
        return vectors

