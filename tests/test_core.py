from src.erd_generator import MermaidGenerator
from src.relationship_detector import RelationshipDetector
from src.schema_profiler import SchemaProfiler


def test_schema_profiler_handles_nested_values():
    schema = SchemaProfiler().infer([{"id": "1", "active": True, "items": [{"qty": 2}]}])
    assert schema["id"] == ["string"]
    assert schema["active"] == ["boolean"]
    assert schema["items"] == ["array"]
    assert schema["items[].qty"] == ["integer"]


def test_relationships_and_mermaid():
    schemas = {"db.a": {"customerId": ["string"]}, "db.b": {"customerId": ["string"]}}
    relationships = RelationshipDetector().detect(schemas)
    assert relationships == [{"field": "customerId", "containers": ["db.a", "db.b"]}]
    assert "db_a ||--o{ db_b" in MermaidGenerator().generate(relationships)

