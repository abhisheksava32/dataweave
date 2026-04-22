"""Tests for type validator."""

import pytest
import pandas as pd

from dataweave.validators.type_validator import TypeValidator
from dataweave.core.types import DataType


class TestTypeValidator:

    def test_string_type_valid(self):
        df = pd.DataFrame({"name": ["Alice", "Bob", "Charlie"]})
        v = TypeValidator("name", DataType.STRING)
        results = v.validate(df)
        violations = [r for r in results if not r.is_valid]
        assert len(violations) == 0

    def test_integer_type_valid(self):
        df = pd.DataFrame({"age": [25, 30, 35]})
        v = TypeValidator("age", DataType.INTEGER)
        results = v.validate(df)
        violations = [r for r in results if not r.is_valid]
        assert len(violations) == 0

    def test_missing_column(self):
        df = pd.DataFrame({"name": ["Alice"]})
        v = TypeValidator("missing_col", DataType.STRING)
        results = v.validate(df)
        assert len(results) == 1
        assert not results[0].is_valid

    def test_nullable_allowed(self):
        df = pd.DataFrame({"name": ["Alice", None, "Bob"]})
        v = TypeValidator("name", DataType.STRING, allow_null=True)
        violations = v.get_violations(df)
        assert len(violations) == 0

    def test_nullable_not_allowed(self):
        df = pd.DataFrame({"name": ["Alice", None, "Bob"]})
        v = TypeValidator("name", DataType.STRING, allow_null=False)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_is_valid_helper(self):
        df = pd.DataFrame({"val": [1, 2, 3]})
        v = TypeValidator("val", DataType.INTEGER)
        assert v.is_valid(df) is True
