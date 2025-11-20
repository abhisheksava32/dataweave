"""Fill transform for handling missing values."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import FillStrategy
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class FillTransform(BaseTransform):
    """Fills missing values using various strategies."""

    def __init__(self, columns=None, strategy=FillStrategy.CONSTANT, value=None):
        super().__init__("fill", "Fill missing values")
        self.columns = columns
        self.strategy = strategy if isinstance(strategy, FillStrategy) else FillStrategy(strategy)
        self.value = value

    def execute(self, df):
        result = df.copy()
        try:
            cols = self.columns or list(result.columns)
            for col in cols:
                if col not in result.columns:
                    continue
                result[col] = self._fill_column(result[col])

            filled = df.isna().sum().sum() - result.isna().sum().sum()
            logger.info("Fill: filled %d missing values using %s",
                        filled, self.strategy.value)
            return result
        except Exception as exc:
            raise TransformError(
                f"Fill transform failed: {exc}", transform_name=self.name
            ) from exc

    def _fill_column(self, series):
        if self.strategy == FillStrategy.CONSTANT:
            return series.fillna(self.value)
        elif self.strategy == FillStrategy.FORWARD:
            return series.ffill()
        elif self.strategy == FillStrategy.BACKWARD:
            return series.bfill()
        elif self.strategy == FillStrategy.MEAN:
            if pd.api.types.is_numeric_dtype(series):
                return series.fillna(series.mean())
            return series
        elif self.strategy == FillStrategy.MEDIAN:
            if pd.api.types.is_numeric_dtype(series):
                return series.fillna(series.median())
            return series
        elif self.strategy == FillStrategy.MODE:
            mode_val = series.mode()
            if len(mode_val) > 0:
                return series.fillna(mode_val.iloc[0])
            return series
        else:
            return series
