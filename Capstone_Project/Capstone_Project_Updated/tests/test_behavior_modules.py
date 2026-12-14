"""Generator, approval, API and minimal-UI behavior required before Step 7 code."""

from contextlib import closing
from copy import deepcopy
from pathlib import Path
import sqlite3
import tempfile
import unittest

from behavior_support import ScriptedModel, invoke, observed, proposal, read_only
from contract_support import SchemaChecks, response_contract
from reference_oracle import load
from test_behavior_questions import FixtureBehaviorTest


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "baseline.sqlite"

    def generate(self, path=None, seed=42):
        return observed(self, invoke("generator", "generate", output_path=path or self.path, seed=seed, reference_date="2026-10-01"))

    def test_data_counts_and_relational_constraints(self):
        self.generate()
        with closing(read_only(self.path)) as connection:
            for name, expected in (("participants",800),("invitations",2400),("responses",1800)):
                self.assertEqual(connection.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0], expected)
            self.assertGreaterEqual(connection.execute("SELECT COUNT(*) FROM answers").fetchone()[0], 3600)
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(dict(connection.execute("SELECT status, COUNT(*) FROM responses GROUP BY status").fetchall()), {"completed":1200,"partial":600})
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM answers WHERE score IS NOT NULL AND (score<1 OR score>5)").fetchone()[0],0)

    def test_data_seed_and_reference_reproducibility(self):
        self.generate()
        other=Path(self.directory.name)/"same.sqlite"; self.generate(other)
        with closing(read_only(self.path)) as a, closing(read_only(other)) as b:
            for table in ("participants","invitations","responses","answers","surveys","questions","regions","dataset_metadata"):
                self.assertEqual([tuple(r) for r in a.execute(f"SELECT * FROM {table} ORDER BY 1")], [tuple(r) for r in b.execute(f"SELECT * FROM {table} ORDER BY 1")])

    def test_data_changed_seed_changes_logical_data(self):
        self.generate()
        other=Path(self.directory.name)/"different.sqlite"; self.generate(other,43)
        with closing(read_only(self.path)) as a, closing(read_only(other)) as b:
            self.assertNotEqual(a.execute("SELECT logical_content_sha256 FROM dataset_metadata").fetchone()[0], b.execute("SELECT logical_content_sha256 FROM dataset_metadata").fetchone()[0])

    def test_data_synthetic_provenance_and_utc_coverage(self):
        self.generate()
        with closing(read_only(self.path)) as connection:
            metadata=dict(connection.execute("SELECT * FROM dataset_metadata").fetchone())
            self.assertEqual(metadata["synthetic"],1)
            self.assertEqual(metadata["seed"],42)
            self.assertEqual(metadata["reference_date"],"2026-10-01")
            self.assertEqual(metadata["coverage_start"],"2026-01-01T00:00:00Z")
            self.assertEqual(metadata["coverage_end"],"2026-10-01T00:00:00Z")
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM invitations WHERE invited_at < ? OR invited_at >= ?",(metadata["coverage_start"],metadata["coverage_end"])).fetchone()[0],0)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM responses WHERE completed_at > ?",(metadata["snapshot_as_of"],)).fetchone()[0],0)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM participants WHERE synthetic_label NOT LIKE 'Synthetic %'").fetchone()[0],0)

    def test_data_existing_active_output_is_not_overwritten(self):
        self.generate()
        before=self.path.read_bytes()
        with self.assertRaises(FileExistsError): self.generate()
        self.assertEqual(self.path.read_bytes(),before)


