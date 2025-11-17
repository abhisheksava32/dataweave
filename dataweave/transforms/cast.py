"""Type casting transform."""

import logging
from datetime import datetime

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import DataType
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class CastTransform(BaseTransform):
    """Casts column data types."""

    def __init__(self, cast_map=None, errors="coerce"):
        super().__init__("cast", "Cast column types")
        self.cast_map = cast_map or {}
        self.errors = errors

    def add_cast(self, column, target_type):
        if isinstance(target_type, str):
            target_type = DataType(target_type)
        self.cast_map[column] = target_type
        return self

    def execute(self, df):
        result = df.copy()
        try:
            for column, target_type in self.cast_map.items():
                if column not in result.columns:
                    raise TransformError(f"Column '{column}' not found for casting")
                result[column] = self._cast_column(result[column], target_type)

            logger.info("Cast: converted %d columns", len(self.cast_map))
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Cast transform failed: {exc}", transform_name=self.name
            ) from exc

    def _cast_column(self, series, target_type):
        if target_type == DataType.STRING:
            return series.astype(str)
        elif target_type == DataType.INTEGER:
            return pd.to_numeric(series, errors=self.errors).astype("Int64")
        elif target_type == DataType.FLOAT:
            return pd.to_numeric(series, errors=self.errors)
        elif target_type == DataType.BOOLEAN:
            return series.map(self._to_bool)
        elif target_type == DataType.DATE:
            return pd.to_datetime(series, errors=self.errors).dt.date
        elif target_type == DataType.DATETIME:
            return pd.to_datetime(series, errors=self.errors)
        else:
            return series

    @staticmethod
    def _to_bool(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() in ("true", "1", "yes", "y")
        if isinstance(value, (int, float)):
            return bool(value)
        return False
