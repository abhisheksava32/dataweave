"""Tests for schema enforcement."""

import pytest
import pandas as pd

from dataweave.schema.enforcement import SchemaEnforcer
from dataweave.schema.types import SchemaDefinition
from dataweave.core.types import DataType
from dataweave.core.exceptions import SchemaError


class TestSchemaEnforcer:

    def test_enforce_valid(self):
        schema = SchemaDefinition("test")
        schema.add("name", DataType.STRING)
        schema.add("age", DataType.INTEGER)

        df = pd.DataFrame({"name": ["Alice"], "age": [25]})
        enforcer = SchemaEnforcer(schema)
        result = enforcer.enforce(df)
        assert len(result) == 1

    def test_enforce_missing_required(self):
        schema = SchemaDefinition("test")
        schema.add("name", DataType.STRING, nullable=False)
        schema.add("email", DataType.STRING, nullable=False)

        df = pd.DataFrame({"name": ["Alice"]})
        enforcer = SchemaEnforcer(schema)
        with pytest.raises(SchemaError):
            enforcer.enforce(df)

    def test_enforce_coerce_types(self):
        schema = SchemaDefinition("test")
        schema.add("age", DataType.INTEGER)

        df = pd.DataFrame({"age": ["25", "30"]})
        enforcer = SchemaEnforcer(schema, coerce=True)
        result = enforcer.enforce(df)
        assert result["age"].iloc[0] == 25

    def test_validate_null_violations(self):
        schema = SchemaDefinition("test")
        schema.add("name", DataType.STRING, nullable=False)

        df = pd.DataFrame({"name": ["Alice", None]})
        enforcer = SchemaEnforcer(schema)
        violations = enforcer.validate(df)
        assert len(violations) >= 1

    def test_validate_unique_violations(self):
        schema = SchemaDefinition("test")
        schema.add("id", DataType.INTEGER, unique=True)

        df = pd.DataFrame({"id": [1, 1, 2]})
        enforcer = SchemaEnforcer(schema)
        violations = enforcer.validate(df)
        assert any(v["issue"] == "duplicate_values" for v in violations)
