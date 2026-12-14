"""One sanitized adapter diagnostic inside the running container; never dumps errors/keys."""
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
SOURCE='''
import json
import urllib.error
from survey_agent.model import propose_from_environment,http_transport,ModelFailure
from survey_agent.knowledge import load_catalog
catalog=load_catalog('/catalog')
metadata=[{k:d[k] for k in ('metric_id','display_name','meaning','allowed_filters','allowed_dimensions','time_semantics')} for d in catalog['definitions']]
def transport(*args):
    try: return http_transport(*args)
    except urllib.error.HTTPError as error:
        try:
            body=json.loads(error.read()); details=body.get('error',{})
        except Exception: details={}
        message=str(details.get('message','') if isinstance(details,dict) else details).lower()
        flags=[word for word in ('json','format','unsupported','max_output','reasoning','quota','billing','model','parameter','token','store','input','instructions','stream','temperature','deprecated') if word in message]
        code=details.get('code'); param=details.get('param')
        allowed=('insufficient_quota','rate_limit_exceeded','invalid_api_key','model_not_found','unsupported_parameter','unsupported_value','invalid_parameter')
        print(json.dumps({'provider_http_status':error.code,'provider_code':code if code in allowed else 'other',
            'parameter':param if param in ('model','max_output_tokens','text.format','text.format.type','reasoning.effort') else None,'message_categories':flags}))
        raise OSError('Provider request rejected') from None
    except Exception as error:
        print(json.dumps({'connection_error_type':type(error).__name__}))
        raise OSError('Connection failed') from None
try:
    result=propose_from_environment('What was the completion rate for Survey 1 in September 2026?',metadata,transport=transport,timeout=25)
    print(json.dumps({'adapter_valid':True,'action':result['action']}))
except ModelFailure as error: print(json.dumps({'adapter_valid':False,'category':error.category}))
'''
if __name__=='__main__':
    if '--local' in sys.argv:
        sys.path.insert(0,str(ROOT/'src'))
        from survey_agent.local_environment import load
        load(ROOT)
        exec(SOURCE.replace("load_catalog('/catalog')",'load_catalog('+repr(str(ROOT/'knowledge/catalog'))+')'))
        raise SystemExit(0)
    record=json.loads((ROOT/'docs/evidence/rollback.json').read_text())
    result=subprocess.run(['docker','exec','-i',record['active_container'],'python','-B','-'],input=SOURCE,
        capture_output=True,text=True,timeout=35)
    print(result.stdout.strip())
    if result.returncode: raise SystemExit('Diagnostic could not execute; raw output withheld')
