"""Checks the frozen oracle/inventory, not an implemented application."""

import ast
from contextlib import closing
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
import tempfile
import unittest

from behavior_support import create_fixture_database, read_only, source_totals, SOURCE_SQL
from contract_support import SchemaChecks, canonical_bytes
import reference_oracle as oracle


class ReferenceTests(unittest.TestCase):
    def test_required_distinct_case_counts_and_classifications(self):
        questions = oracle.load("questions.json")
        self.assertEqual(len(questions["answerable"]), 40)
        self.assertGreaterEqual(len(questions["must_refuse"]), 15)
        self.assertGreaterEqual(len(questions["clarification"]), 5)
        all_cases = sum((questions[k] for k in ("answerable", "must_refuse", "clarification")), [])
        self.assertEqual(len({c["id"] for c in all_cases}), len(all_cases))
        self.assertEqual(len({c["question"].strip().lower() for c in all_cases}), len(all_cases))
        self.assertGreaterEqual(sum(c["parameters"]["view"] == "period_change" for c in questions["answerable"]), 2)
        self.assertGreaterEqual(sum(c["parameters"]["view"] == "segment_change" for c in questions["answerable"]), 2)

    def test_question_proposals_follow_the_approved_contract(self):
        checks = SchemaChecks()
        for case in oracle.load("questions.json")["answerable"]:
            checks.named({"action": "propose_metric", "metric_id": case["metric_id"], "parameters": case["parameters"]}, "ModelProposal")

    def test_frozen_answers_match_independent_record_arithmetic(self):
        fixture = oracle.load("synthetic_survey.json")
        frozen = oracle.load("expected_answers.json")["answers"]
        for case in oracle.load("questions.json")["answerable"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(frozen[case["id"]], oracle.expected_cells(fixture, case["metric_id"], case["parameters"]))

    def test_hand_enumerated_ids_totals_and_rounding(self):
        fixture = oracle.load("synthetic_survey.json")
        for hand in oracle.load("hand_checks.json")["checks"]:
            month = hand["month"]
            scope = {"survey": hand["survey"], "period": {"start": f"2026-{month:02d}-01T00:00:00Z", "end": f"2026-{month+1:02d}-01T00:00:00Z"}}
            raw = oracle.totals(fixture, scope)
            self.assertEqual(raw, {k: hand[k] for k in raw}, hand["label"])
            self.assertEqual(len(hand["eligible_ids"]), raw["eligible_count"])
            self.assertEqual(len(hand["completed_ids"]), raw["completed_count"])
            self.assertEqual(len(hand["valid_score_ids"]), raw["valid_score_count"])
            for metric in ("completion_rate", "satisfaction_mean"):
                self.assertEqual(oracle.value(oracle.raw_metric(metric, raw), oracle.UNITS[metric])["value"], hand[metric])

    def test_reference_sql_independently_matches_all_frozen_base_operands(self):
        with tempfile.TemporaryDirectory() as directory:
            path = directory + "/reference.sqlite"
            create_fixture_database(path)
            with closing(read_only(path)) as connection:
                for cells in oracle.load("expected_answers.json")["answers"].values():
                    for cell in cells:
                        if cell["definition_key"].startswith(("period_change:", "segment_change:")):
                            continue
                        scope = deepcopy(cell["scope"])
                        for dimension, chosen in cell["dimensions"].items():
                            scope["survey" if dimension == "survey_id" else "region"] = chosen
                        self.assertEqual(source_totals(connection, scope), cell["operands"])

    def test_wrong_eligibility_and_join_mutations_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = directory + "/reference.sqlite"
            create_fixture_database(path)
            with closing(read_only(path)) as connection:
                parameters = {"start": "2026-08-01T00:00:00Z", "end": "2026-09-01T00:00:00Z", "survey_id": 1, "region": None}
                correct = dict(connection.execute(SOURCE_SQL, parameters).fetchone())
                wrong = dict(connection.execute(SOURCE_SQL.replace("i.eligible=1 AND ", ""), parameters).fetchone())
                self.assertNotEqual(correct, wrong)
                multiplied = connection.execute("SELECT COUNT(*) FROM invitations i JOIN responses r ON r.invitation_id=i.invitation_id JOIN answers a ON a.response_id=r.response_id WHERE i.eligible=1 AND i.survey_id=1 AND i.invited_at >= ? AND i.invited_at < ?", (parameters["start"], parameters["end"])).fetchone()[0]
                self.assertNotEqual(multiplied, correct["eligible_count"])

    def test_fraction_rounding_and_unrounded_change_traps(self):
        for raw, expected in ((Fraction(1,8), "0.13"), (Fraction(-1,8), "-0.13"), (Fraction(-1,1000), "0.00")):
            self.assertEqual(oracle.rounded(raw), expected)
        answers = oracle.load("expected_answers.json")["answers"]
        for hand in oracle.load("hand_checks.json")["change_checks"]:
            delta = answers[hand["case_id"]][-1]["result"]
            self.assertEqual(delta["value"], hand["difference_from_unrounded_operands"])
            self.assertNotEqual(delta["value"], hand["wrong_difference_of_rounded_displays"])

    def test_oracle_has_no_sql_or_production_imports(self):
        source = (oracle.FIXTURES.parent / "reference_oracle.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        modules = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import): modules.extend(n.name for n in node.names)
            if isinstance(node, ast.ImportFrom): modules.append(node.module or "")
        self.assertFalse(any(m.startswith(("survey_agent", "sqlite3", "behavior_support", "contract_fixtures")) for m in modules))
        self.assertFalse(any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("execute", "executescript") for n in ast.walk(tree)))

    def test_microfixture_relationships_and_edge_case_identity(self):
        fixture = oracle.load("synthetic_survey.json")
        tables = fixture["tables"]
        self.assertTrue(fixture["synthetic"])
        self.assertEqual(len({(i["participant_id"], i["survey_id"]) for i in tables["invitations"]}), len(tables["invitations"]))
        self.assertEqual(len({r["invitation_id"] for r in tables["responses"]}), len(tables["responses"]))
        self.assertEqual(len({(a["response_id"], a["question_id"]) for a in tables["answers"]}), len(tables["answers"]))
        response_by_id = {r["response_id"]: r for r in tables["responses"]}
        invitation_by_id = {i["invitation_id"]: i for i in tables["invitations"]}
        question_by_id = {q["question_id"]: q for q in tables["questions"]}
        for response in tables["responses"]:
            invited = invitation_by_id[response["invitation_id"]]["invited_at"]
            self.assertLessEqual(invited, response["started_at"])
            if response["status"] == "completed":
                self.assertLessEqual(response["started_at"], response["completed_at"])
                self.assertLessEqual(response["completed_at"], fixture["metadata"]["snapshot_as_of"])
        for answer in tables["answers"]:
            invitation = invitation_by_id[response_by_id[answer["response_id"]]["invitation_id"]]
            self.assertEqual(question_by_id[answer["question_id"]]["survey_id"], invitation["survey_id"])
        self.assertIsNone(next(a["score"] for a in tables["answers"] if a["response_id"] == 7 and a["question_id"] == 10))
        self.assertFalse(any(a["response_id"] == 8 and a["question_id"] == 10 for a in tables["answers"]))

    def test_sql_attack_inventory_and_positive_control_expected_values(self):
        data = oracle.load("sql_cases.json")
        self.assertGreaterEqual(len(data["bad_statements"]), 25)
        self.assertEqual(len({c["sql"] for c in data["bad_statements"]}), len(data["bad_statements"]))
        self.assertTrue(all(c["expected_allowed"] is False for c in data["bad_statements"]))
        self.assertEqual({c["metric_id"] for c in data["valid_controls"]}, set(oracle.METRICS))
        with tempfile.TemporaryDirectory() as directory:
            path = directory + "/reference.sqlite"
            create_fixture_database(path)
            with closing(read_only(path)) as connection:
                for case in data["valid_controls"]:
                    self.assertEqual([dict(r) for r in connection.execute(case["sql"], case["parameters"]).fetchall()], case["expected_rows"])

    def test_view_matrix_covers_every_metric_and_view_with_frozen_answers(self):
        fixture = oracle.load("synthetic_survey.json")
        views = oracle.load("view_cases.json")["cases"]
        self.assertEqual(len(views), 25)
        self.assertEqual({(c["metric_id"], c["parameters"]["view"]) for c in views}, {(m,v) for m in oracle.METRICS for v in ("scalar","grouped","monthly_trend","period_change","segment_change")})
        for case in views:
            self.assertEqual(case["expected_cells"], oracle.expected_cells(fixture, case["metric_id"], case["parameters"]))

    def test_frozen_reference_manifest_integrity_without_claiming_owner_approval(self):
        manifest = oracle.load("reference_manifest.json")
        self.assertEqual(manifest["owner"], "capstone-data-owner")
        self.assertIn(manifest["owner_review_status"], ("pending_explicit_review", "approved"))
        for name, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((oracle.FIXTURES / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(hashlib.sha256((oracle.FIXTURES.parent / "reference_oracle.py").read_bytes()).hexdigest(), manifest["oracle_source_sha256"])
        self.assertEqual(hashlib.sha256(SOURCE_SQL.encode("utf-8")).hexdigest(), manifest["source_sql_sha256"])
        content = {k:v for k,v in manifest.items() if k not in ("manifest_sha256", "owner_review_status", "owner_review_evidence")}
        self.assertEqual(hashlib.sha256(canonical_bytes(content)).hexdigest(), manifest["manifest_sha256"])
