"""Tests for sort transform."""

import pytest
import pandas as pd

from dataweave.transforms.sort import SortTransform
from dataweave.core.types import SortOrder


class TestSortTransform:

    def test_sort_asc(self, sample_df):
        st = SortTransform()
        st.add_key("age", SortOrder.ASC)
        result = st.execute(sample_df)
        assert list(result["age"]) == sorted(sample_df["age"])

    def test_sort_desc(self, sample_df):
        st = SortTransform()
        st.add_key("age", SortOrder.DESC)
        result = st.execute(sample_df)
        assert list(result["age"]) == sorted(sample_df["age"], reverse=True)

    def test_sort_multiple_keys(self):
        df = pd.DataFrame({
            "city": ["B", "A", "A", "B"],
            "age": [30, 20, 25, 25],
        })
        st = SortTransform()
        st.add_key("city", SortOrder.ASC)
        st.add_key("age", SortOrder.ASC)
        result = st.execute(df)
        assert result.iloc[0]["city"] == "A"
        assert result.iloc[0]["age"] == 20

    def test_sort_empty_keys(self, sample_df):
        st = SortTransform()
        result = st.execute(sample_df)
        assert len(result) == len(sample_df)

    def test_sort_missing_column(self, sample_df):
        from dataweave.core.exceptions import TransformError
        st = SortTransform()
        st.add_key("nonexistent")
        with pytest.raises(TransformError):
            st.execute(sample_df)
