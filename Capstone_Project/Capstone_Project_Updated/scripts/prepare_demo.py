"""Prepare independently checked synthetic smoke expectations and a pinned monthly report."""
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
from reference_oracle import expected_cells
from survey_agent.knowledge import load_catalog
from survey_agent.reports import prepare_config,run_due


def prepare(output):
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    connection=sqlite3.connect((ROOT/'data/synthetic.sqlite').as_uri()+'?mode=ro',uri=True)
    connection.row_factory=sqlite3.Row
    try:
        # Independent oracle consumes raw records, not production compiler results.
        fixture={'tables':{name:[dict(row) for row in connection.execute('SELECT * FROM '+name)]
            for name in ('invitations','responses','questions','answers','surveys','regions')}}
        scope={'survey':1,'period':{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'}}
        plans=[]
        for metric,view in (('completion_rate','scalar'),('satisfaction_mean','scalar'),('completion_rate','period_change')):
            params={'view':view,'scope':deepcopy(scope)}
            if view=='period_change': params['baseline_period']={'start':'2026-08-01T00:00:00Z','end':'2026-09-01T00:00:00Z'}
            plans.append({'metric_id':metric,'parameters':params,'expected':expected_cells(fixture,metric,params)})
        (output/'smoke-expected.json').write_text(json.dumps(plans,indent=2))
        catalog=load_catalog(ROOT/'knowledge/catalog'); catalog['audit_dir']=str(output/'logs')
        config=prepare_config(catalog,1)
        (output/'report-config.json').write_text(json.dumps(config,indent=2))
        result=run_due(connection,catalog,config,output/'reports','2026-10-01T00:05:00Z')
        if result['failures']: raise ValueError('Monthly report preparation failed')
        print(json.dumps({'published':len(result['published']),'duplicates':result['duplicates'],'synthetic':True}))
    finally: connection.close()


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--output',default=str(ROOT/'data/runtime'))
    prepare(parser.parse_args().output)
