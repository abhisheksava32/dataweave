"""Tests for pivot and unpivot transforms."""

import pytest
import pandas as pd

from dataweave.transforms.pivot import PivotTransform, UnpivotTransform


@pytest.fixture
def sales_df():
    return pd.DataFrame({
        "product": ["A", "A", "B", "B"],
        "region": ["East", "West", "East", "West"],
        "revenue": [100, 200, 150, 250],
    })


class TestPivotTransform:

    def test_basic_pivot(self, sales_df):
        pt = PivotTransform(
            index="product", columns="region",
            values="revenue", aggfunc="sum",
        )
        result = pt.execute(sales_df)
        assert len(result) == 2  # A and B
        assert len(result.columns) >= 3

    def test_pivot_with_fill(self, sales_df):
        pt = PivotTransform(
            index="product", columns="region",
            values="revenue", fill_value=0,
        )
        result = pt.execute(sales_df)
        assert result.isna().sum().sum() == 0


class TestUnpivotTransform:

    def test_basic_unpivot(self):
        wide_df = pd.DataFrame({
            "name": ["Alice", "Bob"],
            "math": [90, 85],
            "science": [88, 92],
        })
        ut = UnpivotTransform(
            id_vars=["name"],
            value_vars=["math", "science"],
            var_name="subject",
            value_name="score",
        )
        result = ut.execute(wide_df)
        assert len(result) == 4
        assert "subject" in result.columns
        assert "score" in result.columns
