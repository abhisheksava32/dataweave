"""Tests for date parsing transform."""

import pytest
import pandas as pd
from datetime import datetime

from dataweave.transforms.date_parse import DateParseTransform


class TestDateParseTransform:

    def test_parse_iso_format(self):
        df = pd.DataFrame({"date": ["2024-01-15", "2024-06-20", "2024-12-31"]})
        dp = DateParseTransform(column="date")
        result = dp.execute(df)
        assert result["date"].iloc[0] == datetime(2024, 1, 15)

    def test_parse_slash_format(self):
        df = pd.DataFrame({"date": ["15/01/2024", "20/06/2024"]})
        dp = DateParseTransform(column="date")
        result = dp.execute(df)
        assert result["date"].iloc[0].day == 15

    def test_parse_with_time(self):
        df = pd.DataFrame({"ts": ["2024-01-15T10:30:00"]})
        dp = DateParseTransform(column="ts")
        result = dp.execute(df)
        assert result["ts"].iloc[0].hour == 10

    def test_parse_null_values(self):
        df = pd.DataFrame({"date": ["2024-01-15", None, ""]})
        dp = DateParseTransform(column="date")
        result = dp.execute(df)
        assert pd.notna(result["date"].iloc[0])
        assert pd.isna(result["date"].iloc[1])

    def test_output_column(self):
        df = pd.DataFrame({"raw_date": ["2024-01-15"]})
        dp = DateParseTransform(column="raw_date", output_column="parsed")
        result = dp.execute(df)
        assert "parsed" in result.columns

    def test_output_format(self):
        df = pd.DataFrame({"date": ["15/01/2024"]})
        dp = DateParseTransform(column="date", output_format="%Y-%m-%d")
        result = dp.execute(df)
        assert result["date"].iloc[0] == "2024-01-15"

    def test_invalid_date_coerce(self):
        df = pd.DataFrame({"date": ["not-a-date"]})
        dp = DateParseTransform(column="date", errors="coerce")
        result = dp.execute(df)
        assert pd.isna(result["date"].iloc[0])

    def test_detect_format(self):
        df = pd.DataFrame({"date": ["2024-01-15", "2024-02-20", "2024-03-25"]})
        dp = DateParseTransform(column="date")
        fmt = dp.detect_format(df["date"])
        assert fmt == "%Y-%m-%d"
