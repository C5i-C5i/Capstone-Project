"""Deterministic dependency probe; never calls GPT or prints credentials."""
import json
import urllib.error
import urllib.request
import sys
try:
    try: response=urllib.request.urlopen('http://127.0.0.1:8000/v1/health',timeout=1.8)
    except urllib.error.HTTPError as error: response=error
    with response: health=json.load(response)
    checks=health['checks']
    # Container operational health is distinct from model-backed chat readiness.
    required=('service','snapshot','catalog','read_only','outputs','audit')
    sys.exit(0 if all(checks.get(key)=='ok' for key in required) else 1)
except Exception: sys.exit(1)
