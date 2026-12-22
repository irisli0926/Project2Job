"""Validate Project2Job outputs against their JSON Schemas, standard library only.

This covers the JSON Schema 2020-12 keywords the repository's schemas use and
refuses any other keyword, because a silently ignored rule would report an
unchecked output as valid. `format` is an annotation here, which is also the
reference implementation's default. `tests/test_schema_check.py` compares every
verdict with `jsonschema`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterator

ANNOTATIONS = {"$defs", "$id", "$schema", "description", "format", "title"}
RULES = {
    "$ref",
    "additionalProperties",
    "allOf",
    "anyOf",
    "const",
    "contains",
    "enum",
    "if",
    "items",
    "maxItems",
    "maxLength",
    "maximum",
    "minItems",
    "minLength",
    "minimum",
    "not",
    "oneOf",
    "pattern",
    "properties",
    "required",
    "then",
    "type",
    "uniqueItems",
}


class UnsupportedSchema(ValueError):
    pass


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


_TYPES = {
    "array": lambda value: isinstance(value, list),
    "boolean": lambda value: isinstance(value, bool),
    "integer": lambda value: _is_number(value) and float(value).is_integer(),
    "null": lambda value: value is None,
    "number": _is_number,
    "object": lambda value: isinstance(value, dict),
    "string": lambda value: isinstance(value, str),
}


def _equal(left: Any, right: Any) -> bool:
    """JSON equality: `true` is not 1, and 1.0 is 1."""
    if isinstance(left, bool) or isinstance(right, bool):
        return left is right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            _equal(left[key], right[key]) for key in left
        )
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(map(_equal, left, right))
    return left == right


class SchemaSet:
    """Schemas that may refer to each other by `$id`."""

    def __init__(self, schemas: dict[str, dict]) -> None:
        self.schemas = schemas
        self.by_id = {
            schema["$id"]: schema for schema in schemas.values() if "$id" in schema
        }

    @classmethod
    def from_directory(cls, root: Path) -> SchemaSet:
        return cls(
            {
                path.name[: -len(".schema.json")]: json.loads(
                    path.read_text(encoding="utf-8")
                )
                for path in sorted(root.glob("*.schema.json"))
            }
        )

    def errors(self, name: str, value: Any) -> list[str]:
        """One `path: message` line per violation; an empty list means valid."""
        root = self.schemas[name]
        return [
            f"{'/'.join(map(str, path)) or '<root>'}: {message}"
            for path, message in self._check(root, value, root, ())
        ]

    def assert_supported(self) -> None:
        """Raise when any schema uses a keyword this checker does not enforce."""
        for schema in self.schemas.values():
            self._assert_supported(schema)

    def _assert_supported(self, schema: Any) -> None:
        if isinstance(schema, bool):
            return
        unknown = set(schema) - ANNOTATIONS - RULES
        if unknown:
            raise UnsupportedSchema(f"unsupported keywords: {sorted(unknown)}")
        for key in ("$defs", "properties"):
            for child in schema.get(key, {}).values():
                self._assert_supported(child)
        for key in ("allOf", "anyOf", "oneOf"):
            for child in schema.get(key, []):
                self._assert_supported(child)
        for key in ("additionalProperties", "contains", "if", "items", "not", "then"):
            if key in schema:
                self._assert_supported(schema[key])

    def _resolve(self, ref: str, root: dict) -> tuple[dict, dict]:
        base, _, pointer = ref.partition("#")
        if base:
            if base not in self.by_id:
                raise UnsupportedSchema(f"unresolved reference: {ref}")
            root = self.by_id[base]
        target: Any = root
        for part in filter(None, pointer.split("/")):
            target = target[part.replace("~1", "/").replace("~0", "~")]
        return target, root

    def _valid(self, schema: Any, value: Any, root: dict) -> bool:
        return next(self._check(schema, value, root, ()), None) is None

    def _check(
        self, schema: Any, value: Any, root: dict, path: tuple
    ) -> Iterator[tuple[tuple, str]]:
        if isinstance(schema, bool):
            if not schema:
                yield path, "is not allowed"
            return
        unknown = set(schema) - ANNOTATIONS - RULES
        if unknown:
            raise UnsupportedSchema(f"unsupported keywords: {sorted(unknown)}")

        if "$ref" in schema:
            target, target_root = self._resolve(schema["$ref"], root)
            yield from self._check(target, value, target_root, path)
        if "type" in schema:
            names = schema["type"]
            names = [names] if isinstance(names, str) else names
            if not any(_TYPES[name](value) for name in names):
                yield path, f"{value!r} is not of type {', '.join(names)}"
        if "const" in schema and not _equal(value, schema["const"]):
            yield path, f"{schema['const']!r} was expected"
        if "enum" in schema and not any(_equal(value, x) for x in schema["enum"]):
            yield path, f"{value!r} is not one of {schema['enum']!r}"

        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                yield path, "is too short"
            if len(value) > schema.get("maxLength", len(value)):
                yield path, "is too long"
            if "pattern" in schema and not re.search(schema["pattern"], value):
                yield path, f"{value!r} does not match {schema['pattern']!r}"
        elif _is_number(value):
            if value < schema.get("minimum", value):
                yield path, f"{value} is less than {schema['minimum']}"
            if value > schema.get("maximum", value):
                yield path, f"{value} is greater than {schema['maximum']}"
        elif isinstance(value, list):
            yield from self._check_array(schema, value, root, path)
        elif isinstance(value, dict):
            yield from self._check_object(schema, value, root, path)

        for child in schema.get("allOf", []):
            yield from self._check(child, value, root, path)
        if "anyOf" in schema and not any(
            self._valid(child, value, root) for child in schema["anyOf"]
        ):
            yield path, "matches none of the allowed alternatives"
        if "oneOf" in schema:
            matches = sum(self._valid(x, value, root) for x in schema["oneOf"])
            if matches != 1:
                yield path, f"must match exactly one alternative, matched {matches}"
        if "not" in schema and self._valid(schema["not"], value, root):
            yield path, f"{value!r} is not allowed here"
        if "if" in schema and self._valid(schema["if"], value, root):
            yield from self._check(schema.get("then", True), value, root, path)

    def _check_array(
        self, schema: dict, value: list, root: dict, path: tuple
    ) -> Iterator[tuple[tuple, str]]:
        if len(value) < schema.get("minItems", 0):
            yield path, f"needs at least {schema['minItems']} items"
        if len(value) > schema.get("maxItems", len(value)):
            yield path, f"allows at most {schema['maxItems']} items"
        if schema.get("uniqueItems") and any(
            _equal(value[i], value[j]) for i in range(len(value)) for j in range(i)
        ):
            yield path, "has duplicate items"
        if "items" in schema:
            for index, item in enumerate(value):
                yield from self._check(schema["items"], item, root, (*path, index))
        if "contains" in schema and not any(
            self._valid(schema["contains"], item, root) for item in value
        ):
            yield path, "has no item that meets the required condition"

    def _check_object(
        self, schema: dict, value: dict, root: dict, path: tuple
    ) -> Iterator[tuple[tuple, str]]:
        for key in schema.get("required", []):
            if key not in value:
                yield path, f"{key!r} is a required property"
        properties = schema.get("properties", {})
        for key, item in value.items():
            if key in properties:
                yield from self._check(properties[key], item, root, (*path, key))
            elif "additionalProperties" in schema:
                extra = schema["additionalProperties"]
                if extra is False:
                    yield path, f"{key!r} is not an allowed property"
                else:
                    yield from self._check(extra, item, root, (*path, key))
