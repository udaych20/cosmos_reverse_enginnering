"""CLI entry point for Cosmos DB reverse engineering."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

import yaml

from src.data_dictionary import DataDictionary
from src.discovery import CosmosDiscovery
from src.erd_generator import MermaidGenerator
from src.relationship_detector import RelationshipDetector
from src.schema_profiler import SchemaProfiler


def load_config(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\$\{([A-Z_][A-Z0-9_]*)\}", lambda m: os.getenv(m.group(1), ""), text)
    return yaml.safe_load(text) or {}


def load_sample(path: Path) -> dict[str, list[dict[str, Any]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Sample input must be an object keyed by database name")
    return data


def analyse(discovery: dict[str, list[dict[str, Any]]], output_dir: Path) -> dict[str, int]:
    profiler = SchemaProfiler()
    detector = RelationshipDetector()
    dictionary = DataDictionary()
    generator = MermaidGenerator()
    schemas: dict[str, dict[str, list[str]]] = {}
    samples = 0

    for database, containers in discovery.items():
        for item in containers:
            name = f"{database}.{item['container']}"
            documents = item.get("documents", [])
            samples += len(documents)
            schemas[name] = profiler.infer(documents)

    relationships = detector.detect(schemas)
    for folder in ("schema", "relationships", "erd", "reports", "samples", "neo4j"):
        (output_dir / folder).mkdir(parents=True, exist_ok=True)
    (output_dir / "schema" / "schemas.json").write_text(json.dumps(schemas, indent=2), encoding="utf-8")
    (output_dir / "relationships" / "relationships.json").write_text(
        json.dumps(relationships, indent=2), encoding="utf-8"
    )
    (output_dir / "erd" / "diagram.mmd").write_text(generator.generate(relationships), encoding="utf-8")
    frames = [dictionary.build(schema, container) for container, schema in schemas.items()]
    import pandas as pd
    report = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["Container", "Field", "Types"])
    report.to_csv(output_dir / "reports" / "data_dictionary.csv", index=False)
    return {"containers": len(schemas), "documents_sampled": samples, "relationships": len(relationships)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Reverse engineer an Azure Cosmos DB account")
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    parser.add_argument("--sample", type=Path, help="Use local JSON instead of connecting to Azure")
    args = parser.parse_args()
    config = load_config(args.config)
    output_dir = Path(config.get("output", {}).get("dir", "output"))
    if args.sample:
        discovery = load_sample(args.sample)
    else:
        cosmos = config.get("cosmos", {})
        discovery = CosmosDiscovery(cosmos.get("endpoint", "")).discover(
            int(config.get("sampling", {}).get("per_container", 500))
        )
    summary = analyse(discovery, output_dir)
    print("Cosmos Reverse Engineering Framework Ready")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
