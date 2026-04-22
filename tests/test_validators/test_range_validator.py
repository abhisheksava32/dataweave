"""Tests for range validator."""

import pytest
import pandas as pd

from dataweave.validators.range_validator import RangeValidator


class TestRangeValidator:

    def test_within_range(self):
        df = pd.DataFrame({"age": [25, 30, 35]})
        v = RangeValidator("age", min_value=18, max_value=65)
        violations = v.get_violations(df)
        assert len(violations) == 0

    def test_below_minimum(self):
        df = pd.DataFrame({"age": [15, 25, 30]})
        v = RangeValidator("age", min_value=18)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_above_maximum(self):
        df = pd.DataFrame({"score": [50, 80, 110]})
        v = RangeValidator("score", max_value=100)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_exclusive_bounds(self):
        df = pd.DataFrame({"val": [0, 5, 10]})
        v = RangeValidator("val", min_value=0, max_value=10,
                           inclusive_min=False, inclusive_max=False)
        violations = v.get_violations(df)
        assert len(violations) == 2

    def test_null_values_skipped(self):
        df = pd.DataFrame({"val": [5, None, 8]})
        v = RangeValidator("val", min_value=0, max_value=10)
        violations = v.get_violations(df)
        assert len(violations) == 0
