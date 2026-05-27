"""Tests for cast transform."""

import pytest
import pandas as pd

from dataweave.transforms.cast import CastTransform
from dataweave.core.types import DataType


class TestCastTransform:

    def test_cast_to_string(self):
        df = pd.DataFrame({"val": [1, 2, 3]})
        ct = CastTransform()
        ct.add_cast("val", DataType.STRING)
        result = ct.execute(df)
        assert result["val"].iloc[0] == "1"

    def test_cast_to_integer(self):
        df = pd.DataFrame({"val": ["1", "2", "3"]})
        ct = CastTransform()
        ct.add_cast("val", DataType.INTEGER)
        result = ct.execute(df)
        assert result["val"].iloc[0] == 1

    def test_cast_to_float(self):
        df = pd.DataFrame({"val": ["1.5", "2.5"]})
        ct = CastTransform()
        ct.add_cast("val", DataType.FLOAT)
        result = ct.execute(df)
        assert result["val"].iloc[0] == 1.5

    def test_cast_to_boolean(self):
        df = pd.DataFrame({"val": ["true", "false", "yes", "no"]})
        ct = CastTransform()
        ct.add_cast("val", DataType.BOOLEAN)
        result = ct.execute(df)
        assert result["val"].iloc[0] is True
        assert result["val"].iloc[1] is False

    def test_cast_missing_column(self):
        from dataweave.core.exceptions import TransformError
        df = pd.DataFrame({"val": [1]})
        ct = CastTransform()
        ct.add_cast("missing", DataType.STRING)
        with pytest.raises(TransformError):
            ct.execute(df)

    def test_cast_coerce_errors(self):
        df = pd.DataFrame({"val": ["abc", "2"]})
        ct = CastTransform(errors="coerce")
        ct.add_cast("val", DataType.INTEGER)
        result = ct.execute(df)
        assert pd.isna(result["val"].iloc[0])
