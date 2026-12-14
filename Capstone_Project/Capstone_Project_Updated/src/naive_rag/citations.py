"""Bind citation identifiers to retrieved chunks; never invent source metadata."""
import json
from pathlib import Path
import re
from survey_agent.validation import check

INSUFFICIENT="I don't have enough information in the retrieved synthetic policies to answer this question."

def attach(response,matches):
    schema=json.loads((Path(__file__).resolve().parents[2]/'contracts/naive-rag.schema.json').read_text(encoding='utf-8'))
    try:check(response,schema['$defs']['Generation'])
    except Exception:raise ValueError('Generation returned an invalid citation response.') from None
    known={m['source_id']:m for m in matches}
    declared=response['source_ids'];answer=response['answer']
    tags=re.findall(r'\[S[^\]]*\]',answer)
    expected={'['+identifier+']' for identifier in declared}
    if set(tags)!=expected or any(identifier not in known for identifier in declared):
        raise ValueError('Answer references a source outside the retrieved evidence.')
    if not declared and answer!=INSUFFICIENT:
        raise ValueError('Unsupported uncited response; no answer was published.')
    citations=[]
    for identifier in declared:
        item=known[identifier];metadata=item['metadata']
        if metadata.get('synthetic') is not True:raise ValueError('Non-synthetic citation is not permitted.')
        citations.append({'source_id':identifier,'chunk_id':item['id'],'source':metadata['source'],
                          'title':metadata['title'],'version':metadata['version'],'locator':metadata['locator'],
                          'excerpt':item['text'][:1000]})
    return {'answer':answer,'source_ids':list(declared),'citations':citations}

