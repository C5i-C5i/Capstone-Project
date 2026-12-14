"""BI dashboard accuracy uses independent raw-record expectations and actual SQL."""
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

from behavior_support import check_bundle,invoke,observed
from reference_oracle import expected_cells,load
from test_behavior_questions import FixtureBehaviorTest


class VisualSystemTests(__import__('unittest').TestCase):
    def test_synthetic_notice_precedes_content(self):
        html=self.html()
        self.assertIn('class="synthetic-notice"',html)
        self.assertLess(html.index('class="synthetic-notice"'),html.index('<section id="assistant"'))
        self.assertIn('SYNTHETIC DATA - demonstration only',html)

    def html(self):
        return observed(self,invoke('dashboard_view','shell',content='<section id="assistant"><form><textarea name="question"></textarea><button>Ask agent</button></form></section>',nonce='synthetic-test'))

    def test_light_palette_and_contrast(self):
        html=self.html()
        palette={'primary':'#1d4ed8','secondary':'#0f766e','background':'#f8fafc','surface':'#ffffff','text':'#000000','muted':'#000000','border':'#64748b','success':'#166534','warning':'#92400e','error':'#b91c1c'}
        for name,value in palette.items(): self.assertIn('--ui-'+name+':'+value,html)
        def luminance(color):
            values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
            values=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
            return sum(v*w for v,w in zip(values,(.2126,.7152,.0722)))
        for name in ('primary','secondary','text','muted','success','warning','error'):
            for background in ('surface','background'):
                a,b=sorted((luminance(palette[name]),luminance(palette[background])))
                self.assertGreaterEqual((b+.05)/(a+.05),4.5,(name,background))
        a,b=sorted((luminance(palette['border']),luminance(palette['surface'])))
        self.assertGreaterEqual((b+.05)/(a+.05),3)
        self.assertIn('color-scheme:light',html)
        self.assertIn('--muted:var(--ui-muted)',html)
        self.assertIn('.chart-grid .bi-panel,.kpi:nth-child(3){background:var(--ui-surface)!important',html)

    def test_type_spacing_and_responsive_contract(self):
        html=self.html()
        for token in ('--ui-body:16px','--ui-h1:28px','--ui-h2:20px','--ui-h3:18px','--ui-small:14px','--ui-space-1:4px','--ui-space-2:8px','--ui-space-3:12px','--ui-space-4:16px','--ui-space-6:24px','--ui-space-8:32px','min-width:320px','@media(max-width:580px)','prefers-reduced-motion'):
            self.assertIn(token,html)

    def test_interactive_states(self):
        html=self.html()
        for token in ('button:hover:not(:disabled)',':focus-visible','outline:3px solid var(--ui-primary)','button:disabled','[aria-busy="true"]','cursor:wait','[aria-pressed="true"]','var(--ui-error)'):
            self.assertIn(token,html)

    def test_agent_terminology(self):
        html=self.html()
        self.assertIn('id="agent-launcher"',html)
        self.assertIn('id="agent-dialog"',html)
        self.assertNotIn('id="bot-',html)


class DashboardTests(FixtureBehaviorTest):
    def dashboard(self,filters=None):
        return observed(self,invoke('dashboard','build',connection=self.connection,registry=self.registry,filters=filters or {}))

    def test_dashboard_numbers_match_independent_records_and_source_sql(self):
        result=self.dashboard({'survey':'1','month':'2026-09'})
        scope={'survey':1,'period':{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'}}
        metrics=('eligible_invitations','completed_responses','completion_rate','satisfaction_valid_responses','satisfaction_mean')
        plans=[{'metric_id':m,'parameters':{'view':'scalar','scope':deepcopy(scope)}} for m in metrics]
        plans.append({'metric_id':'completion_rate','parameters':{'view':'monthly_trend','scope':{'survey':1,'period':{'start':'2026-04-01T00:00:00Z','end':'2026-10-01T00:00:00Z'}}}})
        plans.extend({'metric_id':m,'parameters':{'view':'grouped','scope':deepcopy(scope),'group_by':['region']}}
                     for m in ('completion_rate','completed_responses','satisfaction_mean','satisfaction_valid_responses'))
        expected=[]
        for plan in plans:
            expected.extend(expected_cells(load('synthetic_survey.json'),plan['metric_id'],plan['parameters']))
        # Shared scalar/monthly cells are consolidated by semantic identity.
        fields=('definition_key','scope','dimensions','result')
        unique={json.dumps({k:f[k] for k in fields},sort_keys=True):f for f in expected}
        check_bundle(self,result['bundle'],list(unique.values()),self.reference)
        self.assertEqual(len(result['kpis']),5)
        self.assertEqual(result['scope']['period'],{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'})

    def test_filters_scope_every_figure(self):
        result=self.dashboard({'survey':'1','month':'2026-09','region':'north'})
        for figure in result['bundle']['figures']:
            self.assertEqual(figure['scope']['survey'],1)
            self.assertEqual(figure['scope']['region'],'north')
        self.assertEqual(len(result['regional']['completion_rate']),1)

    def test_empty_scope_keeps_null_and_zero_distinct(self):
        result=self.dashboard({'survey':'2','month':'2026-09','region':'west'})
        # Direct independent record iteration confirms Survey 2/west has no eligible cohort.
        self.assertEqual(result['kpis']['eligible_invitations']['result']['value'],0)
        self.assertIsNone(result['kpis']['completion_rate']['result']['value'])
        self.assertIsNone(result['kpis']['satisfaction_mean']['result']['value'])

    def test_invalid_filters_are_rejected(self):
        for filters in ({'month':'2026-11'},{'survey':'1 OR 1=1'},{'region':'<script>'},{'month':'2026-13'},{'sql':'SELECT 1'}):
            with self.subTest(filters=filters),self.assertRaises(ValueError): self.dashboard(filters)

    def test_unapproved_dashboard_does_not_publish_figures(self):
        self.registry['metric_versions']['completion_rate']['state']='draft'
        with self.assertRaises(ValueError): self.dashboard()

    def test_dashboard_page_has_analysis_and_working_filters(self):
        self.registry['report_dir']=str(Path(self.directory.name))
        page=observed(self,invoke('ui','page',method='GET',path='/?survey=1&month=2026-09',body=b'',headers={},connection=self.connection,registry=self.registry))
        self.assertEqual(page['status'],200)
        html=page['body']
        for text in ('AI-Powered Data Agent','Completion trend','Completion by region','Regional performance','name="survey"','name="month"','name="region"','id="provenance"','data-kpi="completion_rate"','<svg','SYNTHETIC DATA'):
            self.assertIn(text,html)
        self.assertNotIn('SurveyIQ',html)

    def test_chat_receives_selected_filter_context(self):
        from survey_agent import api
        captured={}
        def handle(method,path,body,headers,connection,registry):
            captured.update(json.loads(body))
            return {'status':200,'headers':{'X-Request-ID':'request-test'},'body':{'outcome':'clarification','message':'Select a metric.'}}
        with patch.object(api,'handle',side_effect=handle):
            response=observed(self,invoke('ui','page',method='POST',path='/ask',body=urlencode({'question':'Completion rate?','survey':'1','month':'2026-09','region':'north'}).encode(),headers={'Content-Type':'application/x-www-form-urlencoded'},connection=self.connection,registry=self.registry))
        self.assertEqual(response['status'],200)
        self.assertEqual(captured['context'],{'survey':1,'period':{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'},'region':'north'})
