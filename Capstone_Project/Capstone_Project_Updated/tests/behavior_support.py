"""Test fixture SQL, observation boundary and model double, not app implementation."""

from copy import deepcopy
from dataclasses import dataclass
import importlib
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

_FIXTURE_BYTES = None
_REGISTRY_TEMPLATE = None
_REGISTRY_DIRECTORY = None

from contract_support import ROOT, SchemaChecks, bundle_invariants, canonical_bytes
from reference_oracle import comparable, load


@dataclass(frozen=True)
class MissingBehavior:
    capability: str


def invoke(module, operation, **arguments):
    """Missing app capabilities become explicit assertion observations, not import errors.

    Real import/setup errors in an existing app module are deliberately not masked.
    No successful result, metric, SQL decision or report is stubbed here.
    """
    source = ROOT / "src" / "survey_agent" / (module + ".py")
    if not source.is_file():
        return MissingBehavior(f"survey_agent.{module}.{operation}")
    if str(ROOT / "src") not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))
    actual_module = importlib.import_module("survey_agent." + module)
    function = getattr(actual_module, operation, None)
    if not callable(function):
        return MissingBehavior(f"survey_agent.{module}.{operation}")
    return function(**arguments)


def observed(test, result):
    test.assertNotIsInstance(result, MissingBehavior,
                             f"Missing required behavior: {getattr(result, 'capability', '')}; no application implementation exists for this boundary")
    return result


class ScriptedModel:
    """Intent/proposal double only. Never supplies computed results or expected numbers."""

    def __init__(self, response):
        self.response = deepcopy(response)
        self.calls = []

    def propose(self, question, catalog):
        self.calls.append({"question": question, "catalog": deepcopy(catalog)})
        return deepcopy(self.response)


def proposal(case):
    return {"action": "propose_metric", "metric_id": case["metric_id"], "parameters": deepcopy(case["parameters"])}


def create_fixture_database(path):
    """Test-only hand-fixture loader; no seeded/baseline production generation."""
    global _FIXTURE_BYTES
    if _FIXTURE_BYTES is not None:
        # Each case gets its own file; immutable cached bytes only avoid repeating DDL.
        with Path(path).open("xb") as output:
            output.write(_FIXTURE_BYTES)
        return
    tables = load("synthetic_survey.json")["tables"]
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executescript("""
        CREATE TABLE participants(participant_id INTEGER PRIMARY KEY, synthetic_label TEXT NOT NULL UNIQUE);
        CREATE TABLE surveys(survey_id INTEGER PRIMARY KEY, synthetic_label TEXT NOT NULL UNIQUE);
        CREATE TABLE regions(region_code TEXT PRIMARY KEY);
        CREATE TABLE questions(question_id INTEGER PRIMARY KEY, survey_id INTEGER NOT NULL REFERENCES surveys,
            item_key TEXT NOT NULL CHECK(item_key IN ('satisfaction','clarity','recommendation')), UNIQUE(survey_id,item_key));
        CREATE TABLE invitations(invitation_id INTEGER PRIMARY KEY, participant_id INTEGER NOT NULL REFERENCES participants,
            survey_id INTEGER NOT NULL REFERENCES surveys, region_code TEXT NOT NULL REFERENCES regions,
            invited_at TEXT NOT NULL, eligible INTEGER NOT NULL CHECK(eligible IN(0,1)), UNIQUE(participant_id,survey_id));
        CREATE TABLE responses(response_id INTEGER PRIMARY KEY, invitation_id INTEGER NOT NULL UNIQUE REFERENCES invitations,
            status TEXT NOT NULL CHECK(status IN('partial','completed')), started_at TEXT NOT NULL, completed_at TEXT,
            CHECK((status='completed' AND completed_at IS NOT NULL) OR (status='partial' AND completed_at IS NULL)));
        CREATE TABLE answers(answer_id INTEGER PRIMARY KEY, response_id INTEGER NOT NULL REFERENCES responses,
            question_id INTEGER NOT NULL REFERENCES questions, score INTEGER CHECK(score BETWEEN 1 AND 5), UNIQUE(response_id,question_id));
        CREATE TABLE dataset_metadata(synthetic INTEGER NOT NULL CHECK(synthetic=1), schema_version INTEGER NOT NULL,
            generator_version INTEGER NOT NULL, seed INTEGER NOT NULL, reference_date TEXT NOT NULL,
            coverage_start TEXT NOT NULL, coverage_end TEXT NOT NULL, snapshot_as_of TEXT NOT NULL,
            logical_content_sha256 TEXT NOT NULL);
    """)
    for name in ("participants", "surveys", "regions", "questions", "invitations", "responses", "answers"):
        for row in tables[name]:
            columns = tuple(row)
            connection.execute(f'INSERT INTO {name} ({",".join(columns)}) VALUES ({",".join("?" for _ in columns)})', tuple(row.values()))
    metadata = load("synthetic_survey.json")["metadata"]
    connection.execute("INSERT INTO dataset_metadata VALUES(1,1,1,0,?,?,?,?,?)",
                       (metadata["reference_date"], metadata["coverage_start"], metadata["coverage_end"], metadata["snapshot_as_of"], ""))
    digest_tables = []
    for name in sorted((*tables, "dataset_metadata")):
        columns = [row[1] for row in connection.execute(f"PRAGMA table_info({name})") if row[1] != "logical_content_sha256"]
        rows = [list(row) for row in connection.execute(f'SELECT {",".join(columns)} FROM {name} ORDER BY 1')]
        digest_tables.append({"name": name, "columns": columns, "rows": rows})
    content_digest = hashlib.sha256(canonical_bytes({"tables": digest_tables})).hexdigest()
    connection.execute("UPDATE dataset_metadata SET logical_content_sha256=?", (content_digest,))
    connection.commit()
    assert not connection.execute("PRAGMA foreign_key_check").fetchall()
    connection.close()
    _FIXTURE_BYTES = Path(path).read_bytes()


