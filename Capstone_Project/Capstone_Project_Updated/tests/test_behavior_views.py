"""25 chart and 25 report accuracy tests, plus automated-report failure paths."""

from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json

from behavior_support import check_bundle, invoke, observed
from contract_support import SchemaChecks, canonical_bytes, report_contract
from reference_oracle import load
from test_behavior_questions import FixtureBehaviorTest


class MetricTable(HTMLParser):
    """Collect only declared metric rows, excluding numerical SQL provenance text."""
    def __init__(self):
        super().__init__()
        self.current = None
        self.values = {}

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == "tr" and "data-figure-id" in attributes:
            self.current = attributes["data-figure-id"]
            self.values[self.current] = ""

    def handle_data(self, data):
        if self.current is not None:
            self.values[self.current] += data

    def handle_endtag(self, tag):
        if tag == "tr": self.current = None


def check_html(test, html, bundle):
    test.assertIn("SYNTHETIC DATA", html)
    table = MetricTable(); table.feed(html)
    test.assertEqual(set(table.values), {f["figure_id"] for f in bundle["figures"]})
    for figure in bundle["figures"]:
        text = table.values[figure["figure_id"]]
        expected = "no data" if figure["result"]["value"] is None else str(figure["result"]["value"])
        test.assertIn(expected, text.lower() if expected == "no data" else text)
        test.assertIn(figure["result"]["unit"], text)


class ChartAccuracyTests(FixtureBehaviorTest):
    pass


class ReportAccuracyTests(FixtureBehaviorTest):
    pass


def chart_test(case):
    def test(self):
        result = observed(self, invoke("charts", "build", connection=self.connection, registry=self.registry,
                                      metric_id=case["metric_id"], parameters=deepcopy(case["parameters"])))
        check_bundle(self, result["bundle"], case["expected_cells"], self.reference)
        check_html(self, result["html"], result["bundle"])
        for view in result["bundle"]["views"]:
            if view["kind"] in ("period_change", "segment_change"):
                self.assertEqual(view["interpretation"], "descriptive_only")
    test.__doc__ = f'{case["id"]}: every {case["metric_id"]}/{case["parameters"]["view"]} chart figure vs source SQL and independent values'
    return test


def report_test(case):
    def test(self):
        result = observed(self, invoke("reports", "generate", connection=self.connection, registry=self.registry,
                                      metric_id=case["metric_id"], parameters=deepcopy(case["parameters"]),
                                      report_period={"start": "2026-09-01T00:00:00Z", "end": "2026-10-01T00:00:00Z"},
                                      output_dir=Path(self.directory.name) / "reports", now="2026-10-01T00:05:00Z"))
        manifest, sidecar = result["manifest"], result["provenance"]
        self.assertEqual(manifest["period"], {"start": "2026-09-01T00:00:00Z", "end": "2026-10-01T00:00:00Z"})
        report_contract(SchemaChecks(), manifest, sidecar)
        check_bundle(self, sidecar["bundle"], case["expected_cells"], self.reference)
        check_html(self, result["html"], sidecar["bundle"])
        self.assertEqual(hashlib.sha256(result["html"].encode("utf-8")).hexdigest(), manifest["artifacts"]["html"]["sha256"])
        self.assertEqual(hashlib.sha256(canonical_bytes(sidecar)).hexdigest(), manifest["artifacts"]["provenance"]["sha256"])
        manifest_path = Path(result["manifest_path"])
        self.assertTrue(manifest_path.is_file())
        self.assertEqual(json.loads(manifest_path.read_text(encoding="utf-8")), manifest)
    test.__doc__ = f'{case["id"]}: every {case["metric_id"]}/{case["parameters"]["view"]} report figure vs source SQL, independent values and artifact hashes'
    return test


for case in load("view_cases.json")["cases"]:
    setattr(ChartAccuracyTests, "test_chart_" + case["id"].lower(), chart_test(case))
    setattr(ReportAccuracyTests, "test_report_" + case["id"].lower(), report_test(case))


class ReportJobTests(FixtureBehaviorTest):
    def test_reports_schedule_previous_month_at_utc_tick(self):
        config = {"survey": 1, "metric_versions": {"completion_rate": 1}, "template_version": 1}
        output = Path(self.directory.name) / "reports"
        before = observed(self, invoke("reports", "run_due", connection=self.connection, registry=self.registry,
                                       config=config, output_dir=output, now="2026-10-01T00:04:59Z"))
        self.assertEqual(before["published"], [])
        due = observed(self, invoke("reports", "run_due", connection=self.connection, registry=self.registry,
                                    config=config, output_dir=output, now="2026-10-01T00:05:00Z"))
        self.assertEqual(len(due["published"]), 1)
        self.assertEqual(due["published"][0]["period"], {"start": "2026-09-01T00:00:00Z", "end": "2026-10-01T00:00:00Z"})

    def test_reports_duplicate_tick_does_not_publish_twice(self):
        arguments = dict(connection=self.connection, registry=self.registry,
                         config={"survey": 1, "metric_versions": {"completion_rate": 1}, "template_version": 1},
                         output_dir=Path(self.directory.name) / "reports", now="2026-10-01T00:05:00Z")
        first = observed(self, invoke("reports", "run_due", **arguments))
        second = observed(self, invoke("reports", "run_due", **arguments))
        self.assertEqual(len(first["published"]), 1)
        self.assertEqual(second["published"], [])
        self.assertEqual(second["duplicates"], 1)

    def test_reports_outside_coverage_never_publish_success(self):
        output = Path(self.directory.name) / "reports"
        result = observed(self, invoke("reports", "run_due", connection=self.connection, registry=self.registry,
                                      config={"survey": 1, "metric_versions": {"completion_rate": 1}, "template_version": 1},
                                      output_dir=output, now="2026-11-01T00:05:00Z"))
        self.assertEqual(result["published"], [])
        self.assertEqual(result["failures"][0]["category"], "unsupported_coverage")
        self.assertFalse(list(output.glob("*.manifest.json")))

    def test_reports_revoked_definition_leaves_no_success_manifest(self):
        self.registry["metric_versions"]["completion_rate"]["state"] = "revoked"
        output = Path(self.directory.name) / "reports"
        result = observed(self, invoke("reports", "run_due", connection=self.connection, registry=self.registry,
                                      config={"survey": 1, "metric_versions": {"completion_rate": 1}, "template_version": 1},
                                      output_dir=output, now="2026-10-01T00:05:00Z"))
        self.assertEqual(result["published"], [])
        self.assertTrue(result["failures"])
        self.assertFalse(list(output.glob("*.manifest.json")))

    def test_reports_output_failure_cannot_publish_partial_success(self):
        output = Path(self.directory.name) / "not-a-directory"
        output.write_text("Synthetic fault-injection file", encoding="utf-8")
        result = observed(self, invoke("reports", "run_due", connection=self.connection, registry=self.registry,
                                      config={"survey": 1, "metric_versions": {"completion_rate": 1}, "template_version": 1},
                                      output_dir=output, now="2026-10-01T00:05:00Z"))
        self.assertEqual(result["published"], [])
        self.assertTrue(result["failures"])
        self.assertEqual(output.read_text(encoding="utf-8"), "Synthetic fault-injection file")
