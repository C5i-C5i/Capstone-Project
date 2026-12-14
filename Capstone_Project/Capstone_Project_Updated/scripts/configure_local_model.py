"""Set only the nonsecret model name in the existing local configuration file."""
import argparse
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--model',required=True)
    args=parser.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._:-]{0,100}',args.model): raise SystemExit('Invalid model name')
    paths=[ROOT/'.env',ROOT/'src/survey_agent/.env']
    path=next((p for p in paths if p.is_file()),None)
    if path is None: raise SystemExit('No operator-local .env file found')
    text=path.read_text(encoding='utf-8-sig')
    if any(line.strip().startswith(('OPENAI_MODEL=','OPENAI_MODEL =')) for line in text.splitlines()):
        raise SystemExit('A model is already set; edit that nonsecret setting explicitly')
    # Append the model only; do not rewrite, print or duplicate the key.
    with path.open('a',encoding='utf-8') as output: output.write('\nOPENAI_MODEL='+args.model+'\n')
    print('Configured model:',args.model)
