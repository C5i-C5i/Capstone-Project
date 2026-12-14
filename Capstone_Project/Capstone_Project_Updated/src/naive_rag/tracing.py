"""Content-free stage observations; never persist prompts or credentials."""
import json
from pathlib import Path
ALLOWED={'request_id','stage','duration_ms','outcome','category','chunk_ids','count','snapshot','model'}

def write_trace(path,record):
    safe={key:value for key,value in record.items() if key in ALLOWED}
    target=Path(path)
    if target.is_symlink():raise OSError('Trace target must not be a symbolic link.')
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('a',encoding='utf-8') as handle:
        handle.write(json.dumps(safe,ensure_ascii=True,allow_nan=False)+'\n')
