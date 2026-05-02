"""Tests for data profiler."""

import pytest
import pandas as pd

from dataweave.profiling.profiler import DataProfiler


class TestDataProfiler:

    def test_basic_profile(self, sample_df):
        profiler = DataProfiler()
        profile = profiler.profile(sample_df, name="test")
        assert profile["row_count"] == 5
        assert profile["column_count"] == 5
        assert "columns" in profile

    def test_column_stats(self, sample_df):
        profiler = DataProfiler()
        profile = profiler.profile(sample_df)
        col_stats = profile["columns"]["age"]
        assert "count" in col_stats
        assert "null_count" in col_stats
        assert "unique_count" in col_stats

    def test_numeric_stats(self, sample_df):
        profiler = DataProfiler()
        profile = profiler.profile(sample_df)
        age_stats = profile["columns"]["age"]
        assert "mean" in age_stats
        assert "min" in age_stats
        assert "max" in age_stats

    def test_completeness(self, df_with_nulls):
        profiler = DataProfiler()
        profile = profiler.profile(df_with_nulls)
        assert 0 < profile["completeness"] < 1

    def test_duplicate_count(self, sample_df):
        profiler = DataProfiler()
        profile = profiler.profile(sample_df)
        assert profile["duplicate_rows"] == 0

    def test_summary(self, sample_df):
        profiler = DataProfiler()
        profiler.profile(sample_df, name="test")
        summary = profiler.summary("test")
        assert "rows" in summary
        assert "columns" in summary
