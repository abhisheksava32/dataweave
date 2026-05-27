"""Tests for split transform."""

import pytest
import pandas as pd

from dataweave.transforms.split import SplitTransform


class TestSplitTransform:

    def test_basic_split(self):
        df = pd.DataFrame({"name": ["John,Doe", "Jane,Smith"]})
        st = SplitTransform(column="name", delimiter=",",
                           output_columns=["first", "last"])
        result = st.execute(df)
        assert result["first"].iloc[0] == "John"
        assert result["last"].iloc[0] == "Doe"

    def test_split_default_names(self):
        df = pd.DataFrame({"data": ["a,b,c"]})
        st = SplitTransform(column="data", delimiter=",")
        result = st.execute(df)
        assert "data_0" in result.columns

    def test_drop_original(self):
        df = pd.DataFrame({"name": ["A,B"]})
        st = SplitTransform(column="name", delimiter=",",
                           output_columns=["first", "last"],
                           drop_original=True)
        result = st.execute(df)
        assert "name" not in result.columns
        assert "first" in result.columns

    def test_max_splits(self):
        df = pd.DataFrame({"data": ["a,b,c,d"]})
        st = SplitTransform(column="data", delimiter=",", max_splits=2)
        result = st.execute(df)
        cols = [c for c in result.columns if c.startswith("data_")]
        assert len(cols) == 3

    def test_missing_column(self):
        from dataweave.core.exceptions import TransformError
        df = pd.DataFrame({"a": [1]})
        st = SplitTransform(column="missing")
        with pytest.raises(TransformError):
            st.execute(df)
