"""Tests for regex validator."""

import pytest
import pandas as pd

from dataweave.validators.regex_validator import RegexValidator


class TestRegexValidator:

    def test_valid_pattern(self):
        df = pd.DataFrame({"email": ["a@b.com", "x@y.org"]})
        v = RegexValidator("email", r".+@.+\..+")
        assert v.is_valid(df)

    def test_invalid_pattern(self):
        df = pd.DataFrame({"email": ["a@b.com", "not-email"]})
        v = RegexValidator("email", r"^.+@.+\..+$")
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_inverted(self):
        df = pd.DataFrame({"val": ["abc", "123"]})
        v = RegexValidator("val", r"^\d+$", invert=True)
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_missing_column(self):
        df = pd.DataFrame({"a": [1]})
        v = RegexValidator("missing", r".*")
        violations = v.get_violations(df)
        assert len(violations) == 1

    def test_null_values_skipped(self):
        df = pd.DataFrame({"val": ["abc", None, "def"]})
        v = RegexValidator("val", r"^[a-z]+$")
        assert v.is_valid(df)
