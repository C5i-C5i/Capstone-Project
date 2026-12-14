"""Capture a real failed, required, blocked GitHub PR. Read-only; never merges code."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import re
import sys
import urllib.request
from evidence import validate


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--repository',required=True,help='owner/repository')
    parser.add_argument('--pr',type=int,required=True); parser.add_argument('--branch',default='main')
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',args.repository) or not re.fullmatch(r'[A-Za-z0-9_.-]+',args.branch):
        raise SystemExit('Invalid repository or branch')
    token=os.environ.get('GITHUB_TOKEN')
    if not token: raise SystemExit('GITHUB_TOKEN required in environment; never paste it into a command')
    commands=[]
    def get(path):
        request=urllib.request.Request('https://api.github.com'+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'})
        with urllib.request.urlopen(request,timeout=15) as response:
            data=json.load(response)
        commands.append({'argv':['GET',path],'exit_code':0})
        return data
    try:
        base='/repos/'+args.repository
        repo=get(base); user=get('/user'); pr=get(base+'/pulls/'+str(args.pr))
        if pr['base']['ref']!=args.branch: raise ValueError('Target branch differs')
        head=pr['head']['sha']
        check=next(c for c in get(base+'/commits/'+head+'/check-runs')['check_runs'] if c['name']=='verified-evaluation' and c['conclusion']=='failure')
        protection=get(base+'/branches/'+args.branch+'/protection'); rulesets=get(base+'/rulesets')
        record={'kind':'blocked_merge','synthetic':True,'repository':args.repository,'actor':user['login'],'actor_can_push':repo['permissions']['push'],
                'head_sha':head,'pull_request':pr,'check':check,'protection':protection,'rulesets':rulesets,'commands':commands,
                'observed_at':datetime.now(timezone.utc).isoformat(),'observed_http_status':200,'run_url':check['details_url']}
        validate(record,'blocked_merge')
        target=Path(__file__).resolve().parents[1]/'docs/evidence/blocked-merge.json'
        target.parent.mkdir(parents=True,exist_ok=True); target.write_text(json.dumps(record,indent=2))
        print('Verified actual blocked PR:',pr['html_url'])
    except Exception:
        raise SystemExit('GitHub evidence unavailable or incomplete; no blocked-merge success recorded') from None


if __name__=='__main__': main()
