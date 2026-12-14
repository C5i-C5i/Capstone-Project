"""Test-first judge flow with independent numbers and no live network calls."""
from copy import deepcopy
from pathlib import Path
import re
from unittest.mock import patch
from behavior_support import check_bundle,invoke,observed
from reference_oracle import expected_cells,load
from test_behavior_questions import FixtureBehaviorTest


class JudgeExperienceTests(FixtureBehaviorTest):
    def page(self,path='/'):
        self.registry['report_dir']=self.directory.name
        return observed(self,invoke('ui','page',method='GET',path=path,body=b'',headers={},connection=self.connection,registry=self.registry))

    def test_question_is_prominent_and_prototype_is_visible(self):
        html=self.page()['body']
        self.assertIn('Prototype',html)
        self.assertIn('Ask a question. Verify every number.',html)
        self.assertLess(html.index('id="assistant"'),html.index('Completion trend'))
        self.assertIn('/guided?',html)

    def test_guided_answer_matches_independent_reference(self):
        with patch('survey_agent.model.GPTModel.propose',side_effect=AssertionError('Guided example must not call GPT')):
            response=observed(self,invoke('guided','answer',case='completion',filters={'survey':'1','month':'2026-09'},connection=self.connection,registry=self.registry))
        parameters={'view':'scalar','scope':{'survey':1,'period':{'start':'2026-09-01T00:00:00Z','end':'2026-10-01T00:00:00Z'}}}
        expected=expected_cells(load('synthetic_survey.json'),'completion_rate',parameters)
        check_bundle(self,response['bundle'],expected,self.reference)
        html=self.page('/guided?case=completion&survey=1&month=2026-09')['body']
        self.assertIn('Guided example',html)
        self.assertIn('No model call',html)

    def test_guided_requires_approval(self):
        self.registry['metric_versions']['completion_rate']['state']='draft'
        response=observed(self,invoke('guided','answer',case='completion',filters={},connection=self.connection,registry=self.registry))
        self.assertEqual(response['outcome'],'refusal')
        self.assertNotIn('bundle',response)

    def test_guided_refusal_has_no_query(self):
        traces=[]; self.connection.set_trace_callback(traces.append)
        response=observed(self,invoke('guided','answer',case='refusal',filters={},connection=self.connection,registry=self.registry))
        self.assertEqual(response['reason'],'causal_claim')
        self.assertFalse(any(t.lstrip().upper().startswith('SELECT ') for t in traces))

    def test_answer_leads_with_result_definition_and_scope(self):
        html=self.page('/guided?case=completion&survey=1&month=2026-09')['body']
        for text in ('Your answer','What this means','Date range','Survey 1','September 2026','SQL and calculation details','Print / save answer','data-action="print"'):
            self.assertIn(text,html)
        self.assertLess(html.index('What this means'),html.index('SQL and calculation details'))
        self.assertIn('data-figure-id=',html)

    def test_states_are_distinct_and_no_data_is_not_zero(self):
        html=self.page('/guided?case=completion&survey=2&month=2026-09&region=west')['body']
        self.assertIn('No data',html)
        self.assertIn('No eligible observations',html)
        refusal=self.page('/guided?case=refusal')['body']
        self.assertIn('cannot prove what caused',refusal)
        self.assertNotIn('class="answer-value"',refusal)

    def test_loading_script_is_nonce_authorized(self):
        response=self.page(); html=response['body']; policy=response['headers']['Content-Security-Policy']
        match=re.search(r'<script nonce="([a-zA-Z0-9_-]+)"',html)
        self.assertIsNotNone(match,'Missing nonce-authorized progressive enhancement')
        self.assertIn("'nonce-"+match[1]+"'",policy)
        self.assertIn('id="request-status"',html)
        self.assertIn('aria-live="polite"',html)
        self.assertIn('prefers-reduced-motion',html)
        self.assertNotIn('onclick=',html)

    def test_grouped_chart_and_exact_table_precede_advanced_sql(self):
        html=self.page('/guided?case=satisfaction&survey=1&month=2026-09')['body']
        self.assertTrue('<section class="answer-visual">' in html,'Grouped answers need a visible chart')
        self.assertTrue('<table class="answer-series">' in html,'Grouped results need an exact visible table')
        self.assertLess(html.index('class="answer-visual"'),html.index('SQL and calculation details'))

    def test_comparison_returns_to_selected_month(self):
        html=self.page('/guided?case=comparison&survey=1&month=2026-09')['body']
        self.assertTrue('href="/?survey=1&amp;month=2026-09&amp;region=all"' in html,'Back navigation must retain the selected month, not the baseline month')

    def test_change_summary_shows_declared_operands_and_metric_name(self):
        html=self.page('/guided?case=comparison&survey=1&month=2026-09')['body']
        self.assertTrue('Observed change: completion rate' in html,'Name the base metric being compared')
        self.assertTrue('class="change-operands"' in html,'Show baseline/current figures from declared lineage')
