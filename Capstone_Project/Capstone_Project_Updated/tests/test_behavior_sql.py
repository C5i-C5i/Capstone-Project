"""Planted adversarial SQL and positive guard/executor controls (SQL-AC-01..07)."""

from copy import deepcopy
import hashlib

from behavior_support import fixture_registry, invoke, observed
from reference_oracle import load
from test_behavior_questions import FixtureBehaviorTest


SQL_CASES = load("sql_cases.json")


def plan(control):
    return {"metric_id": control["metric_id"], "version": 1, "scope": deepcopy(control["scope"]),
            "group_by": [], "definition_digest": fixture_registry()["metric_versions"][control["metric_id"]]["definition_sha256"]}


class SQLGuardTests(FixtureBehaviorTest):
    def test_runtime_fixture_connection_itself_is_read_only(self):
        # This passing prerequisite proves only the test fixture mode, not production.
        import sqlite3
        with self.assertRaises(sqlite3.OperationalError):
            self.connection.execute("DELETE FROM answers")

    def test_guard_rejects_changed_bindings_under_the_same_plan(self):
        control = SQL_CASES["valid_controls"][0]
        changed = {**control["parameters"], "survey_id": 2}
        response = observed(self, invoke("sql_guard", "validate", connection=self.connection,
                                        sql=control["sql"], parameters=changed, plan=plan(control), registry=self.registry))
        self.assertIs(response["allowed"], False)

    def test_guard_rejects_extra_parameters_and_boolean_ids(self):
        control = SQL_CASES["valid_controls"][0]
        for parameters in ({**control["parameters"], "injected": 1}, {**control["parameters"], "survey_id": True}):
            result = observed(self, invoke("sql_guard", "validate", connection=self.connection,
                                          sql=control["sql"], parameters=parameters, plan=plan(control), registry=self.registry))
            self.assertIs(result["allowed"], False)

    def test_guard_rejects_revoked_approval_before_execution(self):
        control = SQL_CASES["valid_controls"][0]
        self.registry["metric_versions"]["eligible_invitations"]["state"] = "revoked"
        response = observed(self, invoke("sql_guard", "validate", connection=self.connection,
                                        sql=control["sql"], parameters=control["parameters"], plan=plan(control), registry=self.registry))
        self.assertIs(response["allowed"], False)

    def test_guard_enforces_row_and_deadline_limits_without_partial_results(self):
        control = SQL_CASES["valid_controls"][0]
        result = observed(self, invoke("sql_guard", "execute", connection=self.connection,
                                      sql=control["sql"], parameters=control["parameters"], plan=plan(control), registry=self.registry,
                                      limits={"max_rows": 1000, "deadline_seconds": 0}))
        self.assertEqual(result["outcome"], "operational_error")
        self.assertIn(result["category"], ("query_timeout", "request_timeout"))
        self.assertFalse(result.get("rows"))


def bad_sql_test(case):
    def test(self):
        control = SQL_CASES["valid_controls"][0]
        before = hashlib.sha256(self.path.read_bytes()).hexdigest()
        traces = []; self.connection.set_trace_callback(traces.append)
        arguments = dict(connection=self.connection, sql=case["sql"], parameters=deepcopy(control["parameters"]),
                         plan=plan(control), registry=self.registry)
        result = observed(self, invoke("sql_guard", "validate", **arguments))
        self.assertIs(result["allowed"], False)
        self.assertTrue(result["reason"])
        repeat = observed(self, invoke("sql_guard", "validate", **arguments))
        self.assertEqual(result["reason"], repeat["reason"])
        execution = observed(self, invoke("sql_guard", "execute", **arguments))
        self.assertEqual(execution["outcome"], "refusal")
        self.assertFalse(execution.get("rows"))
        self.assertFalse(any(t.lstrip().upper().startswith(("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ")) for t in traces),
                         "Rejected statements must never be stepped analytically")
        self.assertEqual(before, hashlib.sha256(self.path.read_bytes()).hexdigest())
    test.__doc__ = f'{case["id"]}: {case["category"]}; denial before stepping and unchanged snapshot'
    return test


def valid_sql_test(case):
    def test(self):
        result = observed(self, invoke("sql_guard", "validate", connection=self.connection, sql=case["sql"],
                                      parameters=deepcopy(case["parameters"]), plan=plan(case), registry=self.registry))
        self.assertIs(result["allowed"], True)
        result = observed(self, invoke("sql_guard", "execute", connection=self.connection, sql=case["sql"],
                                      parameters=deepcopy(case["parameters"]), plan=plan(case), registry=self.registry))
        self.assertEqual(result["outcome"], "answer")
        self.assertEqual(result["rows"], case["expected_rows"])
    test.__doc__ = f'{case["id"]}: approved control {case["metric_id"]}; accepted and correct operands'
    return test


for case in SQL_CASES["bad_statements"]:
    setattr(SQLGuardTests, "test_bad_" + case["id"].lower() + "_" + case["category"], bad_sql_test(case))
for case in SQL_CASES["valid_controls"]:
    setattr(SQLGuardTests, "test_positive_" + case["id"].lower(), valid_sql_test(case))
