"""Run this file directly from VS Code or a terminal to start the local workspace."""
from pathlib import Path
import sys
import os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from src.survey_agent.api import make_server
from src.survey_agent.local_environment import load

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--port',type=int,default=None)
    parser.add_argument('--offline',action='store_true',help='Do not load credentials; use dashboard and guided examples only')
    parser.add_argument('--rag',action='store_true',help='Launch the synthetic document Streamlit UI')
    args=parser.parse_args()
    if args.rag:
        if args.offline:parser.error('--rag requires provider configuration; offline mode is survey-only')
        import subprocess
        interpreter=ROOT/'.venv/Scripts/python.exe'
        raise SystemExit(subprocess.call([str(interpreter) if interpreter.is_file() else sys.executable,'-m','streamlit','run',str(ROOT/'streamlit_app.py'),'--server.address','127.0.0.1','--server.port',str(args.port if args.port is not None else 8501)],cwd=ROOT))
    if args.offline:
        for name in ('OPENAI_API_KEY','OPENAI_MODEL'): os.environ.pop(name,None)
    else: load(ROOT)
    server=make_server(ROOT/'data/synthetic.sqlite',ROOT/'knowledge/catalog',ROOT/'data/runtime',port=args.port if args.port is not None else 8000)
    print(f'AI-Powered Data Agent: http://127.0.0.1:{server.server_address[1]}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
