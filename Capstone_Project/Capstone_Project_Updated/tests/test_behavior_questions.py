"""Frozen numerical/compiler and QA orchestration tests; GPT interpretation is not stub-proven."""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from behavior_support import (ScriptedModel, check_bundle, create_fixture_database,
                              fixture_registry, frozen, invoke, observed, proposal, read_only)
from contract_support import SchemaChecks, answer_contract
from reference_oracle import load


class FixtureBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "synthetic.sqlite"
        create_fixture_database(self.path)
        self.connection = read_only(self.path)
        self.reference = read_only(self.path)
        self.addCleanup(self.connection.close)
        self.addCleanup(self.reference.close)
        self.registry = fixture_registry()


class CompilerQuestionTests(FixtureBehaviorTest):
    pass


class QAQuestionTests(FixtureBehaviorTest):
    pass


def compiler_test(case):
    def test(self):
        bundle = observed(self, invoke("compiler", "compute", connection=self.connection,
                                      metric_id=case["metric_id"], parameters=deepcopy(case["parameters"]), registry=self.registry))
        check_bundle(self, bundle, frozen(case["id"]), self.reference)
    test.__doc__ = case["question"] + " [independent operands and actual source SQL]"
    return test


def qa_test(case):
    def test(self):
        model = ScriptedModel(proposal(case))
        response = observed(self, invoke("qa", "answer", question=case["question"], model=model,
                                        connection=self.connection, registry=self.registry))
        answer_contract(SchemaChecks(), response)
        self.assertEqual(len(model.calls), 1)
        check_bundle(self, response["bundle"], frozen(case["id"]), self.reference)
    test.__doc__ = case["question"] + " [scripted intent only; real execution required]"
    return test


def nonanswer_test(case, clarification=False):
    def test(self):
        model_response = ({"action": "clarify", "missing_fields": case["expected_missing_fields"]} if clarification
                          else {"action": "refuse", "reason": case["expected_reason"]})
        model = ScriptedModel(model_response)
        traces = []
        self.connection.set_trace_callback(traces.append)
        response = observed(self, invoke("qa", "answer", question=case["question"], model=model,
                                        connection=self.connection, registry=self.registry))
        SchemaChecks().named(response, "Clarification" if clarification else "Refusal")
        if clarification:
            self.assertEqual(set(response["missing_fields"]), set(case["expected_missing_fields"]))
        else:
            self.assertEqual(response["reason"], case["expected_reason"])
        self.assertEqual(len(model.calls), 1)
        self.assertFalse(any(line.lstrip().upper().startswith("SELECT ") for line in traces), "No analytical SELECT for clarification/refusal")
        self.assertNotIn("bundle", response)
    test.__doc__ = case["question"]
    return test


QUESTIONS = load("questions.json")
for case in QUESTIONS["answerable"]:
    setattr(CompilerQuestionTests, "test_compiler_" + case["id"].lower(), compiler_test(case))
    setattr(QAQuestionTests, "test_qa_" + case["id"].lower(), qa_test(case))
for case in QUESTIONS["must_refuse"]:
    setattr(QAQuestionTests, "test_refusal_" + case["id"].lower(), nonanswer_test(case))
for case in QUESTIONS["clarification"]:
    setattr(QAQuestionTests, "test_clarification_" + case["id"].lower(), nonanswer_test(case, True))


class QABoundaryTests(FixtureBehaviorTest):
    def test_qa_rejects_model_answer_number_and_sql_fields(self):
        for injected in ({"value": "99.99"}, {"sql": "SELECT 999"}, {"answer": 999}):
            model = ScriptedModel({**proposal(QUESTIONS["answerable"][2]), **injected})
            traces = []; self.connection.set_trace_callback(traces.append)
            response = observed(self, invoke("qa", "answer", question="Survey 1 August 2026 completion rate?", model=model,
                                            connection=self.connection, registry=self.registry))
            SchemaChecks().named(response, "OperationalError")
            self.assertEqual(response["category"], "model_output_invalid")
            self.assertNotIn("bundle", response)
            self.assertFalse(any(t.lstrip().upper().startswith("SELECT ") for t in traces))
            self.assertEqual(len(model.calls), 1)

    def test_qa_cannot_use_unapproved_definition_even_with_valid_model_choice(self):
        self.registry["metric_versions"]["completion_rate"]["state"] = "draft"
        response = observed(self, invoke("qa", "answer", question="Survey 1 August 2026 completion rate?",
                                        model=ScriptedModel(proposal(QUESTIONS["answerable"][2])),
                                        connection=self.connection, registry=self.registry))
        SchemaChecks().named(response, "Refusal")
        self.assertEqual(response["reason"], "unapproved_definition")

    def test_qa_model_failure_is_not_a_refusal_or_retry(self):
        class UnavailableModel(ScriptedModel):
            def propose(self, question, catalog):
                self.calls.append(question)
                raise TimeoutError("Artificial test provider timeout")
        model = UnavailableModel(None)
        response = observed(self, invoke("qa", "answer", question="Survey 1 August 2026 completion rate?", model=model,
                                        connection=self.connection, registry=self.registry))
        SchemaChecks().named(response, "OperationalError")
        self.assertIn(response["category"], ("model_unavailable", "request_timeout"))
        self.assertEqual(len(model.calls), 1)
        self.assertNotIn("bundle", response)

    def test_qa_outside_coverage_is_not_an_empty_valid_result(self):
        case = deepcopy(QUESTIONS["answerable"][0])
        case["parameters"]["scope"]["period"] = {"start": "2025-01-01T00:00:00Z", "end": "2025-02-01T00:00:00Z"}
        response = observed(self, invoke("qa", "answer", question="Survey 1 eligible invitations January 2025?", model=ScriptedModel(proposal(case)),
                                        connection=self.connection, registry=self.registry))
        SchemaChecks().named(response, "Refusal")
        self.assertIn(response["reason"], ("unsupported_scope", "unsupported_data"))
