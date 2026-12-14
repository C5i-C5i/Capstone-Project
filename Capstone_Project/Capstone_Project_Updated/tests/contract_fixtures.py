"""Fictional shape examples only; not the Step 6 verified question set or approvals."""

from copy import deepcopy


LABEL = "SYNTHETIC DATA - demonstration only"
DIGEST = "a" * 64
CATALOG_DIGEST = "b" * 64
PERIOD = {"start": "2026-09-01T00:00:00Z", "end": "2026-10-01T00:00:00Z"}
BASELINE = {"start": "2026-08-01T00:00:00Z", "end": "2026-09-01T00:00:00Z"}
SCOPE = {"survey": 1, "period": PERIOD}
METRICS = ("eligible_invitations", "completed_responses", "completion_rate",
           "satisfaction_valid_responses", "satisfaction_mean")
ROUNDING = "ROUND_HALF_UP; two decimals for ratios/means/point differences; exact integers for counts"


def envelope(**fields):
    return dict(request_id="example-request", synthetic=True,
                synthetic_label=LABEL, **fields)


def definition(metric="completion_rate", unit="percent"):
    return {
        "definition_key": metric + ":1", "metric_id": metric, "version": 1,
        "definition_sha256": DIGEST, "display_name": "Synthetic example " + metric,
        "meaning": "Illustrative contract definition; not an executable owner approval.",
        "population": "Eligible invitations in the UTC invitation cohort",
        "grain": "one invitation", "formula": "Illustrative approved-primitive description",
        "allowed_filters": ["survey", "period", "region"],
        "allowed_dimensions": ["survey_id", "region"],
        "joins": ["invitations to unique response"],
        "time_semantics": "Invitation cohort; completed before exclusive end",
        "exclusions": ["ineligible invitations", "partial responses"],
        "unit": unit, "missing_data_rule": "Empty denominator is no_data",
        "rounding": ROUNDING, "compiler_primitive": "synthetic_example",
        "compiler_version": 1, "dependencies": [], "synthetic": True,
        "state": "approved",
        "approval": {"event_id": "example-approval", "owner": "capstone-data-owner",
                     "approved_at": "2026-10-01T00:00:00Z", "definition_sha256": DIGEST},
    }


def snapshot():
    return {"snapshot_id": "example-snapshot", "logical_sha256": DIGEST,
            "file_sha256": "c" * 64, "schema_version": 1,
            "coverage": {"start": "2026-01-01T00:00:00Z", "end": "2026-10-01T00:00:00Z"},
            "as_of": "2026-10-01T00:00:00Z", "synthetic": True}


def bundle():
    # These operands and values illustrate payload shapes, not measured results.
    units = ("invitations", "responses", "percent", "responses", "points")
    values = (5, 3, "60.00", 2, "3.50")
    definitions = [definition(m, u) for m, u in zip(METRICS, units)]
    figures = []
    for index, (metric, unit, value) in enumerate(zip(METRICS, units, values)):
        figures.append({"figure_id": f"example-figure-{index}", "definition_key": metric + ":1",
                        "label": metric, "scope": deepcopy(SCOPE), "dimensions": {},
                        "result": {"status": "ok", "value": value, "unit": unit},
                        "source_query_ids": ["example-query"], "operand_figure_ids": [],
                        "derivation": "none"})
    query = {
        "query_id": "example-query", "definition_keys": [d["definition_key"] for d in definitions],
        "sql": (
            "SELECT COUNT(i.invitation_id) AS eligible_count, "
            "COALESCE(SUM(CASE WHEN r.status = 'completed' AND r.completed_at < :end THEN 1 ELSE 0 END), 0) AS completed_count, "
            "COALESCE(SUM(CASE WHEN r.status = 'completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN 1 ELSE 0 END), 0) AS valid_score_count, "
            "COALESCE(SUM(CASE WHEN r.status = 'completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN a.score ELSE 0 END), 0) AS score_sum "
            "FROM invitations i LEFT JOIN responses r ON r.invitation_id = i.invitation_id "
            "LEFT JOIN questions q ON q.survey_id = i.survey_id AND q.item_key = 'satisfaction' "
            "LEFT JOIN answers a ON a.response_id = r.response_id AND a.question_id = q.question_id "
            "WHERE i.eligible = 1 AND i.invited_at >= :start AND i.invited_at < :end AND i.survey_id = :survey_id"
        ),
        "bound_values": {**PERIOD, "survey_id": 1}, "scope": deepcopy(SCOPE),
        "snapshot_id": "example-snapshot",
        "validation": {"status": "validated", "plan_sha256": DIGEST,
                       "query_sha256": DIGEST, "parameters_sha256": DIGEST},
        "operand_rows": [{"row_index": 0, "dimensions": {},
                          "operands": {"eligible_count": 5, "completed_count": 3,
                                       "valid_score_count": 2, "score_sum": 7}}],
    }
    return {"snapshot": snapshot(), "catalog_sha256": CATALOG_DIGEST,
            "definitions": definitions, "queries": [query], "figures": figures,
            "views": [{"view_id": f"example-view-{i}", "kind": "scalar", "title": m,
                       "figure_ids": [f"example-figure-{i}"], "timezone": "UTC",
                       "interpretation": "not_applicable"} for i, m in enumerate(METRICS)]}


