"""The built-in schema checker must agree with the reference implementation.

The Skill runs on whatever Python the user already has, so output validation
cannot depend on an installed package. `jsonschema` stays a development
dependency, and these tests hold the built-in checker to its verdicts.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "skill" / "p2j" / "scripts"))

from src.career_desk.jd_intake import run_intake  # noqa: E402
from schema_check import SchemaSet, UnsupportedSchema  # noqa: E402

try:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    HAVE_VALIDATOR = True
except ImportError:
    HAVE_VALIDATOR = False

SCHEMAS = ROOT / "schemas"
PASTED_JD = """Company: Northwind Systems
Role: AI Product Manager

Requirements:
- Experience shipping one AI feature end to end
"""


def check(schema: dict, value: object) -> list[str]:
    return SchemaSet({"case": {"$id": "https://example.test/case", **schema}}).errors(
        "case", value
    )


class KeywordTests(unittest.TestCase):
    def test_each_keyword_accepts_and_rejects(self) -> None:
        for schema, good, bad in (
            ({"type": "integer"}, 3, True),
            ({"type": "integer"}, 3.0, 3.5),
            ({"type": "number"}, 1.5, "1.5"),
            ({"type": ["string", "null"]}, None, 0),
            ({"const": 1}, 1, True),
            ({"enum": ["a", "b"]}, "a", "c"),
            ({"minLength": 1}, "x", ""),
            ({"maxLength": 2}, "xy", "xyz"),
            ({"pattern": "^D[0-9]$"}, "D1", "E1"),
            ({"minimum": 0, "maximum": 5}, 5, 6),
            ({"minItems": 1}, [1], []),
            ({"maxItems": 1}, [1], [1, 2]),
            ({"uniqueItems": True}, [1, True], [{"a": 1}, {"a": 1}]),
            ({"items": {"type": "string"}}, ["a"], ["a", 1]),
            ({"contains": {"const": 1}}, [0, 1], [0]),
            ({"required": ["a"]}, {"a": 1}, {}),
            ({"properties": {"a": {"type": "string"}}}, {"a": "x"}, {"a": 1}),
            (
                {"properties": {"a": {}}, "additionalProperties": False},
                {"a": 1},
                {"b": 1},
            ),
            ({"additionalProperties": {"type": "string"}}, {"b": "x"}, {"b": 1}),
            ({"not": {"const": 1}}, 2, 1),
            ({"allOf": [{"minimum": 1}, {"maximum": 2}]}, 2, 3),
            ({"anyOf": [{"const": 1}, {"const": 2}]}, 2, 3),
            ({"oneOf": [{"minimum": 1}, {"minimum": 5}]}, 2, 6),
            (
                {"if": {"required": ["a"]}, "then": {"required": ["b"]}},
                {"c": 1},
                {"a": 1},
            ),
            (
                {"$ref": "#/$defs/n", "$defs": {"n": {"type": "string"}}},
                "x",
                1,
            ),
        ):
            with self.subTest(schema=schema):
                self.assertEqual(check(schema, good), [])
                self.assertTrue(check(schema, bad))

    def test_an_error_names_the_field(self) -> None:
        schema = {"properties": {"a": {"items": {"type": "string"}}}}
        self.assertTrue(check(schema, {"a": ["x", 1]})[0].startswith("a/1: "))
        self.assertTrue(check({"type": "object"}, [])[0].startswith("<root>: "))

    def test_an_unknown_keyword_is_refused_instead_of_ignored(self) -> None:
        with self.assertRaises(UnsupportedSchema):
            check({"dependentRequired": {"a": ["b"]}}, {})

    def test_every_repository_schema_uses_only_supported_keywords(self) -> None:
        SchemaSet.from_directory(SCHEMAS).assert_supported()


def mutations(value: object):
    """Every single-step corruption of a real output."""
    paths: list[tuple] = []

    def walk(node: object, path: tuple) -> None:
        paths.append(path)
        if isinstance(node, dict):
            for key in node:
                walk(node[key], (*path, key))
        elif isinstance(node, list) and node:
            walk(node[0], (*path, 0))

    walk(value, ())
    for path in paths[1:]:
        for replacement in ("delete", "", 7, None, [], {"unexpected": True}):
            changed = copy.deepcopy(value)
            parent = changed
            for key in path[:-1]:
                parent = parent[key]
            if replacement == "delete":
                del parent[path[-1]]
            else:
                parent[path[-1]] = replacement
            yield path, replacement, changed


@unittest.skipUnless(HAVE_VALIDATOR, "jsonschema is a development dependency")
class ParityTests(unittest.TestCase):
    def reference(self, name: str) -> Draft202012Validator:
        contents = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in SCHEMAS.glob("*.schema.json")
        ]
        registry = Registry().with_resources(
            [(item["$id"], Resource.from_contents(item)) for item in contents if "$id" in item]
        )
        schema = json.loads(
            (SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8")
        )
        return Draft202012Validator(schema, registry=registry)

    def samples(self):
        packs = sorted((ROOT / "lab/day5/outputs").rglob("*.json"))
        yield "application_pack", json.loads(packs[-1].read_text(encoding="utf-8"))
        fixture = json.loads(
            (ROOT / "apps/web/fixtures/project_updated.json").read_text(encoding="utf-8")
        )
        yield "agent_trace", fixture["trace"]
        yield "agent_state", fixture["state"]
        yield "intake_result", run_intake(PASTED_JD, today=date(2026, 7, 28))

    def test_recorded_outputs_are_accepted(self) -> None:
        schemas = SchemaSet.from_directory(SCHEMAS)
        for name, sample in self.samples():
            with self.subTest(schema=name):
                self.assertEqual(schemas.errors(name, sample), [])

    def test_verdicts_match_on_every_single_step_corruption(self) -> None:
        schemas = SchemaSet.from_directory(SCHEMAS)
        for name, sample in self.samples():
            reference = self.reference(name)
            rejected = 0
            for path, replacement, changed in mutations(sample):
                expected = reference.is_valid(changed)
                rejected += not expected
                if bool(schemas.errors(name, changed)) == expected:
                    self.fail(f"{name} {path} -> {replacement!r}: expected {expected}")
            self.assertGreater(rejected, 20, name)


if __name__ == "__main__":
    unittest.main()
