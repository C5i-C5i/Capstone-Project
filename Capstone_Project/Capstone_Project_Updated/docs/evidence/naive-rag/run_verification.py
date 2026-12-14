"""Run from repository root with the workspace Python."""
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path.cwd()
for label,args in [('final-rag-tests',['-B','-m','unittest','discover','-s','tests','-p','test_naive_rag*.py']),('final-full-tests',['-B','-m','unittest','discover','-s','tests']),('seed-cli',['naive.py','seed']),('live-ingestion',['naive.py','ingest']),('emergency-cli',['naive.py','ask','Someone collapsed and is not breathing'])]:
    run=subprocess.run([sys.executable,*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'})
    (ROOT/'docs/evidence/naive-rag'/f'{label}.txt').write_text(run.stdout+f'\nActual exit: {run.returncode}\n',encoding='utf-8')
    print(label,'exit',run.returncode,flush=True)
    for line in run.stdout.splitlines():
        if line.startswith(('FAIL:','ERROR:','Ran ','FAILED','OK')):print(line,flush=True)
