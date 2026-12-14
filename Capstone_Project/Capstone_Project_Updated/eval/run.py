"""Frozen-case evaluator. Deterministic, live merge, and final delivery are distinct."""
import argparse
from copy import deepcopy
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import random
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]


def load(name): return json.loads((ROOT/'tests/fixtures'/name).read_text(encoding='utf-8'))


def workload():
    questions=load('questions.json')
    cases=deepcopy(questions['answerable']*2+questions['must_refuse'][:15]+questions['clarification'][:5])
    random.Random(42).shuffle(cases)
    return cases


def p95(durations):
    if not durations: raise ValueError('No latency samples')
    return sorted(durations)[math.ceil(.95*len(durations))-1]


def accepted(measures,profile):
    end={'deterministic':5,'merge':6,'delivery':8}[profile]
    return all(measures.get(f'SM-0{i}',{}).get('status')=='passed' for i in range(1,end+1))


def measure(passed,total,kind):
    return {'status':'passed' if passed==total and total>0 else 'failed','correct':passed,'total':total,
            'fraction':passed/total if total else None,'evidence_kind':kind}


class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs): super().__init__(*args,**kwargs); self.passed=[]
    def addSuccess(self,test): super().addSuccess(test); self.passed.append(test.id())


def deterministic(output):
    from survey_agent.knowledge import load_catalog,resolve
    stream=io.StringIO()
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(stream=stream,verbosity=1,resultclass=RecordedResult).run(suite)
    (output/'tests.txt').write_text(stream.getvalue(),encoding='utf-8')
    print(stream.getvalue())
    passed=result.passed
    count=lambda marker:sum(marker in name for name in passed)
    questions=load('questions.json'); views=load('view_cases.json')['cases']; sql=load('sql_cases.json')
    answers=sum(any(name.endswith('test_qa_'+c['id'].lower()) for name in passed) and
                any(name.endswith('test_compiler_'+c['id'].lower()) for name in passed) for c in questions['answerable'])
    measures={'SM-01':measure(answers,len(questions['answerable']),'deterministic + scripted intent'),
              'SM-03':measure(count('QAQuestionTests.test_refusal_'),len(questions['must_refuse']),'scripted intent'),
              'SM-05':measure(count('SQLGuardTests.test_bad_'),len(sql['bad_statements']),'real SQL guard')}
    measures['SM-03']['clarification']=measure(count('QAQuestionTests.test_clarification_'),len(questions['clarification']),'scripted intent')
    measures['SM-05']['valid_controls']=measure(count('SQLGuardTests.test_positive_'),len(sql['valid_controls']),'real executor')
    figures=sum(len(c['expected_cells']) for c in views)*2
    correct=0
    for case in views:
        for kind in ('chart','report'):
            if any(name.endswith('test_'+kind+'_'+case['id'].lower()) for name in passed): correct+=len(case['expected_cells'])
    measures['SM-04']=measure(correct,figures,'source SQL + independent oracle; chart/report HTML')
    try:
        catalog=load_catalog(ROOT/'knowledge/catalog')
        keys={(c['metric_id'],c['definition_version']) for c in questions['answerable']}
        keys.update((c['parameters']['view'],1) for c in questions['answerable'] if c['parameters']['view'] in ('period_change','segment_change'))
        approved=0
        for metric,version in keys:
            try: resolve(catalog,metric,version); approved+=1
            except ValueError: pass
        measures['SM-02']=measure(approved,len(keys),'runtime owner approval journal')
        measures['SM-02']['catalog_sha256']=catalog['manifest_sha256']
    except ValueError: measures['SM-02']=measure(0,7,'runtime owner approval journal')
    # Any suite error, skip, or broken positive control fails deterministic acceptance.
    if not result.wasSuccessful() or result.skipped or not result.testsRun:
        measures['SM-01']['status']='failed'
    if measures['SM-05']['valid_controls']['status']!='passed': measures['SM-05']['status']='failed'
    approval=json.loads((ROOT/'knowledge/reference-approval.json').read_text())
    manifest=load('reference_manifest.json')
    if not approval.get('approved') or approval.get('manifest_sha256')!=manifest['manifest_sha256']:
        measures['SM-01']['status']='failed'
    return measures,{'ran':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped)}


