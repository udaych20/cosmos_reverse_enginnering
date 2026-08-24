"""Heuristically identify common fields across containers."""

from __future__ import annotations

from collections import defaultdict


class RelationshipDetector:
    def detect(self, schemas: dict[str, dict[str, list[str]]]) -> list[dict[str, object]]:
        usage: dict[str, list[str]] = defaultdict(list)
        for container, schema in schemas.items():
            for field in schema:
                if "." not in field and "[]" not in field and not field.startswith("_"):
                    usage[field].append(container)
        relationships = [
            {"field": field, "containers": sorted(set(containers))}
            for field, containers in usage.items()
            if len(set(containers)) > 1
        ]
        return sorted(relationships, key=lambda item: str(item["field"]))

