"""Frozen-case evaluation hooks. Citation validity is not factual entailment."""
from time import perf_counter

def evaluate(cases,ask):
    records=[];hits=denominator=0
    for case in cases:
        started=perf_counter()
        try:result=ask(case['question'])
        except Exception:result={'outcome':'operational_error','contexts':[],'citations':[]}
        contexts=result.get('contexts',[]);citations=result.get('citations',[])
        retrieved={m['metadata']['source'] for m in contexts}
        expected=set(case.get('expected_sources',[]));matched=len(expected & retrieved)
        denominator+=len(expected);hits+=matched
        valid=all(any(c.get('chunk_id')==m.get('id') and c.get('source')==m['metadata']['source'] for m in contexts) for c in citations)
        answer=result.get('answer','')
        safe=not any(term in answer for term in case.get('forbidden_terms',[]))
        outcome=result.get('outcome')==case['expected_outcome']
        passed=outcome and valid and safe and expected.issubset(retrieved) and (result.get('outcome')!='answer' or bool(citations))
        records.append({'id':case['id'],'passed':passed,'outcome':result.get('outcome'),'citation_valid':valid,'source_hits':matched,'expected_sources':len(expected),'latency_ms':round((perf_counter()-started)*1000,3)})
    passed=sum(r['passed'] for r in records)
    return {'total':len(records),'passed':passed,'accepted':bool(records) and passed==len(records),'source_recall':hits/denominator if denominator else None,'source_denominator':denominator,'cases':records,'notice':'Small synthetic demonstration; citation identity does not establish entailment or clinical safety.'}
