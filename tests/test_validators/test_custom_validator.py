"""Tests for custom validator."""

import pytest
import pandas as pd

from dataweave.validators.custom_validator import CustomValidator, CrossFieldValidator


class TestCustomValidator:

    def test_column_validation(self):
        df = pd.DataFrame({"age": [25, -5, 30]})
        v = CustomValidator("positive_age", lambda x: x > 0, column="age")
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_row_validation(self):
        df = pd.DataFrame({"start": [1, 5], "end": [10, 3]})
        v = CustomValidator("order", lambda row: row["start"] < row["end"])
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_dataframe_validation(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        v = CustomValidator("min_rows", lambda d: len(d) >= 5, row_level=False)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_valid_passes(self):
        df = pd.DataFrame({"val": [1, 2, 3]})
        v = CustomValidator("positive", lambda x: x > 0, column="val")
        assert v.is_valid(df)


class TestCrossFieldValidator:

    def test_cross_field_valid(self):
        df = pd.DataFrame({"min": [1, 2], "max": [10, 20]})
        v = CrossFieldValidator("bounds", ["min", "max"],
                                lambda vals: vals["min"] < vals["max"])
        assert v.is_valid(df)

    def test_cross_field_invalid(self):
        df = pd.DataFrame({"min": [10], "max": [5]})
        v = CrossFieldValidator("bounds", ["min", "max"],
                                lambda vals: vals["min"] < vals["max"])
        violations = v.get_violations(df)
        assert len(violations) == 1
