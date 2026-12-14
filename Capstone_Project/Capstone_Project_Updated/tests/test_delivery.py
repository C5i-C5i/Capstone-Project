"""Delivery and redesigned UI checks, written before implementation."""
import importlib.util
from pathlib import Path
import unittest
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))


class EvaluationDeliveryTests(unittest.TestCase):
    def evaluator(self):
        path=ROOT/'eval'/'run.py'
        self.assertTrue(path.is_file(), 'Missing scripted evaluation')
        spec=importlib.util.spec_from_file_location('capstone_eval',path)
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        return module

    def test_workload_fixed_mix_and_percentile(self):
        module=self.evaluator(); workload=module.workload()
        self.assertEqual(len(workload),100)
        self.assertEqual(sum(c['classification']=='answerable' for c in workload),80)
        self.assertEqual(module.p95(list(range(1,101))),95)

    def test_required_profiles_fail_on_missing_evidence(self):
        module=self.evaluator()
        measures={f'SM-0{i}':{'status':'passed'} for i in range(1,6)}
        self.assertTrue(module.accepted(measures,'deterministic'))
        self.assertFalse(module.accepted(measures,'merge'))
        self.assertFalse(module.accepted(measures,'delivery'))

    def test_unexecuted_rollback_is_rejected(self):
        path=ROOT/'eval/evidence.py'
        self.assertTrue(path.is_file(),'Missing evidence verifier')
        spec=importlib.util.spec_from_file_location('delivery_evidence',path)
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        with self.assertRaises(ValueError): module.validate({'status':'passed'},'rollback')

    def test_container_and_ci_security_contracts(self):
        docker=ROOT/'Dockerfile'; workflow=ROOT/'.github/workflows/verified-evaluation.yml'
        self.assertTrue(docker.is_file(),'Missing Dockerfile')
        text=docker.read_text()
        for token in ('@sha256:','USER 10001','HEALTHCHECK','survey_agent.api'):
            self.assertIn(token,text)
        self.assertTrue(workflow.is_file(),'Missing CI workflow')
        text=workflow.read_text()
        self.assertIn('--profile merge',text)
        self.assertNotIn('pull_request_target:',text)
        self.assertNotIn('uses:',text)


class ProfessionalUITests(unittest.TestCase):
    def test_page_has_responsive_landmarks_and_setup_state(self):
        from behavior_support import fixture_registry,create_fixture_database,read_only
        import tempfile
        from survey_agent.ui import page
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'synthetic.sqlite'; create_fixture_database(path)
            registry=fixture_registry(); registry['report_dir']=directory
            connection=read_only(path)
            try: html=page('GET','/',b'',{},connection,registry)['body']
            finally: connection.close()
        for token in ('<main','<nav','Metric library','Try a question','Setup status','@media'):
            self.assertIn(token,html)
        self.assertNotIn('<script src=',html)
