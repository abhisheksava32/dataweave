"""Tests for aggregate transform."""

import pytest
import pandas as pd

from dataweave.transforms.aggregate import AggregateTransform
from dataweave.core.types import AggFunc


class TestAggregateTransform:

    def test_group_by_sum(self, sample_df):
        agg = AggregateTransform(group_by=["city"])
        agg.add_aggregation("salary", AggFunc.SUM)
        result = agg.execute(sample_df)
        assert len(result) == 3  # Mumbai, Delhi, Chennai

    def test_group_by_count(self, sample_df):
        agg = AggregateTransform(group_by=["city"])
        agg.add_aggregation("id", AggFunc.COUNT)
        result = agg.execute(sample_df)
        mumbai = result[result["city"] == "Mumbai"]
        assert mumbai.iloc[0]["id_count"] == 2

    def test_total_aggregate(self, sample_df):
        agg = AggregateTransform()
        agg.add_aggregation("salary", AggFunc.AVG, alias="avg_salary")
        result = agg.execute(sample_df)
        assert len(result) == 1
        assert abs(result.iloc[0]["avg_salary"] - 61000.0) < 0.01

    def test_min_max(self, sample_df):
        agg = AggregateTransform()
        agg.add_aggregation("age", AggFunc.MIN, alias="min_age")
        agg.add_aggregation("age", AggFunc.MAX, alias="max_age")
        result = agg.execute(sample_df)
        assert result.iloc[0]["min_age"] == 25
        assert result.iloc[0]["max_age"] == 35

    def test_count_distinct(self, sample_df):
        agg = AggregateTransform()
        agg.add_aggregation("city", AggFunc.COUNT_DISTINCT, alias="city_count")
        result = agg.execute(sample_df)
        assert result.iloc[0]["city_count"] == 3

    def test_empty_returns_copy(self, sample_df):
        agg = AggregateTransform()
        result = agg.execute(sample_df)
        assert len(result) == len(sample_df)
