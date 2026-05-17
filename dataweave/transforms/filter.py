"""Filter transform for row selection."""

import re
import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import FilterOp
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class FilterCondition:
    """Represents a single filter condition."""

    def __init__(self, column, operator, value=None):
        if isinstance(operator, str):
            operator = FilterOp(operator)
        self.column = column
        self.operator = operator
        self.value = value

    def evaluate(self, df):
        if self.column not in df.columns:
            raise TransformError(f"Column '{self.column}' not found in data")

        col = df[self.column]

        if self.operator == FilterOp.EQ:
            return col == self.value
        elif self.operator == FilterOp.NE:
            return col != self.value
        elif self.operator == FilterOp.GT:
            return col > self.value
        elif self.operator == FilterOp.GE:
            return col >= self.value
        elif self.operator == FilterOp.LT:
            return col < self.value
        elif self.operator == FilterOp.LE:
            return col <= self.value
        elif self.operator == FilterOp.IN:
            return col.isin(self.value)
        elif self.operator == FilterOp.NOT_IN:
            return ~col.isin(self.value)
        elif self.operator == FilterOp.IS_NULL:
            return col.isna()
        elif self.operator == FilterOp.IS_NOT_NULL:
            return col.notna()
        elif self.operator == FilterOp.LIKE:
            pattern = self.value.replace("%", ".*").replace("_", ".")
            return col.astype(str).str.match(pattern, na=False)
        elif self.operator == FilterOp.REGEX:
            return col.astype(str).str.match(self.value, na=False)
        elif self.operator == FilterOp.BETWEEN:
            low, high = self.value
            return (col >= low) & (col <= high)
        elif self.operator == FilterOp.CONTAINS:
            return col.astype(str).str.contains(self.value, na=False)
        elif self.operator == FilterOp.STARTS_WITH:
            return col.astype(str).str.startswith(self.value, na=False)
        elif self.operator == FilterOp.ENDS_WITH:
            return col.astype(str).str.endswith(self.value, na=False)
        else:
            raise TransformError(f"Unsupported operator: {self.operator}")


class FilterTransform(BaseTransform):
    """Filters rows based on conditions."""

    def __init__(self, conditions=None, logic="AND"):
        super().__init__("filter", "Filter rows based on conditions")
        self.conditions = conditions or []
        self.logic = logic.upper()

    def add_condition(self, column, operator, value=None):
        condition = FilterCondition(column, operator, value)
        self.conditions.append(condition)
        return self

    def execute(self, df):
        if not self.conditions:
            return df.copy()

        try:
            masks = [cond.evaluate(df) for cond in self.conditions]
            combined = masks[0]
            for mask in masks[1:]:
                if self.logic == "OR":
                    combined = combined | mask
                else:
                    combined = combined & mask

            result = df[combined].reset_index(drop=True)
            logger.info("Filter: %d -> %d rows (logic=%s)",
                        len(df), len(result), self.logic)
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Filter transform failed: {exc}", transform_name=self.name
            ) from exc