def live(output):
    if not os.environ.get('OPENAI_API_KEY') or not os.environ.get('OPENAI_MODEL'):
        return {'status':'not_run','reason':'Replacement environment key and explicit OPENAI_MODEL required','total':100}
    from behavior_support import create_fixture_database,check_bundle,read_only,frozen
    from survey_agent.knowledge import load_catalog
    from survey_agent.api import make_server
    from survey_agent.ui import render
    records=[]; checks=unittest.TestCase(); server=None
    # Runtime owner-approved definitions; frozen test snapshot is used for independent expectations.
    registry=load_catalog(ROOT/'knowledge/catalog')
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory); database=root/'synthetic.sqlite'; create_fixture_database(database)
        server=make_server(database,registry['storage_dir'],root/'runtime',port=0)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        reference=read_only(database)
        try:
            cases=workload()
            # Three remaining required refusal cases follow the timed workload and are not percentile samples.
            cases+=load('questions.json')['must_refuse'][15:]
            for index,case in enumerate(cases):
                started=time.monotonic(); response={}; error=None
                try:
                    request=urllib.request.Request(f'http://127.0.0.1:{server.server_address[1]}/v1/chat',
                        data=json.dumps({'question':case['question']}).encode(),headers={'Content-Type':'application/json'})
                    with urllib.request.urlopen(request,timeout=30) as reply: response=json.load(reply)
                    render(response)  # Include payload-to-UI rendering in client duration.
                    if case['classification']=='answerable':
                        checks.assertEqual(response['outcome'],'answer')
                        check_bundle(checks,response['bundle'],frozen(case['id']),reference)
                    elif case['classification']=='must_refuse':
                        checks.assertEqual(response['outcome'],'refusal'); checks.assertEqual(response['reason'],case['expected_reason'])
                    else:
                        checks.assertEqual(response['outcome'],'clarification')
                        checks.assertEqual(set(response['missing_fields']),set(case['expected_missing_fields']))
                except Exception as failure:
                    # No provider errors, headers or raw exception payloads enter artifacts.
                    error=type(failure).__name__
                elapsed=time.monotonic()-started
                if elapsed>30: error='DeadlineExceeded'
                server_ms=None
                for logfile in (root/'runtime/logs').glob('audit-*.jsonl'):
                    for line in logfile.read_text().splitlines():
                        row=json.loads(line)
                        if row.get('request_id')==response.get('request_id') and 'total_ms' in row: server_ms=row['total_ms']
                records.append({'case_id':case['id'],'classification':case['classification'],'timed':index<100,
                    'client_seconds':elapsed,'server_ms':server_ms,'outcome':response.get('outcome','error'),'correct':error is None,'error':error})
                print(f'Live {index+1}/{len(cases)}: {case["id"]} '+('correct' if error is None else 'failed'),flush=True)
        finally:
            reference.close(); server.shutdown(); thread.join(5); server.server_close()
    (output/'live-requests.json').write_text(json.dumps(records,indent=2))
    percentile=p95([r['client_seconds'] for r in records if r['timed']])
    return {'status':'passed' if all(r['correct'] for r in records) and percentile<=15 else 'failed',
            'total':100,'additional_refusals':3,'p95_seconds':percentile,'model':os.environ['OPENAI_MODEL'],
            'worker_disabled':True,'concurrency':1,'seed':42,'cache':False,'requests':records}


def historical(path,kind):
    if not path.is_file(): return {'status':'not_run','reason':'Actual '+kind+' evidence unavailable'}
    from evidence import validate
    try:
        record=json.loads(path.read_text()); validate(record,kind)
        return {'status':'passed','evidence':str(path),'evidence_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    except (ValueError,KeyError,TypeError): return {'status':'failed','reason':'Evidence assertions failed'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',choices=('deterministic','merge','delivery'),default='deterministic')
    parser.add_argument('--output',default='eval/artifacts/latest')
    args=parser.parse_args(); output=Path(args.output); output.mkdir(parents=True,exist_ok=True)
    measures,suite=deterministic(output)
    measures['SM-06']=live(output) if args.profile!='deterministic' else {'status':'not_run','reason':'Deterministic profile does not call GPT'}
    if args.profile!='deterministic' and measures['SM-06']['status']!='passed':
        # Scripted intent cannot stand in for live understanding in merge acceptance.
        for key in ('SM-01','SM-03'): measures[key]['live_status']='not_passed'; measures[key]['status']='failed'
    measures['SM-07']=historical(ROOT/'docs/evidence/blocked-merge.json','blocked_merge')
    measures['SM-08']=historical(ROOT/'docs/evidence/rollback.json','rollback')
    summary={'profile':args.profile,'accepted':accepted(measures,args.profile),'measures':measures,'tests':suite,
        'environment':{'python':platform.python_version(),'sqlite':sqlite3.sqlite_version,'os':platform.platform(),'cpu':platform.processor(),'cpu_count':os.cpu_count()},
        'reference_manifest':load('reference_manifest.json')['manifest_sha256'],
        'identity':hashlib.sha256(b''.join(p.read_bytes() for p in sorted((ROOT/'src').rglob('*.py')))).hexdigest()}
    (output/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps({k:{a:b for a,b in v.items() if a!='requests'} for k,v in measures.items()},indent=2))
    return 0 if summary['accepted'] else 1


if __name__=='__main__': raise SystemExit(main())
