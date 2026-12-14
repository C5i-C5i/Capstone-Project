"""One raw question, one vector search, one generation request."""
from time import perf_counter
from uuid import uuid4
from .safety import assess
from .embeddings import Embedder
from .indexing import open_index
from .retrieval import retrieve
from .generation import generate
from .citations import INSUFFICIENT
from .tracing import write_trace

def ask(question,settings,embedder=None,collection=None,transport=None,trace_path=None):
    started=perf_counter();request_id=uuid4().hex;timings={};owned=None
    def finish(result):
        timings['total']=round((perf_counter()-started)*1000,3)
        result.update(request_id=request_id,latency_ms=timings,synthetic=True)
        if trace_path is not None:
            try:write_trace(trace_path,{'request_id':request_id,'stage':'request','duration_ms':timings['total'],'outcome':result['outcome']})
            except OSError:result['trace_status']='unavailable'
        return result
    boundary=assess(question)
    if boundary:return finish(boundary)
    try:
        settings.require_provider()
        if collection is None:
            collection,_=open_index(settings);owned=collection
        t=perf_counter();contexts=retrieve(question,collection,embedder or Embedder(settings,transport=transport))
        timings['retrieval']=round((perf_counter()-t)*1000,3)
        t=perf_counter();answer=generate(question,contexts,settings,transport=transport)
        timings['generation']=round((perf_counter()-t)*1000,3)
        return finish({**answer,'contexts':contexts,'outcome':'insufficient_evidence' if answer['answer']==INSUFFICIENT else 'answer'})
    except Exception:
        return finish({'outcome':'operational_error','answer':'Document answering is unavailable. Check private model configuration and ingest the reviewed synthetic corpus. No fallback answer was generated.','contexts':[],'citations':[]})
    finally:
        if owned is not None:owned.close()
