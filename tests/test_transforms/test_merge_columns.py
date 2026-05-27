"""Tests for merge columns transform."""

import pytest
import pandas as pd

from dataweave.transforms.merge import MergeColumnsTransform


class TestMergeColumnsTransform:

    def test_basic_merge(self):
        df = pd.DataFrame({"first": ["John"], "last": ["Doe"]})
        mt = MergeColumnsTransform(
            columns=["first", "last"],
            output_column="full_name",
            separator=" ",
        )
        result = mt.execute(df)
        assert result["full_name"].iloc[0] == "John Doe"

    def test_custom_separator(self):
        df = pd.DataFrame({"a": ["x"], "b": ["y"]})
        mt = MergeColumnsTransform(["a", "b"], "combined", separator="-")
        result = mt.execute(df)
        assert result["combined"].iloc[0] == "x-y"

    def test_drop_source(self):
        df = pd.DataFrame({"a": ["x"], "b": ["y"]})
        mt = MergeColumnsTransform(["a", "b"], "c", drop_source=True)
        result = mt.execute(df)
        assert "a" not in result.columns
        assert "c" in result.columns

    def test_missing_column_error(self):
        from dataweave.core.exceptions import TransformError
        df = pd.DataFrame({"a": [1]})
        mt = MergeColumnsTransform(["a", "missing"], "c")
        with pytest.raises(TransformError):
            mt.execute(df)

    def test_null_handling(self):
        df = pd.DataFrame({"a": ["hello"], "b": [None]})
        mt = MergeColumnsTransform(["a", "b"], "c", na_repr="")
        result = mt.execute(df)
        assert "hello" in result["c"].iloc[0]
