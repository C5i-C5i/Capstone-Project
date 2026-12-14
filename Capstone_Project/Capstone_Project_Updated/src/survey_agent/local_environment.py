"""Optional operator-local config, read only by launchers; never included in images."""
import os
from pathlib import Path
import re

ALLOWED={'OPENAI_API_KEY','OPENAI_MODEL','LOCAL_AGENT_API_KEY','NAIVE_RAG_MODEL','NAIVE_EMBEDDING_MODEL','NAIVE_RAG_INDEX_DIR'}


def load(root,environment=None):
    environment=os.environ if environment is None else environment
    root=Path(root); settings={}
    for path in (root/'.env',root/'src/survey_agent/.env'):
        if not path.is_file(): continue
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            line=line.strip()
            if not line or line.startswith('#'): continue
            if line.startswith('export '): line=line[7:].lstrip()
            key,separator,value=line.partition('='); key=key.strip()
            if key not in ALLOWED or not separator: continue
            value=value.strip()
            if value[:1] in ('"',"'"):
                quote=value[0]
                closing=value.find(quote,1)
                if closing<0 or (value[closing+1:].strip() and not value[closing+1:].strip().startswith('#')):
                    raise ValueError('Invalid quoted local model configuration')
                value=value[1:closing]
            else: value=value.split(' #',1)[0].strip()
            if not value or len(value)>4096 or any(ord(c)<32 for c in value):
                raise ValueError('Invalid local model configuration')
            if key=='OPENAI_MODEL' and not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._:-]{0,100}',value):
                raise ValueError('Invalid local model identifier')
            settings.setdefault(key,value)
    # Validate everything before making any process changes.
    loaded=[]
    for key,value in settings.items():
        if not environment.get(key): environment[key]=value; loaded.append(key)
    return sorted(loaded)  # Names only; values must never become diagnostic output.