def answer():
    return envelope(outcome="answer", bundle=bundle(), refused_parts=[])


def change_bundle():
    result = bundle()
    result["definitions"].append(definition("period_change", "base_metric_unit"))
    result["definitions"][-1]["dependencies"] = ["completion_rate:1"]
    baseline_query = deepcopy(result["queries"][0])
    baseline_query["query_id"] = "example-baseline-query"
    baseline_query["scope"]["period"] = deepcopy(BASELINE)
    baseline_query["bound_values"] = {**BASELINE, "survey_id": 1}
    baseline_query["operand_rows"][0]["operands"]["eligible_count"] = 6
    result["queries"].append(baseline_query)
    baseline_figure = deepcopy(result["figures"][2])
    baseline_figure["figure_id"] = "example-baseline-figure"
    baseline_figure["scope"]["period"] = deepcopy(BASELINE)
    baseline_figure["source_query_ids"] = ["example-baseline-query"]
    baseline_figure["result"]["value"] = "50.00"
    difference = deepcopy(result["figures"][2])
    difference.update(figure_id="example-difference", definition_key="period_change:1",
                      label="Observed change", derivation="current_minus_baseline",
                      source_query_ids=["example-baseline-query", "example-query"],
                      operand_figure_ids=["example-baseline-figure", "example-figure-2"],
                      result={"status": "ok", "value": "10.00", "unit": "percentage_points"})
    result["figures"].extend([baseline_figure, difference])
    result["views"].append({"view_id": "example-change", "kind": "period_change",
                            "title": "Observed period change", "figure_ids": ["example-baseline-figure", "example-figure-2", "example-difference"],
                            "timezone": "UTC", "interpretation": "descriptive_only"})
    return result


def proposal(view="scalar"):
    parameters = {"view": view, "scope": deepcopy(SCOPE)}
    if view == "grouped":
        parameters["group_by"] = ["region"]
    if view == "period_change":
        parameters["baseline_period"] = deepcopy(BASELINE)
    if view == "segment_change":
        parameters["comparison"] = {"dimension": "region", "baseline": "north", "current": "south"}
    return {"action": "propose_metric", "metric_id": "completion_rate", "parameters": parameters}


def report():
    return {"report_id": "example-report", "job_id": "example-job", "attempt_id": "example-attempt",
            "state": "published", "synthetic": True, "synthetic_label": LABEL,
            "period": deepcopy(PERIOD), "scope": deepcopy(SCOPE),
            "generated_at": "2026-10-01T00:05:00Z", "snapshot": snapshot(),
            "catalog_sha256": CATALOG_DIGEST, "definition_keys": [m + ":1" for m in METRICS],
            "template_version": 1, "revision": 1, "origin": "scheduled",
            "artifacts": {"html": {"href": "/v1/reports/example-report/html", "sha256": DIGEST},
                          "provenance": {"href": "/v1/reports/example-report/provenance", "sha256": DIGEST}}}


def health(status="ready"):
    checks = {k: "ok" for k in ("service", "snapshot", "catalog", "read_only", "outputs", "audit")}
    checks.update(chat_configuration="configured", model_availability="not_probed")
    if status != "ready":
        checks["chat_configuration"] = "missing"
    return envelope(status=status, release_id="example-release", checks=checks)
