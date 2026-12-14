"""Create an allowlisted demo ZIP; exclude local secrets and operational files."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
KEY=re.compile(rb'sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}')
ROOT_FILES={'README.md','AGENTS.md','Dockerfile','.dockerignore','.gitignore','.env.example','start.py'}


def allowed(relative):
    parts=relative.parts; name=relative.name
    if any(p in ('__pycache__','.git','.venv','dist','runtime','deploy-work') for p in parts): return False
    if name.startswith('.env'): return parts==('.env.example',)
    if len(parts)==1: return name in ROOT_FILES
    top=parts[0]; suffix=relative.suffix.lower()
    # Its external ZIP hash would otherwise refer to the previous archive build.
    if parts==('docs','evidence','archive-verification.json'): return False
    if top in ('src','scripts','eval'): return suffix=='.py' and 'artifacts' not in parts
    if top=='tests': return suffix in ('.py','.md','.json')
    if top=='specs': return suffix=='.md'
    if top=='contracts': return suffix in ('.json','.md')
    if top=='docs': return suffix in ('.md','.json','.txt','.html')
    if top=='.agents': return len(parts)>2 and parts[1]=='skills' and suffix=='.md'
    if top=='knowledge': return suffix in ('.json','.jsonl')
    if top=='data': return parts==('data','synthetic.sqlite')
    if top=='.github': return suffix in ('.yml','.yaml')
    return False


def build(root,output):
    root=Path(root).resolve(); output=Path(output).resolve(); entries=[]
    for path in sorted(root.rglob('*')):
        relative=path.relative_to(root)
        if not allowed(relative) or not path.is_file(): continue
        if (not path.resolve().is_relative_to(root) or path.is_symlink() or
            any(parent.is_symlink() or parent.is_junction() for parent in path.parents if parent.is_relative_to(root) and parent!=root)):
            raise ValueError('Archive input may not be a symlink')
        data=path.read_bytes()
        if KEY.search(data): raise ValueError('Key-shaped secret detected in '+str(relative))
        if relative==Path('.env.example') and b'replace_with_your_new_key' not in data:
            raise ValueError('Only a placeholder .env.example may be distributed')
        entries.append((relative.as_posix(),data))
    if not entries: raise ValueError('No demo files selected')
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix='.demo-',suffix='.zip',dir=output.parent)
    import os
    os.close(fd)
    try:
        with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED) as archive:
            for name,data in entries: archive.writestr(name,data)
            archive.writestr('ARCHIVE-MANIFEST.json',json.dumps({name:hashlib.sha256(data).hexdigest() for name,data in entries},indent=2))
        os.replace(temp,output)
    finally: Path(temp).unlink(missing_ok=True)
    return {'archive':str(output),'files':len(entries),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'secret_files_included':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output',default=str(ROOT/'dist/capstone-demo.zip'))
    args=parser.parse_args(); print(json.dumps(build(ROOT,args.output),indent=2))
