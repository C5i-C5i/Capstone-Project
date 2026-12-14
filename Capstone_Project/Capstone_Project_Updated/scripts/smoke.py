"""Actual container compiler/guard/SQL smoke against independent precomputed expectations."""
import hashlib
import json
from pathlib import Path
import sqlite3
from survey_agent.compiler import compute
from survey_agent.knowledge import load_catalog
from survey_agent.reports import run_due,validate_config


def main():
    root=Path('/outputs'); catalog=load_catalog('/catalog'); catalog['audit_dir']=str(root/'logs')
    connection=sqlite3.connect('file:/snapshot/synthetic.sqlite?mode=ro',uri=True)
    reference=sqlite3.connect('file:/snapshot/synthetic.sqlite?mode=ro',uri=True); reference.row_factory=sqlite3.Row
    fields=('definition_key','scope','dimensions','result'); figures=[]; snapshot=None
    try:
        plans=json.loads((root/'smoke-expected.json').read_text())
        for plan in plans:
            bundle=compute(connection,plan['metric_id'],plan['parameters'],catalog)
            projection=lambda values:sorted(json.dumps({k:f[k] for k in fields},sort_keys=True) for f in values)
            assert projection(bundle['figures'])==projection(plan['expected'])
            for query in bundle['queries']:
                rows=[dict(r) for r in reference.execute(query['sql'],query['bound_values'])]
                assert len(rows)==len(query['operand_rows'])
                for row,declared in zip(rows,query['operand_rows']):
                    assert all(row[k]==v for k,v in declared['operands'].items())
            figures.extend({k:f[k] for k in fields} for f in bundle['figures']); snapshot=bundle['snapshot']
        config=json.loads((root/'report-config.json').read_text()); validate_config(catalog,config)
        run_due(connection,catalog,config,root/'reports','2026-10-01T00:05:00Z')
        second=run_due(connection,catalog,config,root/'reports','2026-10-01T00:05:00Z')
        assert second['duplicates']==1 and not second['failures']
        try: reference.execute('DELETE FROM answers')
        except sqlite3.OperationalError: pass
        else: raise AssertionError('Serving database writable')
        print(json.dumps({'passed':True,'cases':len(plans),'figures':figures,'snapshot':snapshot,
                          'duplicate_reports':second['duplicates'],'catalog_sha256':catalog['manifest_sha256']}))
    finally: connection.close(); reference.close()


if __name__=='__main__': main()
