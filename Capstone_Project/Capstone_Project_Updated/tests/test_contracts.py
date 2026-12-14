"""Consumer contract tests: shapes, status mappings and provenance relations.

References QA-AC-01/03/04/05/06, KNOW-AC-01/02, VIEW-AC-07,
DEPLOY-AC-02 and SEC-AC-06. No API provider or behavior is implemented here.
"""

from copy import deepcopy
import hashlib
import json
import re
import unittest

import contract_fixtures as f
from contract_support import (
    ROOT, ContractError, SchemaChecks, answer_contract, bundle_invariants,
    canonical_bytes, proposal_invariants, report_contract, request_contract, response_contract,
)


class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks = SchemaChecks()
        cls.schema = cls.checks.documents["schema.json"]
        cls.api = cls.checks.documents["openapi.json"]

    def test_schema_vocabulary_and_all_local_references(self):
        self.assertEqual(self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.checks.lint(self.schema)
        def walk(value):
            if isinstance(value, dict):
                if "$ref" in value:
                    self.checks.resolve(value["$ref"], "openapi.json")
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        walk(self.api)

    def test_openapi_path_methods_are_read_only_business_operations(self):
        expected = {"/v1/chat", "/v1/metrics", "/v1/reports", "/v1/reports/{report_id}",
                    "/v1/reports/{report_id}/html", "/v1/reports/{report_id}/provenance", "/v1/health"}
        self.assertEqual(set(self.api["paths"]), expected)
        self.assertEqual(self.api["openapi"], "3.1.1")
        ids = []
        for path, methods in self.api["paths"].items():
            self.assertEqual(set(methods), {"post"} if path == "/v1/chat" else {"get"})
            for op in methods.values():
                ids.append(op["operationId"])
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.api["servers"][0]["url"], "http://127.0.0.1:8000")

    def test_openapi_reuses_schema_shapes_without_copies(self):
        for schema in self.api["components"]["schemas"].values():
            self.assertEqual(set(schema), {"$ref"})
            self.assertTrue(schema["$ref"].startswith("./schema.json#/$defs/"))
        for path, methods in self.api["paths"].items():
            for op in methods.values():
                for status, response in op["responses"].items():
                    if path.endswith("/html") and status == "200":
                        continue
                    self.assertEqual(set(response["content"]["application/json"]["schema"]), {"$ref"})

    def test_openapi_acceptance_criteria_resolve_to_specs(self):
        defined = set()
        for path in (ROOT / "specs").glob("*.md"):
            defined.update(re.findall(r"\b[A-Z]+-AC-\d{2}\b", path.read_text(encoding="utf-8")))
        for methods in self.api["paths"].values():
            for op in methods.values():
                self.assertTrue(op["x-acceptance-criteria"])
                self.assertLessEqual(set(op["x-acceptance-criteria"]), defined)

    def test_request_minimal_and_typed_context_examples(self):
        for value in ({"question": "What metrics are supported?"},
                      {"question": "Completion rate?", "context": {"survey": "all", "period": f.PERIOD, "region": "north"}}):
            self.checks.named(value, "ChatRequest")
            self.checks.validate(value, self.schema)

    def test_request_rejects_secret_sql_model_and_approval_controls(self):
        for key in ("sql", "api_key", "model", "approved", "template", "answer", "definition_version"):
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.checks.named({"question": "Completion rate?", key: "untrusted"}, "ChatRequest")

    def test_request_question_and_nested_field_limits(self):
        for request in ({}, {"question": ""}, {"question": "  \n"}, {"question": "x" * 2001},
                        {"question": "ok", "context": {"survey": True}},
                        {"question": "ok", "context": {"region": "elsewhere"}},
                        {"question": "ok", "context": {"sql": "SELECT 1"}}):
            with self.subTest(request=request), self.assertRaises(ContractError):
                self.checks.named(request, "ChatRequest")

    def test_request_raw_bytes_duplicate_keys_and_utf8(self):
        self.assertEqual(request_contract(self.checks, b'{"question":"hello"}'), {"question": "hello"})
        for raw in (b'\xff', b'{"question":"one","question":"two"}', b'{"question":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(ContractError):
                request_contract(self.checks, raw)
        with self.assertRaises(ContractError):
            request_contract(self.checks, b' ' * 16385)

    def test_model_proposes_all_five_supported_views(self):
        for view in ("scalar", "grouped", "monthly_trend", "period_change", "segment_change"):
            value = f.proposal(view)
            self.checks.named(value, "ModelProposal")
            proposal_invariants(value)

    def test_model_clarify_and_refuse_use_closed_reason_enums(self):
        for value in ({"action": "clarify", "missing_fields": ["period"]},
                      {"action": "refuse", "reason": "causal_claim"}):
            self.checks.named(value, "ModelProposal")
        for value in ({"action": "refuse", "reason": "anything"},
                      {"action": "clarify", "missing_fields": []},
                      {"action": "refuse", "reason": "causal_claim", "message": "model prose"}):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.named(value, "ModelProposal")

    def test_model_rejects_sql_answer_values_and_unknown_metrics(self):
        for key in ("sql", "answer", "value", "result", "approved", "version"):
            value = f.proposal()
            value[key] = 42
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.checks.named(value, "ModelProposal")
        value = f.proposal()
        value["metric_id"] = "revenue"
        with self.assertRaises(ContractError):
            self.checks.named(value, "ModelProposal")

    def test_model_nested_fields_and_view_requirements(self):
        cases = []
        value = f.proposal("period_change"); del value["parameters"]["baseline_period"]; cases.append(value)
        value = f.proposal("grouped"); value["parameters"]["group_by"] = ["participant_id"]; cases.append(value)
        value = f.proposal("grouped"); value["parameters"]["group_by"] = ["region", "region"]; cases.append(value)
        value = f.proposal(); value["parameters"]["scope"]["sql"] = "SELECT 1"; cases.append(value)
        value = f.proposal(); value["parameters"]["scope"]["survey"] = True; cases.append(value)
        value = f.proposal(); value["parameters"]["baseline_period"] = deepcopy(f.BASELINE); cases.append(value)
        for value in cases:
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.named(value, "ModelProposal")

    def test_model_period_and_segment_relational_invariants(self):
        cases = []
        value = f.proposal(); value["parameters"]["scope"]["period"]["end"] = f.PERIOD["start"]; cases.append(value)
        value = f.proposal("period_change"); value["parameters"]["baseline_period"] = deepcopy(f.PERIOD); cases.append(value)
        value = f.proposal("segment_change"); value["parameters"]["comparison"]["current"] = "north"; cases.append(value)
        value = f.proposal("monthly_trend"); value["parameters"]["scope"]["period"]["start"] = "2026-09-02T00:00:00Z"; cases.append(value)
        value = f.proposal("monthly_trend"); value["parameters"]["scope"]["period"]["start"] = "2020-01-01T00:00:00Z"; cases.append(value)
        for value in cases:
            self.checks.named(value, "ModelProposal")
            with self.subTest(value=value), self.assertRaises(ContractError):
                proposal_invariants(value)

    def test_all_chat_outcomes_have_distinct_shapes_and_statuses(self):
        cases = [(200, f.answer()),
                 (200, f.envelope(outcome="clarification", missing_fields=["period"], message="Specify a UTC period.")),
                 (200, f.envelope(outcome="refusal", reason="causal_claim", message="Causal attribution is unsupported.")),
                 (503, f.envelope(outcome="operational_error", category="model_unavailable", message="Model unavailable.", retryable=True)),
                 (400, f.envelope(outcome="validation_error", category="invalid_request", message="Invalid request."))]
        for status, payload in cases:
            response_contract(self.checks, "/v1/chat", status, payload)

    def test_wrong_status_outcome_pair_is_rejected(self):
        error = f.envelope(outcome="operational_error", category="request_timeout", message="Deadline exceeded.", retryable=True)
        with self.assertRaises(ContractError):
            response_contract(self.checks, "/v1/chat", 200, error)
        with self.assertRaises(ContractError):
            response_contract(self.checks, "/v1/chat", 503, f.answer())

    def test_error_category_matches_http_status(self):
        for status, category in ((500, "model_output_invalid"), (503, "model_unavailable"), (504, "request_timeout")):
            value = f.envelope(outcome="operational_error", category=category, message="Safe failure.", retryable=False)
            response_contract(self.checks, "/v1/chat", status, value)
        wrong = f.envelope(outcome="operational_error", category="request_timeout", message="Deadline.", retryable=False)
        with self.assertRaises(ContractError): response_contract(self.checks, "/v1/chat", 503, wrong)

    def test_refusal_cannot_contain_numbers_or_bundle(self):
        for key, value in (("value", "15.00"), ("bundle", f.bundle()), ("figures", [])):
            payload = f.envelope(outcome="refusal", reason="unsupported_metric", message="Unsupported metric.")
            payload[key] = value
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.checks.named(payload, "ChatOutcome")

    def test_answer_base_and_derived_examples_have_complete_lineage(self):
        answer_contract(self.checks, f.answer())
        answer_contract(self.checks, f.envelope(outcome="answer", bundle=f.change_bundle(), refused_parts=[]))

    def test_mixed_answer_explicitly_separates_refused_part(self):
        value = f.answer()
        value["refused_parts"] = [{"part_id": "causal-part", "reason": "causal_claim", "message": "Descriptive comparison only; no causal attribution."}]
        answer_contract(self.checks, value)

    def test_exact_decimal_and_integer_numeric_shapes(self):
        for value in ({"status": "ok", "value": 0, "unit": "responses"},
                      {"status": "ok", "value": "3.50", "unit": "points"},
                      {"status": "ok", "value": "-2.25", "unit": "percentage_points"},
                      {"status": "no_data", "value": None, "unit": "percent", "reason": "no_data"}):
            self.checks.named(value, "NumericValue")
        for raw in (3.5, "3.5", "03.50", "NaN", "3.500"):
            with self.subTest(raw=raw), self.assertRaises(ContractError):
                self.checks.named({"status": "ok", "value": raw, "unit": "points"}, "NumericValue")

    def test_no_data_is_null_and_never_a_count_fallback(self):
        value = f.answer()
        value["bundle"]["figures"][2]["result"] = {"status": "no_data", "value": None, "unit": "percent", "reason": "no_data"}
        answer_contract(self.checks, value)
        value["bundle"]["figures"][0]["result"] = {"status": "no_data", "value": None, "unit": "invitations", "reason": "no_data"}
        with self.assertRaises(ContractError):
            answer_contract(self.checks, value)

    def test_answer_requires_synthetic_label_and_provenance_fields(self):
        for key in ("synthetic", "synthetic_label", "request_id", "bundle"):
            value = f.answer(); del value[key]
            with self.subTest(key=key), self.assertRaises(ContractError):
                answer_contract(self.checks, value)
        value = f.answer(); value["synthetic"] = False
        with self.assertRaises(ContractError):
            answer_contract(self.checks, value)

    def test_definition_is_approved_complete_and_matches_exact_identity(self):
        for field in ("approval", "formula", "population", "time_semantics", "missing_data_rule", "display_name"):
            value = f.definition(); del value[field]
            with self.subTest(field=field), self.assertRaises(ContractError):
                self.checks.named(value, "MetricDefinition")
        for state in ("draft", "revoked"):
            value = f.definition(); value["state"] = state
            with self.subTest(state=state), self.assertRaises(ContractError):
                self.checks.named(value, "MetricDefinition")
        for mutate in (lambda d: d.update(version=2), lambda d: d["approval"].update(definition_sha256="f" * 64)):
            value = f.bundle(); mutate(value["definitions"][0])
            self.checks.named(value, "ResultBundle")
            with self.assertRaises(ContractError): bundle_invariants(value)

    def test_bundle_rejects_duplicate_and_dangling_provenance_ids(self):
        mutations = [lambda b: b["definitions"].append(deepcopy(b["definitions"][0])),
                     lambda b: b["queries"].append(deepcopy(b["queries"][0])),
                     lambda b: b["figures"].append(deepcopy(b["figures"][0])),
                     lambda b: b["figures"][0].update(source_query_ids=["missing"]),
                     lambda b: b["views"][0].update(figure_ids=["missing"]),
                     lambda b: b["definitions"][0].update(dependencies=["period_change:1"])]
        for mutate in mutations:
            value = f.bundle(); mutate(value)
            self.checks.named(value, "ResultBundle")
            with self.subTest(mutation=mutate), self.assertRaises(ContractError): bundle_invariants(value)

    def test_bundle_rejects_orphan_figures_and_wrong_units(self):
        value = f.bundle(); value["views"].pop()
        with self.assertRaises(ContractError): bundle_invariants(value)
        value = f.bundle(); value["figures"][0]["result"]["value"] = -1
        with self.assertRaises(ContractError): bundle_invariants(value)
        value = f.bundle(); value["figures"][2]["result"]["unit"] = "points"
        with self.assertRaises(ContractError): bundle_invariants(value)

    def test_query_snapshot_scope_and_bindings_are_consistent(self):
        mutations = [lambda b: b["queries"][0].update(snapshot_id="another-snapshot"),
                     lambda b: b["queries"][0]["bound_values"].update(survey_id=2),
                     lambda b: b["queries"][0]["operand_rows"][0].update(row_index=1),
                     lambda b: b["queries"][0]["scope"]["period"].update(start="2025-01-01T00:00:00Z"),
                     lambda b: b["snapshot"].update(as_of="2026-09-01T00:00:00Z")]
        for mutate in mutations:
            value = f.bundle(); mutate(value)
            self.checks.named(value, "ResultBundle")
            with self.subTest(mutation=mutate), self.assertRaises(ContractError): bundle_invariants(value)

    def test_figure_source_row_is_unique_and_matches_dimensions(self):
        for mutate in (lambda b: b["figures"][0].update(dimensions={"region": "north"}),
                       lambda b: b["queries"][0]["operand_rows"].append({"row_index": 1, "dimensions": {}, "operands": {"eligible_count": 5}})):
            value = f.bundle(); mutate(value)
            self.checks.named(value, "ResultBundle")
            with self.assertRaises(ContractError): bundle_invariants(value)

    def test_derived_lineage_requires_operands_queries_and_no_cycles(self):
        mutations = [lambda b: b["figures"][-1].update(operand_figure_ids=["missing", "example-figure-2"]),
                     lambda b: b["figures"][-1].update(operand_figure_ids=["example-difference", "example-figure-2"]),
                     lambda b: b["figures"][-1].update(source_query_ids=["example-query"]),
                     lambda b: b["views"][-1].update(interpretation="not_applicable")]
        for mutate in mutations:
            value = f.change_bundle(); mutate(value)
            self.checks.named(value, "ResultBundle")
            with self.subTest(mutation=mutate), self.assertRaises(ContractError): bundle_invariants(value)

    def test_payload_and_result_cardinality_limits(self):
        value = f.answer(); value["bundle"]["figures"] *= 201
        with self.assertRaises(ContractError): answer_contract(self.checks, value)
        value = f.answer(); value["bundle"]["queries"][0]["operand_rows"] *= 1001
        with self.assertRaises(ContractError): answer_contract(self.checks, value)

    def test_total_operand_row_limit_spans_multiple_queries(self):
        value = f.bundle()
        second = deepcopy(value["queries"][0]); second["query_id"] = "second-query"
        value["queries"].append(second)
        for query in value["queries"]:
            query["operand_rows"] = [{"row_index": i, "dimensions": {}, "operands": {"eligible_count": 1}} for i in range(501)]
        self.checks.named(value, "ResultBundle")
        with self.assertRaisesRegex(ContractError, "total aggregate rows"): bundle_invariants(value)

    def test_serialized_answer_byte_limit_is_enforced(self):
        value = f.answer()
        source = deepcopy(value["bundle"]["queries"][0])
        source["sql"] += " " * 15000
        for i in range(80):
            query = deepcopy(source); query["query_id"] = f"oversize-query-{i}"
            value["bundle"]["queries"].append(query)
        self.checks.named(value, "Answer")
        self.assertGreater(len(canonical_bytes(value)), 1048576)
        with self.assertRaisesRegex(ContractError, "payload limit"): answer_contract(self.checks, value)

    def test_catalog_and_report_routes_have_positive_examples(self):
        response_contract(self.checks, "/v1/metrics", 200, f.envelope(catalog_sha256=f.CATALOG_DIGEST, definitions=[f.definition()]))
        response_contract(self.checks, "/v1/reports", 200, f.envelope(reports=[f.report()], next_cursor=None))
        response_contract(self.checks, "/v1/reports/{report_id}", 200, f.envelope(report=f.report()))
        sidecar = {"synthetic": True, "synthetic_label": f.LABEL, "report_id": "example-report", "job_id": "example-job", "attempt_id": "example-attempt", "bundle": f.bundle()}
        response_contract(self.checks, "/v1/reports/{report_id}/provenance", 200, f.envelope(provenance=sidecar))

    def test_report_manifest_has_only_published_immutable_artifacts(self):
        for mutate in (lambda r: r.update(state="failed"), lambda r: r["artifacts"].pop("provenance"),
                       lambda r: r["artifacts"]["html"].update(href="../../outside.html"),
                       lambda r: r.update(synthetic=False)):
            value = f.report(); mutate(value)
            with self.subTest(mutation=mutate), self.assertRaises(ContractError): self.checks.named(value, "ReportManifest")

    def test_report_manifest_and_sidecar_share_pinned_identity(self):
        sidecar = {"synthetic": True, "synthetic_label": f.LABEL, "report_id": "example-report", "job_id": "example-job", "attempt_id": "example-attempt", "bundle": f.bundle()}
        report_contract(self.checks, f.report(), sidecar)
        for mutate in (lambda r: r["scope"]["period"].update(start=f.BASELINE["start"]),
                       lambda r: r["artifacts"]["html"].update(href="/v1/reports/another/html"),
                       lambda r: r.update(catalog_sha256="f" * 64),
                       lambda r: r.update(attempt_id="another-attempt")):
            value = f.report(); mutate(value)
            self.checks.named(value, "ReportManifest")
            with self.assertRaises(ContractError): report_contract(self.checks, value, sidecar)

    def test_report_ids_and_cursors_cannot_be_paths(self):
        for value in ("../secret", "C:\\secret", "/tmp/report", "https://example.invalid", "%2e%2e"):
            with self.subTest(value=value), self.assertRaises(ContractError): self.checks.named(value, "OpaqueId")

    def test_report_sidecar_canonical_hash_excludes_access_wrapper(self):
        sidecar = {"synthetic": True, "synthetic_label": f.LABEL, "report_id": "example-report", "job_id": "example-job", "attempt_id": "example-attempt", "bundle": f.bundle()}
        self.checks.named(sidecar, "ReportSidecar")
        first = f.envelope(provenance=sidecar); second = deepcopy(first); second["request_id"] = "another-access"
        digest = lambda value: hashlib.sha256(canonical_bytes(value)).hexdigest()
        self.assertEqual(digest(first["provenance"]), digest(second["provenance"]))
        self.assertNotEqual(digest(first), digest(second))
        second["provenance"]["bundle"]["figures"][0]["result"]["value"] = 6
        self.assertNotEqual(digest(sidecar), digest(second["provenance"]))

    def test_health_ready_and_not_ready_have_honest_statuses(self):
        response_contract(self.checks, "/v1/health", 200, f.health())
        response_contract(self.checks, "/v1/health", 503, f.health("not_ready"))
        response_contract(self.checks, "/v1/health", 503, f.health("degraded"))
        for status, value in ((200, f.health("not_ready")), (503, f.health())):
            with self.subTest(status=status), self.assertRaises(ContractError): response_contract(self.checks, "/v1/health", status, value)
        value = f.health(); value["checks"]["audit"] = "failed"
        with self.assertRaises(ContractError): response_contract(self.checks, "/v1/health", 200, value)

    def test_report_html_has_security_policy_and_no_store_contract(self):
        response = self.api["paths"]["/v1/reports/{report_id}/html"]["get"]["responses"]["200"]
        self.assertIn("text/html", response["content"])
        policy = response["headers"]["Content-Security-Policy"]["schema"]["const"]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertEqual(response["headers"]["Cache-Control"]["schema"]["const"], "no-store")

    def test_every_operation_defines_errors_and_correlation_headers(self):
        for methods in self.api["paths"].values():
            for operation in methods.values():
                self.assertLessEqual({"400", "403", "404", "405", "413", "415", "500", "503", "504"}, operation["responses"].keys())
                for response in operation["responses"].values():
                    self.assertIn("X-Request-ID", response["headers"])
                    self.assertEqual(response["headers"]["Cache-Control"]["schema"]["const"], "no-store")
                    self.assertEqual(response["headers"]["X-Content-Type-Options"]["schema"]["const"], "nosniff")
                self.assertIn(operation["responses"]["405"]["headers"]["Allow"]["schema"]["const"], ("GET", "POST"))


if __name__ == "__main__":
    unittest.main()
