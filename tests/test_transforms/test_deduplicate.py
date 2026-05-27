"""Tests for deduplicate transform."""

import pytest
import pandas as pd

from dataweave.transforms.deduplicate import DeduplicateTransform


class TestDeduplicateTransform:

    def test_remove_duplicates(self):
        df = pd.DataFrame({"a": [1, 2, 2, 3, 3, 3]})
        dt = DeduplicateTransform()
        result = dt.execute(df)
        assert len(result) == 3

    def test_no_duplicates(self, sample_df):
        dt = DeduplicateTransform()
        result = dt.execute(sample_df)
        assert len(result) == len(sample_df)

    def test_subset_columns(self):
        df = pd.DataFrame({
            "name": ["Alice", "Alice", "Bob"],
            "age": [25, 30, 25],
        })
        dt = DeduplicateTransform(columns=["name"])
        result = dt.execute(df)
        assert len(result) == 2

    def test_keep_last(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "y", "z"]})
        dt = DeduplicateTransform(keep="last")
        result = dt.execute(df)
        assert result.iloc[0]["b"] == "y"

    def test_count_duplicates(self):
        df = pd.DataFrame({"a": [1, 2, 2, 3]})
        dt = DeduplicateTransform()
        assert dt.count_duplicates(df) == 1
