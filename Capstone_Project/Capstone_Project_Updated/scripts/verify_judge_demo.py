"""Actual HTTP, independent-record and distribution checks for the existing prototype."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests'),str(ROOT/'scripts')]
from behavior_support import check_bundle,read_only
from contract_support import SchemaChecks,report_contract
from reference_oracle import expected_cells,load as fixture
from test_behavior_views import check_html
from survey_agent import charts,reports
from survey_agent.api import make_server
from survey_agent.knowledge import load_catalog,resolve
from survey_agent.local_environment import load
from package_demo import build as package


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--live',action='store_true',help='Five live calls; run only after owner confirms key rotation')
    parser.add_argument('--output',default='docs/evidence/judge-current')
    args=parser.parse_args(); output=ROOT/args.output; output.mkdir(parents=True,exist_ok=True)
    if args.live: load(ROOT)
    else:
        for name in ('OPENAI_API_KEY','OPENAI_MODEL'): os.environ.pop(name,None)
    os.environ.pop('SURVEY_RELEASE_MANIFEST',None)
    database=ROOT/'data/synthetic.sqlite'; before=hashlib.sha256(database.read_bytes()).hexdigest()
    reference=read_only(database)
    tables={name:[dict(r) for r in reference.execute('SELECT * FROM '+name)] for name in ('invitations','responses','questions','answers','surveys','regions')}
    source={'tables':tables}; checks=unittest.TestCase()
    record={'date':'2026-11-11','synthetic':True,'profile':'five_live_demo_cases' if args.live else 'offline_http_demo',
            'database_sha256':before,'http':[],'live':[],'p95':'not measured; this is not the approved 100-request workload'}
    catalog=load_catalog(ROOT/'knowledge/catalog')
    record['approved_versions']=[resolve(catalog,d['metric_id'],d['version'])['definition_key'] for d in catalog['definitions']]
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        server=make_server(database,catalog['storage_dir'],root/'runtime',port=0)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        base=f'http://127.0.0.1:{server.server_address[1]}'
        def fetch(path,data=None,content='application/x-www-form-urlencoded',origin=None):
            headers={'Origin':origin or base}
            if data is not None: headers['Content-Type']=content
            request=urllib.request.Request(base+path,data=data,headers=headers)
            try: response=urllib.request.urlopen(request,timeout=35)
            except urllib.error.HTTPError as error: response=error
            with response: return response.status,dict(response.headers),response.read().decode()
        try:
            for path in ('/','/?survey=1&month=2026-08&region=north','/guided?case=completion&survey=1&month=2026-09',
                         '/guided?case=satisfaction&survey=1&month=2026-09','/guided?case=comparison&survey=1&month=2026-09',
                         '/guided?case=refusal','/guided?case=unknown','/?month=2027-01'):
                status,headers,html=fetch(path)
                expected=400 if 'unknown' in path or '2027-01' in path else 200
                checks.assertEqual(status,expected); checks.assertIn('SYNTHETIC DATA',html)
                if expected==200: checks.assertIn('Prototype',html)
                record['http'].append({'path':path,'http_status':status,'passed':True})
                if path=='/': (output/'overview.html').write_text(html,encoding='utf-8')
                if 'case=completion' in path: (output/'guided-answer.html').write_text(html,encoding='utf-8')
            status,headers,html=fetch('/ask',urlencode({'question':'Completion rate?','survey':'1','month':'2026-09','region':'all'}).encode(),origin='https://synthetic-attacker.invalid')
            checks.assertEqual(status,403); record['foreign_origin_denied']=True
            if not args.live:
                status,headers,html=fetch('/ask',urlencode({'question':'Completion rate?','survey':'1','month':'2026-09','region':'all'}).encode())
                checks.assertEqual(status,503); checks.assertIn('Chat is not configured',html)
                record['offline_chat_error_explained']=True
            if args.live:
                questions=fixture('questions.json')
                chosen=[questions['answerable'][2],questions['answerable'][4],next(c for c in questions['answerable'] if c['parameters']['view']=='period_change'),
                        next(c for c in questions['must_refuse'] if c['expected_reason']=='causal_claim'),questions['clarification'][0]]
                for case in chosen:
                    started=time.monotonic(); category=None
                    status,headers,raw=fetch('/v1/chat',json.dumps({'question':case['question']}).encode(),'application/json')
                    response=json.loads(raw)
                    try:
                        checks.assertEqual(status,200)
                        if case['classification']=='answerable':
                            checks.assertEqual(response['outcome'],'answer')
                            check_bundle(checks,response['bundle'],expected_cells(source,case['metric_id'],case['parameters']),reference)
                        elif case['classification']=='must_refuse':
                            checks.assertEqual(response['outcome'],'refusal'); checks.assertEqual(response['reason'],case['expected_reason'])
                        else:
                            checks.assertEqual(response['outcome'],'clarification'); checks.assertEqual(set(response['missing_fields']),set(case['expected_missing_fields']))
                    except (AssertionError,KeyError): category=response.get('category','verification_mismatch')
                    row={'case_id':case['id'],'classification':case['classification'],'http_status':status,'outcome':response.get('outcome'),
                         'passed':category is None,'category':category,'seconds':time.monotonic()-started}
                    record['live'].append(row); print('Live demo',case['id'],row['outcome'],'passed' if row['passed'] else 'FAILED',flush=True)
            connection=read_only(database); catalog['audit_dir']=str(root/'audit')
            params={'view':'grouped','scope':{'survey':1,'period':{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'}},'group_by':['region']}
            try:
                chart=charts.build(connection,catalog,'completion_rate',params)
                report=reports.generate(connection,catalog,'completion_rate',params,root/'reports','2026-11-11T00:00:00Z',report_period=params['scope']['period'],origin='manual_backfill')
                expected=expected_cells(source,'completion_rate',params)
                for bundle in (chart['bundle'],report['provenance']['bundle']): check_bundle(checks,bundle,expected,reference)
                check_html(checks,chart['html'],chart['bundle']); check_html(checks,report['html'],report['provenance']['bundle'])
                report_contract(SchemaChecks(),report['manifest'],report['provenance'])
                (output/'sample-report.html').write_text(report['html'],encoding='utf-8')
                record['chart_report_independent_parity']={'figures_each':len(expected),'passed':True}
            finally: connection.close()
        finally: server.shutdown(); thread.join(5); server.server_close()
    reference.close()
    checks.assertEqual(before,hashlib.sha256(database.read_bytes()).hexdigest()); record['database_unchanged']=True
    if shutil.which('git'):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'.gitignore').write_bytes((ROOT/'.gitignore').read_bytes())
            subprocess.run(['git','-C',str(root),'init','--quiet'],check=True,capture_output=True)
            policies={}
            for path,expected in (('.env',True),('src/survey_agent/.env',True),('.env.local',True),('.env.example',False),('dist/capstone-demo.zip',True)):
                result=subprocess.run(['git','-C',str(root),'check-ignore','--no-index','--quiet',path],capture_output=True)
                ignored=result.returncode==0; checks.assertEqual(ignored,expected); policies[path]=ignored
            record['git_ignore_policy_in_disposable_repo']=policies
    record['actual_repository_history']='unavailable; no Git metadata initialized' if not (ROOT/'.git').exists() else 'not audited by this command'
    record['passed']=all(r['passed'] for r in record['http']+record['live'])
    record['model']=os.environ.get('OPENAI_MODEL') if args.live else 'not called'
    (output/'verification.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in record.items() if k not in ('http','live','git_ignore_policy_in_disposable_repo')},indent=2))
    return 0 if record['passed'] else 1


if __name__=='__main__': raise SystemExit(main())
