"""One live public chat request, checked against independent synthetic expectations."""
import json
from pathlib import Path
import sys
import time
import unittest
import urllib.error
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
from behavior_support import check_bundle,read_only
from contract_support import SchemaChecks,answer_contract


if __name__=='__main__':
    base='http://127.0.0.1:8765'
    plans=json.loads((ROOT/'docs/evidence/deploy-work/outputs/smoke-expected.json').read_text())
    selected=plans[0]
    payload={'question':'What was the completion rate for Survey 1 in September 2026?',
             'context':selected['parameters']['scope']}
    request=urllib.request.Request(base+'/v1/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Origin':base})
    started=time.monotonic(); record={'synthetic':True,'kind':'single_live_chat_smoke','configured_model':'gpt-6-luna','requests':1}
    try:
        with urllib.request.urlopen(request,timeout=35) as response:
            status=response.status; answer=json.load(response)
        answer_contract(SchemaChecks(),answer)
        reference=read_only(ROOT/'data/synthetic.sqlite')
        try: check_bundle(unittest.TestCase(),answer['bundle'],selected['expected'],reference)
        finally: reference.close()
        record.update(http_status=status,outcome=answer['outcome'],exact=True,request_id=answer['request_id'])
    except urllib.error.HTTPError as error:
        # Provider exceptions, keys and headers are never printed or recorded.
        with error:
            payload=json.load(error)
            record.update(http_status=error.code,outcome=payload.get('outcome'),category=payload.get('category'),exact=False)
    except Exception as error:
        record.update(exact=False,category=type(error).__name__)
    record['client_seconds']=time.monotonic()-started
    target=ROOT/'docs/evidence/live-chat-smoke.json'; target.write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))
    raise SystemExit(0 if record['exact'] else 1)
