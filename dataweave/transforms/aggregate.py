"""Aggregate transform for grouping and summarizing data."""

import logging

import pandas as pd
import numpy as np

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import AggFunc
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class AggregateTransform(BaseTransform):
    """Groups data and computes aggregate functions."""

    def __init__(self, group_by=None, aggregations=None):
        super().__init__("aggregate", "Group and aggregate data")
        self.group_by = group_by or []
        self.aggregations = aggregations or {}

    def add_aggregation(self, column, func, alias=None):
        if isinstance(func, str):
            func = AggFunc(func)
        key = alias or f"{column}_{func.value}"
        self.aggregations[key] = {"column": column, "func": func}
        return self

    def execute(self, df):
        if not self.group_by and not self.aggregations:
            return df.copy()

        try:
            if self.group_by:
                return self._grouped_aggregate(df)
            else:
                return self._total_aggregate(df)
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Aggregate transform failed: {exc}", transform_name=self.name
            ) from exc

    def _grouped_aggregate(self, df):
        agg_spec = {}
        rename_map = {}
        for alias, agg_info in self.aggregations.items():
            col = agg_info["column"]
            func = agg_info["func"]
            pandas_func = self._to_pandas_func(func)
            if col not in agg_spec:
                agg_spec[col] = []
            agg_spec[col].append(pandas_func)
            rename_map[(col, pandas_func)] = alias

        grouped = df.groupby(self.group_by, dropna=False)
        result = grouped.agg(agg_spec)

        result.columns = [
            rename_map.get((c1, c2), f"{c1}_{c2}")
            for c1, c2 in result.columns
        ]
        result = result.reset_index()

        logger.info("Aggregate: %d groups from %d rows", len(result), len(df))
        return result

    def _total_aggregate(self, df):
        row = {}
        for alias, agg_info in self.aggregations.items():
            col = agg_info["column"]
            func = agg_info["func"]
            values = df[col].dropna()
            row[alias] = self._compute_agg(values, func)

        return pd.DataFrame([row])

    def _compute_agg(self, series, func):
        if func == AggFunc.SUM:
            total = 0.0
            for val in series:
                total += float(val)
            return total
        elif func == AggFunc.AVG:
            total = 0.0
            count = 0
            for val in series:
                total += float(val)
                count += 1
            return total / count if count > 0 else 0.0
        elif func == AggFunc.COUNT:
            return len(series)
        elif func == AggFunc.MIN:
            return series.min()
        elif func == AggFunc.MAX:
            return series.max()
        elif func == AggFunc.MEDIAN:
            return series.median()
        elif func == AggFunc.STD:
            return series.std()
        elif func == AggFunc.FIRST:
            return series.iloc[0] if len(series) > 0 else None
        elif func == AggFunc.LAST:
            return series.iloc[-1] if len(series) > 0 else None
        elif func == AggFunc.COUNT_DISTINCT:
            return series.nunique()
        else:
            raise TransformError(f"Unsupported aggregate function: {func}")

    def _to_pandas_func(self, func):
        mapping = {
            AggFunc.SUM: "sum",
            AggFunc.AVG: "mean",
            AggFunc.COUNT: "count",
            AggFunc.MIN: "min",
            AggFunc.MAX: "max",
            AggFunc.MEDIAN: "median",
            AggFunc.STD: "std",
            AggFunc.FIRST: "first",
            AggFunc.LAST: "last",
            AggFunc.COUNT_DISTINCT: "nunique",
        }
        return mapping.get(func, "sum")
