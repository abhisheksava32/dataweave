"""Tests for core type definitions."""

import pytest
from dataweave.core.types import (
    DataType, StageType, JoinType, AggFunc, FilterOp,
    PipelineStatus, SortOrder, FillStrategy,
)


class TestDataType:

    def test_from_python_type(self):
        assert DataType.from_python_type(str) == DataType.STRING
        assert DataType.from_python_type(int) == DataType.INTEGER
        assert DataType.from_python_type(float) == DataType.FLOAT
        assert DataType.from_python_type(bool) == DataType.BOOLEAN

    def test_from_unknown_type(self):
        assert DataType.from_python_type(list) == DataType.STRING

    def test_coerce_string(self):
        assert DataType.coerce(42, DataType.STRING) == "42"

    def test_coerce_integer(self):
        assert DataType.coerce("42", DataType.INTEGER) == 42

    def test_coerce_float(self):
        assert DataType.coerce("3.14", DataType.FLOAT) == 3.14

    def test_coerce_boolean(self):
        assert DataType.coerce("true", DataType.BOOLEAN) is True
        assert DataType.coerce("no", DataType.BOOLEAN) is False

    def test_coerce_none(self):
        assert DataType.coerce(None, DataType.STRING) is None

    def test_enum_values(self):
        assert StageType.EXTRACT.value == "extract"
        assert JoinType.INNER.value == "inner"
        assert AggFunc.SUM.value == "sum"
        assert FilterOp.EQ.value == "eq"
        assert PipelineStatus.SUCCESS.value == "success"
        assert SortOrder.ASC.value == "asc"
        assert FillStrategy.MEAN.value == "mean"
