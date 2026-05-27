"""Tests for schema types."""

import pytest
from dataweave.schema.types import SchemaDefinition, ColumnSchema
from dataweave.core.types import DataType


class TestColumnSchema:

    def test_creation(self):
        col = ColumnSchema("name", DataType.STRING)
        assert col.name == "name"
        assert col.data_type == DataType.STRING

    def test_to_dict(self):
        col = ColumnSchema("age", DataType.INTEGER, nullable=False)
        d = col.to_dict()
        assert d["name"] == "age"
        assert d["type"] == "integer"
        assert d["nullable"] is False


class TestSchemaDefinition:

    def test_add_column(self):
        schema = SchemaDefinition("test")
        schema.add("name", DataType.STRING)
        assert "name" in schema.get_column_names()

    def test_get_column(self):
        schema = SchemaDefinition("test")
        schema.add("age", DataType.INTEGER)
        col = schema.get_column("age")
        assert col.data_type == DataType.INTEGER

    def test_primary_key(self):
        schema = SchemaDefinition("test")
        schema.set_primary_key("id")
        assert schema.primary_key == ["id"]

    def test_to_dict(self):
        schema = SchemaDefinition("test", version="2.0")
        schema.add("name", DataType.STRING)
        d = schema.to_dict()
        assert d["name"] == "test"
        assert d["version"] == "2.0"

    def test_from_dict(self):
        data = {
            "name": "test",
            "columns": {
                "id": {"type": "integer", "nullable": False},
                "name": {"type": "string"},
            }
        }
        schema = SchemaDefinition.from_dict(data)
        assert len(schema.columns) == 2
        assert schema.columns["id"].nullable is False
