"""Map transform for column-level operations."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class MapTransform(BaseTransform):
    """Applies mapping functions to columns."""

    def __init__(self, mappings=None):
        super().__init__("map", "Apply functions to columns")
        self.mappings = mappings or {}

    def add_mapping(self, output_column, expression, source_columns=None):
        self.mappings[output_column] = {
            "expression": expression,
            "source_columns": source_columns,
        }
        return self

    def execute(self, df):
        result = df.copy()
        try:
            for output_col, mapping in self.mappings.items():
                expr = mapping["expression"]
                if callable(expr):
                    source_cols = mapping.get("source_columns")
                    if source_cols and len(source_cols) == 1:
                        result[output_col] = result[source_cols[0]].apply(expr)
                    elif source_cols:
                        result[output_col] = result[source_cols].apply(
                            lambda row: expr(*row), axis=1
                        )
                    else:
                        result[output_col] = result.apply(expr, axis=1)
                elif isinstance(expr, str):
                    result[output_col] = result.eval(expr)
                elif isinstance(expr, dict):
                    col = mapping.get("source_columns", [output_col])[0]
                    result[output_col] = result[col].map(expr)
                else:
                    result[output_col] = expr

            logger.info("Map: applied %d column mappings", len(self.mappings))
            return result
        except Exception as exc:
            raise TransformError(
                f"Map transform failed: {exc}", transform_name=self.name
            ) from exc

    def add_constant(self, column, value):
        self.mappings[column] = {"expression": value, "source_columns": None}
        return self

    def add_computed(self, output_column, func, source_columns):
        return self.add_mapping(output_column, func, source_columns)

    def add_rename(self, old_name, new_name):
        self.mappings[new_name] = {
            "expression": lambda x: x,
            "source_columns": [old_name],
        }
        return self

    def drop_columns(self, columns):
        for col in columns:
            self.mappings[f"__drop_{col}"] = {
                "expression": "__DROP__",
                "source_columns": [col],
            }
        return self
