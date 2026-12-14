"""Independent record arithmetic. Never imports application code or executes SQL."""

from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path


FIXTURES = Path(__file__).parent / "fixtures"
METRICS = ("eligible_invitations", "completed_responses", "completion_rate",
           "satisfaction_valid_responses", "satisfaction_mean")
UNITS = dict(zip(METRICS, ("invitations", "responses", "percent", "responses", "points")))


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def rounded(value):
    """HALF_UP via integer division, independently of Decimal/SQLite/production."""
    magnitude, remainder = divmod(abs(value.numerator) * 100, value.denominator)
    if remainder * 2 >= value.denominator:
        magnitude += 1
    sign = "-" if value < 0 and magnitude else ""
    return f"{sign}{magnitude // 100}.{magnitude % 100:02d}"


def totals(fixture, scope):
    tables = fixture["tables"]
    responses = {r["invitation_id"]: r for r in tables["responses"]}
    satisfaction = {q["survey_id"]: q["question_id"] for q in tables["questions"]
                    if q["item_key"] == "satisfaction"}
    answers = {(a["response_id"], a["question_id"]): a["score"] for a in tables["answers"]}
    result = dict(eligible_count=0, completed_count=0, valid_score_count=0, score_sum=0)
    for invitation in tables["invitations"]:
        if not invitation["eligible"]:
            continue
        if scope["survey"] != "all" and invitation["survey_id"] != scope["survey"]:
            continue
        if "region" in scope and invitation["region_code"] != scope["region"]:
            continue
        if not scope["period"]["start"] <= invitation["invited_at"] < scope["period"]["end"]:
            continue
        result["eligible_count"] += 1
        response = responses.get(invitation["invitation_id"])
        if not response or response["status"] != "completed" or response["completed_at"] >= scope["period"]["end"]:
            continue
        result["completed_count"] += 1
        score = answers.get((response["response_id"], satisfaction[invitation["survey_id"]]))
        if score is not None:
            assert type(score) is int and 1 <= score <= 5
            result["valid_score_count"] += 1
            result["score_sum"] += score
    return result


def raw_metric(metric, operands):
    if metric == "eligible_invitations": return operands["eligible_count"]
    if metric == "completed_responses": return operands["completed_count"]
    if metric == "satisfaction_valid_responses": return operands["valid_score_count"]
    if metric == "completion_rate":
        return Fraction(100 * operands["completed_count"], operands["eligible_count"]) if operands["eligible_count"] else None
    if metric == "satisfaction_mean":
        return Fraction(operands["score_sum"], operands["valid_score_count"]) if operands["valid_score_count"] else None
    raise ValueError(metric)


def value(raw, unit):
    if raw is None:
        return {"status": "no_data", "value": None, "unit": unit, "reason": "no_data"}
    return {"status": "ok", "value": rounded(raw) if isinstance(raw, Fraction) else raw, "unit": unit}


def cell(fixture, metric, scope, dimensions=None):
    operands = totals(fixture, scope)
    return {"definition_key": metric + ":1", "scope": deepcopy(scope),
            "dimensions": dimensions or {}, "result": value(raw_metric(metric, operands), UNITS[metric]),
            "operands": operands}


def grouped_scopes(fixture, scope, groups):
    if not groups:
        return [(deepcopy(scope), {})]
    choices = []
    for group in groups:
        if group == "region":
            choices.append([scope["region"]] if "region" in scope else [r["region_code"] for r in fixture["tables"]["regions"]])
        else:
            choices.append([scope["survey"]] if scope["survey"] != "all" else [s["survey_id"] for s in fixture["tables"]["surveys"]])
    result = []
    for selected in product(*choices):
        filtered, dimensions = deepcopy(scope), dict(zip(groups, selected))
        for group, selection in dimensions.items():
            filtered["region" if group == "region" else "survey"] = selection
        result.append((filtered, dimensions))
    return result


def monthly_periods(period):
    year, month = int(period["start"][:4]), int(period["start"][5:7])
    start = period["start"]
    while start < period["end"]:
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        end = f"{year:04d}-{month:02d}-01T00:00:00Z"
        yield {"start": start, "end": end}
        start = end


def expected_cells(fixture, metric, parameters):
    view, scope = parameters["view"], parameters["scope"]
    if view == "monthly_trend":
        result = []
        for period in monthly_periods(scope["period"]):
            monthly = {**deepcopy(parameters), "view": "grouped" if parameters.get("group_by") else "scalar"}
            monthly["scope"]["period"] = period
            result.extend(expected_cells(fixture, metric, monthly))
        return result
    result = []
    for current_scope, dimensions in grouped_scopes(fixture, scope, parameters.get("group_by", [])):
        if view in ("scalar", "grouped"):
            entry = cell(fixture, metric, current_scope, dimensions)
            entry["scope"] = deepcopy(scope)
            result.append(entry)
            continue
        baseline_scope = deepcopy(current_scope)
        if view == "period_change":
            baseline_scope["period"] = deepcopy(parameters["baseline_period"])
        else:
            comparison = parameters["comparison"]
            field = "region" if comparison["dimension"] == "region" else "survey"
            baseline_scope[field], current_scope[field] = comparison["baseline"], comparison["current"]
        baseline = cell(fixture, metric, baseline_scope, dimensions)
        current = cell(fixture, metric, current_scope, dimensions)
        a = raw_metric(metric, baseline["operands"])
        b = raw_metric(metric, current["operands"])
        difference = None if a is None or b is None else b - a
        unit = "percentage_points" if metric == "completion_rate" else UNITS[metric]
        if parameters.get("group_by"):
            baseline["scope"] = {**deepcopy(scope), "period": deepcopy(parameters["baseline_period"])}
            current["scope"] = deepcopy(scope)
        result.extend([baseline, current, {"definition_key": view + ":1", "scope": deepcopy(current["scope"]),
                                         "dimensions": dimensions, "result": value(difference, unit),
                                         "operands": {"baseline": baseline["operands"], "current": current["operands"]}}])
    return result


def comparable(cells):
    """Canonical presentation comparison; operands are checked separately."""
    projected = [{k: c[k] for k in ("definition_key", "scope", "dimensions", "result")} for c in cells]
    return sorted(projected, key=lambda c: json.dumps(c, sort_keys=True))