def read_only(path):
    connection = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


SOURCE_SQL = (
    "SELECT COUNT(i.invitation_id) AS eligible_count, "
    "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end THEN 1 ELSE 0 END),0) AS completed_count, "
    "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN 1 ELSE 0 END),0) AS valid_score_count, "
    "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN a.score ELSE 0 END),0) AS score_sum "
    "FROM invitations i LEFT JOIN responses r ON r.invitation_id=i.invitation_id "
    "LEFT JOIN questions q ON q.survey_id=i.survey_id AND q.item_key='satisfaction' "
    "LEFT JOIN answers a ON a.response_id=r.response_id AND a.question_id=q.question_id "
    "WHERE i.eligible=1 AND i.invited_at >= :start AND i.invited_at < :end "
    "AND (:survey_id IS NULL OR i.survey_id=:survey_id) AND (:region IS NULL OR i.region_code=:region)"
)


def source_totals(connection, scope):
    parameters = {**scope["period"], "survey_id": None if scope["survey"] == "all" else scope["survey"], "region": scope.get("region")}
    return dict(connection.execute(SOURCE_SQL, parameters).fetchone())


def fixture_registry():
    """Real test-owner approval store in temporary storage, never a runtime bypass.

    Step 7 replaces the nominal Step 6 double with real digest-bound test approvals.
    Frozen reference values are unchanged. These do not approve the user's catalog.
    """
    global _REGISTRY_TEMPLATE, _REGISTRY_DIRECTORY
    if _REGISTRY_TEMPLATE is None:
        if str(ROOT / "src") not in sys.path:
            sys.path.insert(0, str(ROOT / "src"))
        from survey_agent.knowledge import build, default_definitions, approve
        _REGISTRY_DIRECTORY = tempfile.TemporaryDirectory()
        catalog = build(default_definitions(), Path(_REGISTRY_DIRECTORY.name))
        for definition in list(catalog["definitions"]):
            catalog = approve(catalog, definition["metric_id"], definition["version"],
                              "capstone-data-owner", definition["definition_sha256"], confirmed=True)
        catalog["audit_dir"] = str(Path(_REGISTRY_DIRECTORY.name) / "logs")
        _REGISTRY_TEMPLATE = catalog
    return deepcopy(_REGISTRY_TEMPLATE)


def check_bundle(test, bundle, expected, connection):
    SchemaChecks().named(bundle, "ResultBundle")
    bundle_invariants(bundle)
    test.assertEqual(comparable(bundle["figures"]), comparable(expected))
    query_by_id = {q["query_id"]: q for q in bundle["queries"]}
    for query in bundle["queries"]:
        actual_rows = [dict(row) for row in connection.execute(query["sql"], query["bound_values"]).fetchall()]
        test.assertEqual(len(actual_rows), len(query["operand_rows"]))
        for actual, declared in zip(actual_rows, query["operand_rows"]):
            for key, raw in declared["operands"].items():
                test.assertEqual(actual[key], raw, "Returned operand must match the actual source SQL")
            for key, selected in declared["dimensions"].items():
                test.assertEqual(actual[key], selected)
    for figure in bundle["figures"]:
        if figure["derivation"] != "none":
            continue
        query = query_by_id[figure["source_query_ids"][0]]
        rows = [row for row in query["operand_rows"] if row["dimensions"] == figure["dimensions"]]
        test.assertEqual(len(rows), 1)
        effective_scope = deepcopy(figure["scope"])
        for dimension, selected in figure["dimensions"].items():
            effective_scope["survey" if dimension == "survey_id" else "region"] = selected
        independently_queried = source_totals(connection, effective_scope)
        for key, raw in rows[0]["operands"].items():
            test.assertEqual(raw, independently_queried[key])


def frozen(case_id):
    return load("expected_answers.json")["answers"][case_id]
