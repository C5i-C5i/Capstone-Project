"""Apply the owner's explicit approval to an exact, already-reviewed draft catalog."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from survey_agent.knowledge import load_catalog,approve

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--catalog',default='knowledge/catalog')
    parser.add_argument('--expected-catalog',required=True)
    parser.add_argument('--confirm-owner-approval',action='store_true',required=True)
    args=parser.parse_args()
    catalog=load_catalog(args.catalog)
    if catalog['manifest_sha256']!=args.expected_catalog:
        raise SystemExit('Catalog changed; fresh owner review required')
    for definition in list(catalog['definitions']):
        catalog=approve(catalog,definition['metric_id'],definition['version'],'capstone-data-owner',definition['definition_sha256'],True)
        print('Approved',definition['definition_key'],definition['definition_sha256'])
    print('Approved catalog:',catalog['manifest_sha256'])
