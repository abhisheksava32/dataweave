"""Tests for join transform."""

import pytest
import pandas as pd

from dataweave.transforms.join import JoinTransform
from dataweave.core.types import JoinType


@pytest.fixture
def left_df():
    return pd.DataFrame({
        "id": [1, 2, 3, 4],
        "name": ["Alice", "Bob", "Charlie", "Diana"],
    })


@pytest.fixture
def right_df():
    return pd.DataFrame({
        "id": [2, 3, 4, 5],
        "score": [85, 90, 75, 95],
    })


class TestJoinTransform:

    def test_inner_join(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id", right_on="id",
            join_type=JoinType.INNER,
        )
        result = jt.execute(left_df)
        assert len(result) == 3  # ids 2, 3, 4

    def test_left_join(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id", right_on="id",
            join_type=JoinType.LEFT,
        )
        result = jt.execute(left_df)
        assert len(result) == 4

    def test_right_join(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id", right_on="id",
            join_type=JoinType.RIGHT,
        )
        result = jt.execute(left_df)
        assert len(result) == 4

    def test_full_join(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id", right_on="id",
            join_type=JoinType.FULL,
        )
        result = jt.execute(left_df)
        assert len(result) == 5  # ids 1-5

    def test_cross_join(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id",
            join_type=JoinType.CROSS,
        )
        result = jt.execute(left_df)
        assert len(result) == 16  # 4 x 4

    def test_no_right_data_raises(self, left_df):
        jt = JoinTransform(left_on="id")
        with pytest.raises(Exception):
            jt.execute(left_df)

    def test_join_preserves_columns(self, left_df, right_df):
        jt = JoinTransform(
            right_data=right_df, left_on="id", right_on="id",
            join_type=JoinType.INNER,
        )
        result = jt.execute(left_df)
        assert "name" in result.columns
        assert "score" in result.columns
