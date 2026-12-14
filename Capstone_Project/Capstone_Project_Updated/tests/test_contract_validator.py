"""Verify the bounded test checker itself; no provider/app code is imported."""

import unittest

from contract_support import ContractError, SchemaChecks, equal, strict_json


class ContractCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks = SchemaChecks()

    def test_integer_rejects_boolean_and_fraction(self):
        for value in (True, False, 1.5, "1", None):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.validate(value, {"type": "integer"})
        for value in (0, 1, -1, 1.0):
            self.checks.validate(value, {"type": "integer"})

    def test_json_equality_distinguishes_boolean_from_integer(self):
        self.assertFalse(equal(True, 1))
        self.assertFalse(equal({"x": False}, {"x": 0}))
        self.assertTrue(equal(1, 1.0))
        with self.assertRaises(ContractError):
            self.checks.validate(True, {"const": 1})

    def test_oneof_requires_exactly_one_branch(self):
        with self.assertRaises(ContractError):
            self.checks.validate(1, {"oneOf": [{"type": "integer"}, {"type": "number"}]})
        with self.assertRaises(ContractError):
            self.checks.validate("x", {"oneOf": [{"type": "integer"}, {"type": "boolean"}]})
        self.checks.validate(True, {"oneOf": [{"type": "integer"}, {"type": "boolean"}]})

    def test_ref_sibling_assertions_are_applied(self):
        with self.assertRaises(ContractError):
            self.checks.validate("north", {"$ref": "#/$defs/Region", "const": "south"})

    def test_remote_traversing_and_missing_refs_fail(self):
        for reference in ("https://example.invalid/schema", "../schema.json#/$defs/Region", "#/$defs/Absent"):
            with self.subTest(reference=reference), self.assertRaises(ContractError):
                self.checks.resolve(reference)

    def test_unknown_keywords_and_formats_fail_loudly(self):
        for schema in ({"unevaluatedProperties": False}, {"format": "email"}):
            with self.subTest(schema=schema), self.assertRaises(ContractError):
                self.checks.validate("x", schema)

    def test_closed_objects_and_required_fields(self):
        schema = {"type": "object", "properties": {"x": {"type": "string"}},
                  "required": ["x"], "additionalProperties": False}
        self.checks.validate({"x": "yes"}, schema)
        for value in ({}, {"x": "yes", "y": 1}, {"x": 2}):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.validate(value, schema)

    def test_array_bounds_and_structural_uniqueness(self):
        schema = {"type": "array", "items": {"type": "integer"},
                  "minItems": 1, "maxItems": 2, "uniqueItems": True}
        self.checks.validate([1, 2], schema)
        for value in ([], [1, 2, 3], [1, 1.0], [True]):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.validate(value, schema)

    def test_number_and_string_bounds(self):
        for value in (-1, 3, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.validate(value, {"type": "number", "minimum": 0, "maximum": 2})
        for value in ("", "long", "BB"):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.validate(value, {"type": "string", "minLength": 1, "maxLength": 2, "pattern": "^[a-z]+$"})

    def test_impossible_calendar_dates_fail(self):
        self.checks.named("2026-02-28T00:00:00Z", "UtcTimestamp")
        for value in ("2026-02-30T00:00:00Z", "2026-09-01", "2026-09-01T00:00:00+00:00"):
            with self.subTest(value=value), self.assertRaises(ContractError):
                self.checks.named(value, "UtcTimestamp")

    def test_strict_json_rejects_duplicates_nonfinite_and_malformed(self):
        for raw in ('{"x":1,"x":2}', '{"x": NaN}', '{"x": Infinity}', '{bad}'):
            with self.subTest(raw=raw), self.assertRaises(ContractError):
                strict_json(raw)
        self.assertEqual(strict_json('{"synthetic":true}'), {"synthetic": True})

    def test_boolean_schema_behavior(self):
        self.checks.validate({"any": "thing"}, True)
        with self.assertRaises(ContractError):
            self.checks.validate("anything", False)