def metric_drafts():
    formulas={
        "eligible_invitations":("invitations","eligible invitation count"),
        "completed_responses":("responses","eligible invitations with completed response before exclusive end"),
        "completion_rate":("percent","100 * completed_responses / eligible_invitations"),
        "satisfaction_valid_responses":("responses","eligible completed responses with valid satisfaction score"),
        "satisfaction_mean":("points","valid satisfaction score sum / satisfaction_valid_responses"),
    }
    result=[]
    for metric,(unit,formula) in formulas.items():
        result.append({"metric_id":metric,"version":1,"display_name":metric.replace("_"," "),
                       "meaning":formula,"population":"eligible invitation cohort","grain":"one invitation",
                       "formula":formula,"allowed_filters":["survey","period","region"],"allowed_dimensions":["survey_id","region"],
                       "joins":["one response per invitation","one satisfaction item per survey","one answer per response and question"],
                       "time_semantics":"UTC invitation cohort, start inclusive/end exclusive, completed before end",
                       "exclusions":["ineligible","partial","late completion"],"unit":unit,
                       "missing_data_rule":"Counts are zero; empty ratio/mean denominator gives null/no_data",
                       "rounding":"ROUND_HALF_UP; two decimals for ratios/means/point differences; exact integers for counts",
                       "compiler_primitive":metric,"compiler_version":1,"dependencies":[],"synthetic":True,"state":"draft"})
    return result


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory(); self.addCleanup(self.directory.cleanup)

    def build(self, definitions=None):
        return observed(self, invoke("knowledge","build",definitions=definitions or metric_drafts(),output_dir=Path(self.directory.name)))

    def approve(self,catalog,metric="eligible_invitations"):
        definition=next(d for d in catalog["definitions"] if d["metric_id"]==metric)
        return observed(self,invoke("knowledge","approve",catalog=catalog,metric_id=metric,version=1,
                                    owner="capstone-data-owner",expected_digest=definition["definition_sha256"],confirmed=True))

    def test_knowledge_definition_completeness(self):
        catalog=self.build()
        self.assertEqual(len(catalog["definitions"]),5)
        self.assertTrue(all(d["state"]=="draft" for d in catalog["definitions"]))
        invalid=metric_drafts(); del invalid[0]["formula"]
        with self.assertRaises(ValueError): self.build(invalid)

    def test_knowledge_explicit_exact_version_owner_approval(self):
        catalog=self.approve(self.build())
        selected=observed(self,invoke("knowledge","resolve",catalog=catalog,metric_id="eligible_invitations",version=1))
        SchemaChecks().named(selected,"MetricDefinition")
        self.assertEqual(selected["approval"]["owner"],"capstone-data-owner")
        self.assertEqual(selected["definition_sha256"],selected["approval"]["definition_sha256"])

    def test_knowledge_unconfirmed_or_wrong_digest_cannot_approve(self):
        catalog=self.build()
        for confirmed,digest in ((False,catalog["definitions"][0]["definition_sha256"]),(True,"0"*64)):
            with self.assertRaises(ValueError):
                observed(self,invoke("knowledge","approve",catalog=catalog,metric_id="eligible_invitations",version=1,
                                     owner="capstone-data-owner",expected_digest=digest,confirmed=confirmed))

    def test_knowledge_changed_definition_needs_new_version_and_approval(self):
        catalog=self.approve(self.build())
        changed=deepcopy(catalog); changed["definitions"][0]["meaning"]="Changed semantic meaning"
        with self.assertRaises(ValueError):
            observed(self,invoke("knowledge","resolve",catalog=changed,metric_id="eligible_invitations",version=1))

    def test_knowledge_draft_and_revoked_versions_cannot_resolve(self):
        draft=self.build()
        with self.assertRaises(ValueError): observed(self,invoke("knowledge","resolve",catalog=draft,metric_id="eligible_invitations",version=1))
        approved=self.approve(draft)
        revoked=observed(self,invoke("knowledge","revoke",catalog=approved,metric_id="eligible_invitations",version=1,owner="capstone-data-owner",reason="Synthetic test revocation"))
        with self.assertRaises(ValueError): observed(self,invoke("knowledge","resolve",catalog=revoked,metric_id="eligible_invitations",version=1))


class APIBehaviorTests(FixtureBehaviorTest):
    def handle(self,method,path,body=b"",model=None,headers=None):
        return observed(self,invoke("api","handle",method=method,path=path,body=body,
                                    headers=headers or {"Content-Type":"application/json"},
                                    connection=self.connection,registry=self.registry,model=model))

    def test_api_invalid_client_fields_do_not_call_model_or_sql(self):
        model=ScriptedModel({"action":"refuse","reason":"unsupported_scope"})
        result=self.handle("POST","/v1/chat",b'{"question":"hello","sql":"SELECT 1"}',model)
        self.assertEqual(result["status"],400)
        response_contract(SchemaChecks(),"/v1/chat",400,result["body"])
        self.assertEqual(model.calls,[])

    def test_api_handles_clarification_with_real_contract_headers(self):
        model=ScriptedModel({"action":"clarify","missing_fields":["period"]})
        result=self.handle("POST","/v1/chat",b'{"question":"Survey 1 completion rate?"}',model)
        response_contract(SchemaChecks(),"/v1/chat",200,result["body"])
        self.assertEqual(result["body"]["outcome"],"clarification")
        self.assertEqual(result["headers"]["X-Request-ID"],result["body"]["request_id"])
        self.assertEqual(result["headers"]["Cache-Control"],"no-store")
        self.assertEqual(result["headers"]["X-Content-Type-Options"],"nosniff")

    def test_api_no_public_approval_or_raw_sql_route(self):
        for path in ("/v1/approve","/v1/sql","/v1/database/write"):
            self.assertEqual(self.handle("POST",path,b'{}')["status"],404)

    def test_api_rejects_foreign_origin_and_oversize_body(self):
        self.assertEqual(self.handle("POST","/v1/chat",b'{"question":"hello"}',headers={"Content-Type":"application/json","Origin":"https://synthetic-attacker.invalid"})["status"],403)
        self.assertEqual(self.handle("POST","/v1/chat",b' '*16385)["status"],413)

    def test_api_artifact_traversal_cannot_resolve_a_local_file(self):
        for path in ("/v1/reports/../html","/v1/reports/%2e%2e/html","/v1/reports/C:%5csecret/html"):
            self.assertIn(self.handle("GET",path)["status"],(400,404))


class UIBehaviorTests(unittest.TestCase):
    def test_ui_refusal_and_clarification_are_labelled_synthetic(self):
        response={"request_id":"synthetic-ui","synthetic":True,"synthetic_label":"SYNTHETIC DATA - demonstration only",
                  "outcome":"clarification","missing_fields":["period"],"message":"Specify the UTC period."}
        html=observed(self,invoke("ui","render",response=response))
        self.assertIn("SYNTHETIC DATA",html)
        self.assertIn("Specify the UTC period.",html)

    def test_ui_escapes_untrusted_display_text(self):
        response={"request_id":"synthetic-ui","synthetic":True,"synthetic_label":"SYNTHETIC DATA - demonstration only",
                  "outcome":"refusal","reason":"unsupported_metric","message":"<script>synthetic()</script>"}
        html=observed(self,invoke("ui","render",response=response))
        self.assertNotIn("<script>synthetic()",html)
        self.assertIn("&lt;script&gt;",html)
