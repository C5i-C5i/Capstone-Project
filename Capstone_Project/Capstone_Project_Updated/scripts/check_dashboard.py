"""Check the actual served dashboard against independent raw-record calculations."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import sqlite3
import sys
import urllib.request
import urllib.error
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
from reference_oracle import expected_cells


class KPIParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.metric=None; self.capture=False; self.values={}; self.charts=0
    def handle_starttag(self,tag,attributes):
        attrs=dict(attributes)
        if tag=='article' and 'data-kpi' in attrs: self.metric=attrs['data-kpi']
        if tag=='div' and attrs.get('class')=='kpi-value' and self.metric: self.capture=True
        if tag=='span': self.capture=False
        if tag=='svg' and attrs.get('role')=='img': self.charts+=1
    def handle_data(self,data):
        if self.capture: self.values[self.metric]=self.values.get(self.metric,'')+data
    def handle_endtag(self,tag):
        if tag=='div': self.capture=False
        if tag=='article': self.metric=None


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--url',default='http://127.0.0.1:8765')
    parser.add_argument('--check-unconfigured-form',action='store_true')
    args=parser.parse_args()
    connection=sqlite3.connect((ROOT/'data/synthetic.sqlite').as_uri()+'?mode=ro',uri=True); connection.row_factory=sqlite3.Row
    try:
        fixture={'tables':{name:[dict(r) for r in connection.execute('SELECT * FROM '+name)] for name in ('invitations','responses','questions','answers','surveys','regions')}}
    finally: connection.close()
    records=[]
    for survey,month,end,region in (('all','2026-09','2026-10','all'),('1','2026-09','2026-10','all'),('1','2026-08','2026-09','north')):
        filters={'survey':survey,'month':month,'region':region}
        with urllib.request.urlopen(args.url+'/main?'+urlencode(filters),timeout=10) as response:
            html=response.read().decode(); status=response.status
        parsed=KPIParser(); parsed.feed(html)
        scope={'survey':survey if survey=='all' else int(survey),'period':{'start':month+'-01T00:00:00Z','end':end+'-01T00:00:00Z'}}
        if region!='all': scope['region']=region
        expected={}
        for metric in ('eligible_invitations','completed_responses','completion_rate','satisfaction_valid_responses','satisfaction_mean'):
            result=expected_cells(fixture,metric,{'view':'scalar','scope':scope})[0]['result']
            expected[metric]='No data' if result['value'] is None else str(result['value'])+('%' if result['unit']=='percent' else '')
        assert parsed.values==expected,(filters,parsed.values,expected)
        assert status==200 and parsed.charts>=2
        assert 'AI-Powered Data Agent' in html and 'SurveyIQ' not in html
        records.append({'filters':filters,'http_status':status,'observed_kpis':parsed.values,'independent_expected':expected,'charts':parsed.charts,'passed':True})
        if len(records)==1: (ROOT/'docs/evidence/dashboard-preview.html').write_text(html,encoding='utf-8')
    output=ROOT/'docs/evidence/dashboard-http.json'
    output.write_text(json.dumps({'synthetic':True,'source':'actual loopback HTTP + independent record oracle','cases':records},indent=2))
    print('Actual HTTP dashboard: 3/3 scopes; 15/15 KPI values match independent records; charts and branding present.')
    if args.check_unconfigured_form:
        def fetch(request):
            try: return urllib.request.urlopen(request,timeout=10)
            except urllib.error.HTTPError as error: return error
        with fetch(args.url+'/v1/health') as response: health=json.load(response)
        if health['checks']['chat_configuration']!='missing':
            raise SystemExit('Form smoke requires missing model configuration; no paid model request was made')
        form_records=[]
        for origin,expected in ((args.url,503),(args.url.replace('127.0.0.1','localhost'),503),('https://synthetic-attacker.invalid',403)):
            request=urllib.request.Request(args.url+'/ask',data=b'question=Completion+rate%3F&survey=all&month=2026-09&region=all',
                headers={'Origin':origin,'Content-Type':'application/x-www-form-urlencoded'})
            with fetch(request) as response: status=response.status; html=response.read().decode()
            assert status==expected,(origin,status)
            if expected==503: assert 'Chat is not configured' in html and 'Invalid request.' not in html
            form_records.append({'origin':origin,'http_status':status,'accepted_form':status!=403,'missing_configuration_explained':'Chat is not configured' in html})
        (ROOT/'docs/evidence/browser-origin.json').write_text(json.dumps(form_records,indent=2))
        print('Browser-origin form smoke: both published local addresses accepted; foreign origin denied; missing GPT configuration explained. No GPT calls.')


if __name__=='__main__': main()
