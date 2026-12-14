"""Report approval pins must survive configuration round trips without drift."""
from copy import deepcopy
from behavior_support import invoke, observed
from test_behavior_questions import FixtureBehaviorTest


class ReportPinTests(FixtureBehaviorTest):
    def test_changed_template_is_an_explicit_new_revision(self):
        from pathlib import Path
        config={"survey":1,"metric_versions":{"completion_rate":1},"template_version":1}
        kwargs=dict(connection=self.connection,registry=self.registry,output_dir=Path(self.directory.name)/'reports',now='2026-10-01T00:05:00Z')
        first=observed(self,invoke('reports','run_due',config=config,**kwargs))
        config['template_version']=2
        second=observed(self,invoke('reports','run_due',config=config,**kwargs))
        self.assertEqual(first['published'][0]['revision'],1)
        self.assertEqual(second['published'][0]['revision'],2)
        self.assertNotEqual(first['published'][0]['report_id'],second['published'][0]['report_id'])

    def test_report_config_rejects_catalog_and_approval_drift(self):
        config=observed(self,invoke("reports","prepare_config",registry=self.registry,survey=1))
        self.assertEqual(set(config["metric_versions"]),{"eligible_invitations","completed_responses","completion_rate","satisfaction_valid_responses","satisfaction_mean"})
        observed(self,invoke("reports","validate_config",registry=self.registry,config=config))
        for field in ("catalog_sha256","approval_events"):
            changed=deepcopy(config); changed[field]="changed"
            with self.assertRaises(ValueError):
                observed(self,invoke("reports","validate_config",registry=self.registry,config=changed))
