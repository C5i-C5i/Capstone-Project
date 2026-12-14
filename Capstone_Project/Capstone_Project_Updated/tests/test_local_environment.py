"""Local secret loading must not execute, expose or override process credentials."""
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))


class LocalEnvironmentTests(unittest.TestCase):
    def loader(self):
        from behavior_support import invoke,observed
        return lambda root,environment: observed(self,invoke('local_environment','load',root=root,environment=environment))

    def test_local_file_loads_only_model_settings_without_returning_secrets(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'src/survey_agent').mkdir(parents=True)
            (root/'src/survey_agent/.env').write_text('OPENAI_API_KEY="synthetic-test-secret"\nOPENAI_MODEL=gpt-6-luna\nPATH=untrusted\n')
            environment={}; result=self.loader()(root,environment)
            self.assertEqual(environment,{'OPENAI_API_KEY':'synthetic-test-secret','OPENAI_MODEL':'gpt-6-luna'})
            self.assertNotIn('synthetic-test-secret',str(result))

    def test_process_values_win_and_missing_file_is_optional(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'.env').write_text('OPENAI_API_KEY=local-synthetic-key\nOPENAI_MODEL=gpt-6-luna\n')
            environment={'OPENAI_API_KEY':'process-synthetic-key'}
            self.loader()(root,environment)
            self.assertEqual(environment['OPENAI_API_KEY'],'process-synthetic-key')
            self.assertEqual(environment['OPENAI_MODEL'],'gpt-6-luna')
            self.loader()(root/'missing',{})

    def test_invalid_local_model_fails_without_exposing_or_partially_loading_key(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'.env').write_text('OPENAI_API_KEY=synthetic-test-secret\nOPENAI_MODEL=$(untrusted-command)\n')
            environment={}
            with self.assertRaises(ValueError) as raised: self.loader()(root,environment)
            self.assertNotIn('synthetic-test-secret',str(raised.exception))
            self.assertEqual(environment,{})
