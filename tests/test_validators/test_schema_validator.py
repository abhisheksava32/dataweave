"""Tests for schema validator."""

import pytest
import pandas as pd

from dataweave.validators.schema_validator import SchemaValidator


class TestSchemaValidator:

    def test_valid_schema(self):
        schema = {
            "columns": {
                "name": {"type": "string", "required": True},
                "age": {"type": "integer", "required": True},
            }
        }
        df = pd.DataFrame({"name": ["Alice"], "age": [25]})
        v = SchemaValidator(schema)
        assert v.is_valid(df)

    def test_missing_required_column(self):
        schema = {
            "columns": {
                "name": {"required": True},
                "email": {"required": True},
            }
        }
        df = pd.DataFrame({"name": ["Alice"]})
        v = SchemaValidator(schema)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_optional_column(self):
        schema = {
            "columns": {
                "name": {"required": True},
                "phone": {"required": False},
            }
        }
        df = pd.DataFrame({"name": ["Alice"]})
        v = SchemaValidator(schema)
        assert v.is_valid(df)

    def test_allowed_values(self):
        schema = {
            "columns": {
                "status": {"allowed_values": ["active", "inactive"]},
            }
        }
        df = pd.DataFrame({"status": ["active", "unknown"]})
        v = SchemaValidator(schema)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_nullable_false(self):
        schema = {
            "columns": {
                "name": {"nullable": False},
            }
        }
        df = pd.DataFrame({"name": ["Alice", None]})
        v = SchemaValidator(schema)
        violations = v.get_violations(df)
        assert len(violations) >= 1

    def test_deny_extra_columns(self):
        schema = {
            "columns": {"name": {}},
            "extra_columns": "deny",
        }
        df = pd.DataFrame({"name": ["Alice"], "extra": [1]})
        v = SchemaValidator(schema)
        violations = v.get_violations(df)
        assert len(violations) == 1
