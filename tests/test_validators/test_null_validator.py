"""Tests for null validator."""

import pytest
import pandas as pd

from dataweave.validators.null_validator import NullValidator


class TestNullValidator:

    def test_no_nulls(self):
        df = pd.DataFrame({"name": ["Alice", "Bob"]})
        v = NullValidator("name")
        assert v.is_valid(df)

    def test_has_nulls(self):
        df = pd.DataFrame({"name": ["Alice", None, "Bob"]})
        v = NullValidator("name")
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_multiple_columns(self):
        df = pd.DataFrame({
            "name": ["Alice", None],
            "age": [25, 30],
        })
        v = NullValidator(["name", "age"])
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_null_fraction_threshold(self):
        df = pd.DataFrame({"val": [1, None, 3, None, 5]})
        v = NullValidator("val", max_null_fraction=0.5)
        violations = v.get_violations(df)
        assert len(violations) == 0

    def test_null_fraction_exceeded(self):
        df = pd.DataFrame({"val": [None, None, None, 4, 5]})
        v = NullValidator("val", max_null_fraction=0.5)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_get_null_counts(self):
        df = pd.DataFrame({"a": [1, None, 3], "b": [None, None, 3]})
        v = NullValidator(["a", "b"])
        counts = v.get_null_counts(df)
        assert counts["a"] == 1
        assert counts["b"] == 2

    def test_missing_column(self):
        df = pd.DataFrame({"name": ["Alice"]})
        v = NullValidator("missing_col")
        violations = v.get_violations(df)
        assert len(violations) == 1
