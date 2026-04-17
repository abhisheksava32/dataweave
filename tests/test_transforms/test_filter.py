"""Tests for filter transform."""

import pytest
import pandas as pd

from dataweave.transforms.filter import FilterTransform, FilterCondition
from dataweave.core.types import FilterOp


class TestFilterTransform:

    def test_single_condition_eq(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("city", FilterOp.EQ, "Mumbai")
        result = ft.execute(sample_df)
        assert len(result) == 2
        assert all(result["city"] == "Mumbai")

    def test_condition_gt(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("age", FilterOp.GT, 30)
        result = ft.execute(sample_df)
        assert all(result["age"] > 30)

    def test_condition_in(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("name", FilterOp.IN, ["Alice", "Bob"])
        result = ft.execute(sample_df)
        assert len(result) == 2

    def test_condition_is_null(self, df_with_nulls):
        ft = FilterTransform()
        ft.add_condition("name", FilterOp.IS_NULL)
        result = ft.execute(df_with_nulls)
        assert len(result) == 2

    def test_condition_is_not_null(self, df_with_nulls):
        ft = FilterTransform()
        ft.add_condition("name", FilterOp.IS_NOT_NULL)
        result = ft.execute(df_with_nulls)
        assert len(result) == 3

    def test_condition_between(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("age", FilterOp.BETWEEN, (28, 33))
        result = ft.execute(sample_df)
        assert all((result["age"] >= 28) & (result["age"] <= 33))

    def test_and_conditions(self, sample_df):
        ft = FilterTransform(logic="AND")
        ft.add_condition("city", FilterOp.EQ, "Mumbai")
        ft.add_condition("age", FilterOp.GT, 30)
        result = ft.execute(sample_df)
        assert len(result) == 1
        assert result.iloc[0]["name"] == "Charlie"

    def test_empty_conditions(self, sample_df):
        ft = FilterTransform()
        result = ft.execute(sample_df)
        assert len(result) == len(sample_df)

    def test_no_match(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("age", FilterOp.GT, 100)
        result = ft.execute(sample_df)
        assert len(result) == 0

    def test_condition_contains(self, sample_df):
        ft = FilterTransform()
        ft.add_condition("name", FilterOp.CONTAINS, "li")
        result = ft.execute(sample_df)
        assert len(result) == 2  # Alice, Charlie


class TestFilterCondition:

    def test_string_operator(self):
        cond = FilterCondition("col", "eq", "value")
        assert cond.operator == FilterOp.EQ

    def test_evaluate_eq(self, sample_df):
        cond = FilterCondition("age", FilterOp.EQ, 30)
        mask = cond.evaluate(sample_df)
        assert mask.sum() == 1
