"""Read-only API model-access probe with sanitized output and no key disclosure."""
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from survey_agent.local_environment import load
from survey_agent.model import NoRedirect

if __name__=='__main__':
    load(ROOT)
    model=os.environ.get('OPENAI_MODEL'); key=os.environ.get('OPENAI_API_KEY')
    if not model or not key: raise SystemExit('Local key/model configuration is missing')
    request=urllib.request.Request('https://api.openai.com/v1/models/'+model,headers={'Authorization':'Bearer '+key})
    try:
        with urllib.request.build_opener(NoRedirect()).open(request,timeout=20) as response:
            record=json.load(response)
        print(json.dumps({'model':model,'accessible':record.get('id')==model}))
    except urllib.error.HTTPError as error:
        print(json.dumps({'model':model,'accessible':False,'http_status':error.code})); raise SystemExit(1)
    except Exception:
        print(json.dumps({'model':model,'accessible':False,'category':'connection_failed'})); raise SystemExit(1)
