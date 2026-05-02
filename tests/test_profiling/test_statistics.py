"""Tests for statistical analysis."""

import pytest
import pandas as pd
import numpy as np

from dataweave.profiling.statistics import ColumnStatistics, compute_correlation_matrix


class TestColumnStatistics:

    def test_numeric_stats(self):
        series = pd.Series([1, 2, 3, 4, 5], name="values")
        stats = ColumnStatistics(series).compute()
        assert stats["count"] == 5
        assert stats["mean"] == 3.0
        assert stats["min"] == 1.0
        assert stats["max"] == 5.0

    def test_string_stats(self):
        series = pd.Series(["hello", "world", "test"], name="words")
        stats = ColumnStatistics(series).compute()
        assert "min_length" in stats
        assert "max_length" in stats
        assert "top_values" in stats

    def test_null_handling(self):
        series = pd.Series([1, None, 3, None, 5], name="values")
        stats = ColumnStatistics(series).compute()
        assert stats["null_count"] == 2
        assert abs(stats["null_rate"] - 0.4) < 0.01

    def test_all_nulls(self):
        series = pd.Series([None, None, None], name="empty")
        stats = ColumnStatistics(series).compute()
        assert stats["null_count"] == 3


class TestCorrelation:

    def test_correlation_matrix(self):
        df = pd.DataFrame({
            "a": [1, 2, 3, 4, 5],
            "b": [2, 4, 6, 8, 10],
            "c": [5, 4, 3, 2, 1],
        })
        corr = compute_correlation_matrix(df)
        assert abs(corr["a"]["b"] - 1.0) < 0.01
        assert abs(corr["a"]["c"] - (-1.0)) < 0.01
