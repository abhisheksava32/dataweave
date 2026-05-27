"""Tests for fill transform."""

import pytest
import pandas as pd

from dataweave.transforms.fill import FillTransform
from dataweave.core.types import FillStrategy


class TestFillTransform:

    def test_fill_constant(self):
        df = pd.DataFrame({"a": [1, None, 3]})
        ft = FillTransform(strategy=FillStrategy.CONSTANT, value=0)
        result = ft.execute(df)
        assert result["a"].iloc[1] == 0

    def test_fill_forward(self):
        df = pd.DataFrame({"a": [1, None, None, 4]})
        ft = FillTransform(strategy=FillStrategy.FORWARD)
        result = ft.execute(df)
        assert result["a"].iloc[1] == 1
        assert result["a"].iloc[2] == 1

    def test_fill_backward(self):
        df = pd.DataFrame({"a": [None, None, 3]})
        ft = FillTransform(strategy=FillStrategy.BACKWARD)
        result = ft.execute(df)
        assert result["a"].iloc[0] == 3

    def test_fill_mean(self):
        df = pd.DataFrame({"a": [2.0, None, 4.0]})
        ft = FillTransform(strategy=FillStrategy.MEAN)
        result = ft.execute(df)
        assert result["a"].iloc[1] == 3.0

    def test_fill_specific_columns(self):
        df = pd.DataFrame({"a": [1, None], "b": [None, 2]})
        ft = FillTransform(columns=["a"], strategy=FillStrategy.CONSTANT, value=0)
        result = ft.execute(df)
        assert result["a"].iloc[1] == 0
        assert pd.isna(result["b"].iloc[0])
