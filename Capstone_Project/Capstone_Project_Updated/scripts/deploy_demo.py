"""Execute and retain a real Docker A -> B -> A rollback with exact metric smoke."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'eval')]
from survey_agent.knowledge import load_catalog
from survey_agent.release import source_hash
from evidence import validate
from survey_agent.local_environment import load


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    load(ROOT)
    work=ROOT/'docs/evidence/deploy-work'; work.mkdir(parents=True,exist_ok=True)
    output=work/'outputs'; output.mkdir(exist_ok=True)
    commands=[]; stages=[]; suffix=uuid.uuid4().hex[:8]
    def command(arguments):
        completed=subprocess.run(arguments,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
        # Commands contain only env variable names, never environment values.
        commands.append({'argv':arguments,'exit_code':completed.returncode,'stdout':completed.stdout,'stderr':completed.stderr})
        if completed.returncode: raise RuntimeError('Deployment command failed: '+arguments[0])
        return completed.stdout.strip()
    command([sys.executable,'-B','scripts/prepare_demo.py','--output',str(output)])
    catalog=load_catalog(ROOT/'knowledge/catalog')
    database=ROOT/'data/synthetic.sqlite'
    for version in ('a','b'):
        command(['docker','build','--build-arg','RELEASE_ID=capstone-'+version,'-t','survey-metric-assistant:capstone-'+version,'.'])
        manifest={'release_id':'capstone-'+version,'application_sha256':source_hash(),
            'database_sha256':hashlib.sha256(database.read_bytes()).hexdigest(),'catalog_sha256':catalog['manifest_sha256'],
            'approvals':{d['definition_key']:d['approval'] for d in catalog['definitions']},
            'schema_version':1,'template_version':1,'report_config_sha256':hashlib.sha256((output/'report-config.json').read_bytes()).hexdigest(),
            'base_image':'python:3.14.0-slim-bookworm@sha256:d13fa0424035d290decef3d575cea23d1b7d5952cdf429df8f5542c71e961576'}
        (work/('release-'+version+'.json')).write_text(json.dumps(manifest,indent=2))
    active=None; start=time.monotonic(); interruption=[]
    try:
        for index,version in enumerate(('a','b','a')):
            changed=time.monotonic()
            if active: command(['docker','stop',active]); active=None
            name=f'survey-capstone-{suffix}-{index}'
            image='survey-metric-assistant:capstone-'+version
            arguments=['docker','run','-d','--name',name,'--read-only','--cap-drop=ALL','--security-opt=no-new-privileges',
                '--tmpfs','/tmp:rw,noexec,nosuid,size=16m','-p',f'127.0.0.1:{args.port}:8000',
                '--mount',f'type=bind,source={ROOT / "data"},target=/snapshot,readonly',
                '--mount',f'type=bind,source={ROOT / "knowledge/catalog"},target=/catalog,readonly',
                '--mount',f'type=bind,source={ROOT / "knowledge/catalog"},target=/authority,readonly',
                '--mount',f'type=bind,source={work / ("release-"+version+".json")},target=/release.json,readonly',
                '--mount',f'type=bind,source={output},target=/outputs',
                '-e','SURVEY_RELEASE_MANIFEST=/release.json','-e','SURVEY_APPROVAL_JOURNAL=/authority/events.jsonl',
                '-e',f'SURVEY_PUBLIC_ORIGINS=http://127.0.0.1:{args.port},http://localhost:{args.port}']
            # Pass only an operator-configured replacement key; never embed a key or inspect Config.Env.
            if os.environ.get('OPENAI_API_KEY') and os.environ.get('OPENAI_MODEL'):
                arguments+=['-e','OPENAI_API_KEY','-e','OPENAI_MODEL']
            arguments.append(image)
            command(arguments); active=name
            deadline=time.monotonic()+55; state=None
            while time.monotonic()<deadline:
                state=command(['docker','inspect','--format','{{json .State.Health.Status}}',name])
                if json.loads(state)=='healthy': break
                time.sleep(1)
            if json.loads(state)!='healthy': raise RuntimeError('Container did not become healthy')
            interruption.append(time.monotonic()-changed)
            try: response=urllib.request.urlopen(f'http://127.0.0.1:{args.port}/v1/health',timeout=3)
            except urllib.error.HTTPError as error: response=error
            with response: health=json.load(response)
            smoke=json.loads(command(['docker','exec',name,'python','-B','/app/smoke.py']))
            image_id=command(['docker','inspect','--format','{{.Image}}',name])
            host=json.loads(command(['docker','inspect','--format','{{json .HostConfig}}',name]))
            mounts=json.loads(command(['docker','inspect','--format','{{json .Mounts}}',name]))
            user=command(['docker','inspect','--format','{{.Config.User}}',name])
            # Retain a minimal safe projection, never Config.Env.
            restrictions={'readonly_root':host['ReadonlyRootfs'],'nonroot':user=='10001:10001'}
            for label,target in (('data','/snapshot'),('catalog','/catalog'),('authority','/authority')):
                restrictions['readonly_'+label]=any(m['Destination']==target and not m['RW'] for m in mounts)
            stages.append({'container':name,'image_id':image_id,'container_health':'healthy','health':health,
                'smoke':smoke,'catalog_sha256':smoke['catalog_sha256'],'duplicate_reports':smoke['duplicate_reports'],'restrictions':restrictions})
            print('Verified stage',index+1,health['release_id'],image_id,flush=True)
        record={'kind':'rollback','synthetic':True,'worker_disabled':True,'commands':commands,'stages':stages,
                'duration_seconds':time.monotonic()-start,'transition_seconds':interruption,'active_container':active,'port':args.port}
        validate(record,'rollback')
        path=ROOT/'docs/evidence/rollback.json'; path.write_text(json.dumps(record,indent=2))
        print('Rollback demonstrated:',path,flush=True)
    except Exception:
        (work/'failed-attempt.json').write_text(json.dumps({'commands':commands,'stages':stages},indent=2))
        raise


if __name__=='__main__': main()
