"""Pivot and unpivot transforms."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class PivotTransform(BaseTransform):
    """Pivots data from long to wide format."""

    def __init__(self, index, columns, values, aggfunc="first", fill_value=None):
        super().__init__("pivot", "Pivot data from long to wide format")
        self.index = index
        self.columns = columns
        self.values = values
        self.aggfunc = aggfunc
        self.fill_value = fill_value

    def execute(self, df):
        try:
            result = pd.pivot_table(
                df,
                index=self.index,
                columns=self.columns,
                values=self.values,
                aggfunc=self.aggfunc,
                fill_value=self.fill_value,
            )
            if isinstance(result.columns, pd.MultiIndex):
                result.columns = [
                    f"{col[0]}_{col[1]}" for col in result.columns
                ]
            result = result.reset_index()
            logger.info("Pivot: %d rows -> %d rows, %d columns",
                        len(df), len(result), len(result.columns))
            return result
        except Exception as exc:
            raise TransformError(
                f"Pivot transform failed: {exc}", transform_name=self.name
            ) from exc


class UnpivotTransform(BaseTransform):
    """Unpivots data from wide to long format."""

    def __init__(self, id_vars, value_vars=None, var_name="variable",
                 value_name="value"):
        super().__init__("unpivot", "Unpivot data from wide to long format")
        self.id_vars = id_vars
        self.value_vars = value_vars
        self.var_name = var_name
        self.value_name = value_name

    def execute(self, df):
        try:
            value_vars = self.value_vars
            if value_vars is None:
                value_vars = [c for c in df.columns if c not in self.id_vars]

            result = pd.melt(
                df,
                id_vars=self.id_vars,
                value_vars=value_vars,
                var_name=self.var_name,
                value_name=self.value_name,
            )
            logger.info("Unpivot: %d rows -> %d rows", len(df), len(result))
            return result
        except Exception as exc:
            raise TransformError(
                f"Unpivot transform failed: {exc}", transform_name=self.name
            ) from exc
