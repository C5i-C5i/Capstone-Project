"""Test-only checks for the schema vocabulary used by this repository.

Not a general JSON Schema/OpenAPI validator and not production API validation.
No application modules, network calls or third-party dependencies are used.
"""

from datetime import datetime
import json
import math
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"


class ContractError(AssertionError):
    pass


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ContractError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ContractError(f"Nonfinite JSON constant: {value}")

    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=invalid_constant)
    except (ValueError, TypeError) as exc:
        raise ContractError("Invalid JSON") from exc


def require(condition, message):
    if not condition:
        raise ContractError(message)


def equal(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(equal(left[k], right[k]) for k in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(equal(a, b) for a, b in zip(left, right))
    return left == right


class SchemaChecks:
    """Strictly bounded evaluator; unknown keywords/formats fail the checks."""

    KEYWORDS = {
        "$schema", "$id", "$ref", "$defs", "title", "description", "type",
        "properties", "required", "additionalProperties", "minProperties",
        "enum", "const", "oneOf", "items", "minItems", "maxItems",
        "uniqueItems", "minLength", "maxLength", "pattern", "format",
        "minimum", "maximum",
    }

    def __init__(self):
        self.documents = {
            name: strict_json((CONTRACTS / name).read_text(encoding="utf-8"))
            for name in ("schema.json", "openapi.json")
        }

    def resolve(self, reference, document="schema.json"):
        require(isinstance(reference, str), "Reference must be a string")
        filename, marker, fragment = reference.partition("#")
        require(marker and fragment.startswith("/"), "Only local JSON pointers are supported")
        if filename:
            require(filename in ("./schema.json", "schema.json", "./openapi.json", "openapi.json"),
                    "Remote or traversing references are forbidden")
            document = filename.removeprefix("./")
        current = self.documents[document]
        for token in fragment[1:].split("/"):
            key = token.replace("~1", "/").replace("~0", "~")
            require(isinstance(current, dict) and key in current, "Unresolved reference")
            current = current[key]
        return current, document

    def lint(self, schema, document="schema.json"):
        require(isinstance(schema, (dict, bool)), "Schema must be object or boolean")
        if isinstance(schema, bool):
            return
        unknown = {k for k in schema if k not in self.KEYWORDS and not k.startswith("x-")}
        require(not unknown, f"Unsupported schema keywords: {sorted(unknown)}")
        if "$ref" in schema:
            self.resolve(schema["$ref"], document)
        if "format" in schema:
            require(schema["format"] == "date-time", "Unsupported format")
        if "pattern" in schema:
            re.compile(schema["pattern"])
        if "type" in schema:
            require(schema["type"] in {"object", "array", "string", "integer", "number", "boolean", "null"},
                    "Unsupported schema type")
        if schema.get("type") == "object":
            require(schema.get("additionalProperties") is False, "Data objects must be closed")
            require(set(schema.get("required", [])) <= set(schema.get("properties", {})),
                    "Required field missing from properties")
        for collection in ("properties", "$defs"):
            for child in schema.get(collection, {}).values():
                self.lint(child, document)
        for child in schema.get("oneOf", []):
            self.lint(child, document)
        if "items" in schema:
            self.lint(schema["items"], document)
        if isinstance(schema.get("additionalProperties"), dict):
            self.lint(schema["additionalProperties"], document)

    def validate(self, value, schema, document="schema.json", path="$"):
        self.lint(schema, document)
        self._validate(value, schema, document, path)

    def named(self, value, name):
        self.validate(value, self.documents["schema.json"]["$defs"][name])

    def _validate(self, value, schema, document, path):
        if isinstance(schema, bool):
            require(schema, f"{path}: false schema")
            return
        if "$ref" in schema:
            resolved, other = self.resolve(schema["$ref"], document)
            self._validate(value, resolved, other, path)
        if "oneOf" in schema:
            successes = 0
            for branch in schema["oneOf"]:
                try:
                    self._validate(value, branch, document, path)
                    successes += 1
                except ContractError:
                    pass
            require(successes == 1, f"{path}: expected exactly one matching branch, got {successes}")
        numeric = isinstance(value, (int, float)) and not isinstance(value, bool)
        if numeric:
            require(not isinstance(value, float) or math.isfinite(value), f"{path}: nonfinite number")
        if "type" in schema:
            valid = {
                "object": isinstance(value, dict), "array": isinstance(value, list),
                "string": isinstance(value, str), "boolean": isinstance(value, bool),
                "null": value is None, "number": numeric,
                "integer": numeric and (not isinstance(value, float) or value.is_integer()),
            }
            require(valid[schema["type"]], f"{path}: wrong type")
        if "const" in schema:
            require(equal(value, schema["const"]), f"{path}: wrong constant")
        if "enum" in schema:
            require(any(equal(value, candidate) for candidate in schema["enum"]), f"{path}: wrong enum")
        if numeric:
            require("minimum" not in schema or value >= schema["minimum"], f"{path}: below minimum")
            require("maximum" not in schema or value <= schema["maximum"], f"{path}: above maximum")
        if isinstance(value, str):
            require(len(value) >= schema.get("minLength", 0), f"{path}: too short")
            require(len(value) <= schema.get("maxLength", math.inf), f"{path}: too long")
            if "pattern" in schema:
                require(re.search(schema["pattern"], value) is not None, f"{path}: pattern mismatch")
            if schema.get("format") == "date-time":
                try:
                    datetime.fromisoformat(value.replace("Z", "+00:00"))
                except ValueError as exc:
                    raise ContractError(f"{path}: impossible timestamp") from exc
        if isinstance(value, dict):
            require(set(schema.get("required", [])) <= value.keys(), f"{path}: missing fields")
            require(len(value) >= schema.get("minProperties", 0), f"{path}: too few properties")
            properties = schema.get("properties", {})
            if schema.get("additionalProperties") is False:
                require(value.keys() <= properties.keys(), f"{path}: unexpected fields")
            for key, child in properties.items():
                if key in value:
                    self._validate(value[key], child, document, f"{path}.{key}")
        if isinstance(value, list):
            require(len(value) >= schema.get("minItems", 0), f"{path}: too few items")
            require(len(value) <= schema.get("maxItems", math.inf), f"{path}: too many items")
            if schema.get("uniqueItems"):
                for i, item in enumerate(value):
                    require(not any(equal(item, earlier) for earlier in value[:i]), f"{path}: duplicate item")
            if "items" in schema:
                for i, item in enumerate(value):
                    self._validate(item, schema["items"], document, f"{path}[{i}]")


def period_order(period):
    require(period["start"] < period["end"], "Empty or reversed period")


def proposal_invariants(proposal):
    """Cross-field contract checks, not metric execution or intent recognition."""
    if proposal["action"] != "propose_metric":
        return
    p = proposal["parameters"]
    period_order(p["scope"]["period"])
    if p["view"] == "period_change":
        period_order(p["baseline_period"])
        a, b = p["baseline_period"], p["scope"]["period"]
        require(a["end"] <= b["start"] or b["end"] <= a["start"], "Comparison periods overlap")
    if p["view"] == "segment_change":
        require(p["comparison"]["baseline"] != p["comparison"]["current"], "Identical comparison segments")
    if p["view"] == "monthly_trend":
        start, end = p["scope"]["period"]["start"], p["scope"]["period"]["end"]
        require(start[8:] == "01T00:00:00Z" and end[8:] == "01T00:00:00Z", "Trend needs full calendar months")
        months = (int(end[:4]) - int(start[:4])) * 12 + int(end[5:7]) - int(start[5:7])
        require(months <= 24, "Too many monthly buckets")


def bundle_invariants(bundle):
    """Require resolvable provenance; never claim a declared approval/SQL is genuine."""
    snapshot = bundle["snapshot"]
    period_order(snapshot["coverage"])
    require(snapshot["coverage"]["end"] <= snapshot["as_of"], "Coverage exceeds snapshot as-of")
    definitions = {d["definition_key"]: d for d in bundle["definitions"]}
    queries = {q["query_id"]: q for q in bundle["queries"]}
    figures = {f["figure_id"]: f for f in bundle["figures"]}
    require(len(definitions) == len(bundle["definitions"]), "Duplicate definition key")
    require(len(queries) == len(bundle["queries"]), "Duplicate query ID")
    require(len(figures) == len(bundle["figures"]), "Duplicate figure ID")
    require(len({v["view_id"] for v in bundle["views"]}) == len(bundle["views"]), "Duplicate view ID")
    require(sum(len(q["operand_rows"]) for q in queries.values()) <= 1000, "Too many total aggregate rows")
    for d in definitions.values():
        require(d["definition_key"] == f'{d["metric_id"]}:{d["version"]}', "Definition version/key mismatch")
        require(d["definition_sha256"] == d["approval"]["definition_sha256"], "Approval digest mismatch")
        require(set(d["dependencies"]) <= definitions.keys(), "Unresolved definition dependency")
    for q in queries.values():
        require(q["snapshot_id"] == snapshot["snapshot_id"], "Query snapshot mismatch")
        require(set(q["definition_keys"]) <= definitions.keys(), "Query references unknown definition")
        scope = q["scope"]
        period_order(scope["period"])
        require(snapshot["coverage"]["start"] <= scope["period"]["start"] and
                scope["period"]["end"] <= snapshot["coverage"]["end"], "Query outside coverage")
        expected = {"start": scope["period"]["start"], "end": scope["period"]["end"]}
        if scope["survey"] != "all":
            expected["survey_id"] = scope["survey"]
        if "region" in scope:
            expected["region"] = scope["region"]
        require(equal(q["bound_values"], expected), "Query parameters/scope mismatch")
        indices = [r["row_index"] for r in q["operand_rows"]]
        require(indices == list(range(len(indices))), "Noncontiguous operand row indices")
    for f in figures.values():
        require(f["definition_key"] in definitions, "Figure definition missing")
        require(set(f["source_query_ids"]) <= queries.keys(), "Figure query missing")
        require(set(f["operand_figure_ids"]) <= figures.keys(), "Derived operand missing")
        require(f["figure_id"] not in f["operand_figure_ids"], "Self-referential figure")
        period_order(f["scope"]["period"])
        if f["derivation"] == "none":
            definition = definitions[f["definition_key"]]
            require(f["result"]["unit"] == definition["unit"], "Base figure unit mismatch")
            if definition["unit"] in ("responses", "invitations"):
                require(f["result"]["status"] == "ok" and f["result"]["value"] >= 0,
                        "Base counts must be nonnegative integers, not no_data")
            require(not f["operand_figure_ids"], "Base figure has derivation operands")
            matching_rows = [row for qid in f["source_query_ids"]
                             if f["definition_key"] in queries[qid]["definition_keys"]
                             and f["scope"] == queries[qid]["scope"]
                             for row in queries[qid]["operand_rows"]
                             if row["dimensions"] == f["dimensions"]]
            require(len(matching_rows) == 1, "Base figure needs one matching source row/scope/definition")
        else:
            require(len(f["operand_figure_ids"]) == 2, "Difference needs baseline and current operands")
            require(definitions[f["definition_key"]]["metric_id"] in ("period_change", "segment_change"),
                    "Difference lacks an approved derivation identity")
            operand_queries = set().union(*(set(figures[i]["source_query_ids"]) for i in f["operand_figure_ids"]))
            require(set(f["source_query_ids"]) == operand_queries, "Difference omits operand query lineage")
    def visit(identifier, active):
        require(identifier not in active, "Cyclic figure lineage")
        for operand in figures[identifier]["operand_figure_ids"]:
            visit(operand, active | {identifier})
    for identifier in figures:
        visit(identifier, set())
    referenced = set()
    for view in bundle["views"]:
        require(set(view["figure_ids"]) <= figures.keys(), "View figure missing")
        referenced.update(view["figure_ids"])
        if view["kind"] in ("period_change", "segment_change"):
            require(view["interpretation"] == "descriptive_only", "Change must be descriptive")
    require(referenced == figures.keys(), "Figure orphaned from presentation")


def response_contract(checks, path, status, payload):
    operation = next(iter(checks.documents["openapi.json"]["paths"][path].values()))
    response = operation["responses"][str(status)]
    media = "text/html" if status == 200 and path.endswith("/html") else "application/json"
    checks.validate(payload, response["content"][media]["schema"], "openapi.json")
    if path == "/v1/chat":
        allowed = checks.documents["openapi.json"]["x-chat-status-outcome-rules"][str(status)]
        require(payload["outcome"] in allowed, "HTTP status/outcome mismatch")
        if status != 200:
            categories = checks.documents["openapi.json"]["x-chat-error-category-rules"][str(status)]
            require(payload["category"] in categories, "HTTP status/error category mismatch")
    if path == "/v1/health" and status in (200, 503):
        ready = payload["status"] == "ready"
        require(ready == (status == 200), "Health status/HTTP mismatch")
        if ready:
            require(all(v == "ok" for k, v in payload["checks"].items()
                        if k not in ("chat_configuration", "model_availability")), "Ready health has failed checks")
            require(payload["checks"]["chat_configuration"] == "configured", "Ready chat is unconfigured")


def request_contract(checks, raw):
    require(len(raw) <= 16384, "Request exceeds byte limit")
    try:
        value = strict_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ContractError("Invalid UTF-8") from exc
    checks.named(value, "ChatRequest")
    return value


def answer_contract(checks, value):
    checks.named(value, "Answer")
    require(len(canonical_bytes(value)) <= 1048576, "Answer exceeds payload limit")
    bundle_invariants(value["bundle"])


def report_contract(checks, manifest, sidecar=None):
    checks.named(manifest, "ReportManifest")
    period_order(manifest["period"])
    require(manifest["period"] == manifest["scope"]["period"], "Report period/scope mismatch")
    for kind in ("html", "provenance"):
        require(manifest["artifacts"][kind]["href"] == f'/v1/reports/{manifest["report_id"]}/{kind}',
                "Report artifact identity mismatch")
    if sidecar is not None:
        checks.named(sidecar, "ReportSidecar")
        bundle_invariants(sidecar["bundle"])
        for key in ("report_id", "job_id", "attempt_id"):
            require(sidecar[key] == manifest[key], "Report/sidecar correlation mismatch")
        require(sidecar["bundle"]["snapshot"] == manifest["snapshot"], "Report/sidecar snapshot mismatch")
        require(sidecar["bundle"]["catalog_sha256"] == manifest["catalog_sha256"], "Report/sidecar catalog mismatch")
        require(set(manifest["definition_keys"]) == {d["definition_key"] for d in sidecar["bundle"]["definitions"]},
                "Report/sidecar definition mismatch")
