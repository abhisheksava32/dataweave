"""Tests for unique validator."""

import pytest
import pandas as pd

from dataweave.validators.unique_validator import UniqueValidator


class TestUniqueValidator:

    def test_all_unique(self):
        df = pd.DataFrame({"id": [1, 2, 3]})
        v = UniqueValidator("id")
        assert v.is_valid(df)

    def test_has_duplicates(self):
        df = pd.DataFrame({"id": [1, 2, 2, 3]})
        v = UniqueValidator("id")
        violations = v.get_violations(df)
        assert len(violations) >= 1

    def test_multiple_columns(self):
        df = pd.DataFrame({
            "first": ["A", "A", "B"],
            "last": ["X", "X", "X"],
        })
        v = UniqueValidator(["first", "last"])
        violations = v.get_violations(df)
        assert len(violations) >= 1

    def test_null_ignored(self):
        df = pd.DataFrame({"id": [1, None, None, 2]})
        v = UniqueValidator("id", ignore_null=True)
        assert v.is_valid(df)

    def test_missing_column(self):
        df = pd.DataFrame({"a": [1]})
        v = UniqueValidator("missing")
        violations = v.get_violations(df)
        assert len(violations) == 1
