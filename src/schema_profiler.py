"""Infer field paths and observed JSON types from documents."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable


class SchemaProfiler:
    def infer(self, documents: Iterable[dict[str, Any]]) -> dict[str, list[str]]:
        schema: dict[str, set[str]] = defaultdict(set)
        for document in documents:
            self._walk(document, "", schema)
        return {path: sorted(types) for path, types in sorted(schema.items())}

    def _walk(self, value: Any, path: str, schema: dict[str, set[str]]) -> None:
        if isinstance(value, dict):
            if path:
                schema[path].add("object")
            for key, child in value.items():
                child_path = f"{path}.{key}" if path else key
                self._walk(child, child_path, schema)
        elif isinstance(value, list):
            schema[path].add("array")
            for child in value:
                self._walk(child, f"{path}[]", schema)
        else:
            schema[path].add(self._type_name(value))

    @staticmethod
    def _type_name(value: Any) -> str:
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, int):
            return "integer"
        if isinstance(value, float):
            return "number"
        if isinstance(value, str):
            return "string"
        return type(value).__name__

