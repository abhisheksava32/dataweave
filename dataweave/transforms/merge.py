"""Merge transform for combining columns."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class MergeColumnsTransform(BaseTransform):
    """Merges multiple columns into a single column."""

    def __init__(self, columns, output_column, separator=" ",
                 drop_source=False, na_repr=""):
        super().__init__("merge_columns", "Merge columns into one")
        self.columns = columns
        self.output_column = output_column
        self.separator = separator
        self.drop_source = drop_source
        self.na_repr = na_repr

    def execute(self, df):
        try:
            result = df.copy()
            missing = [c for c in self.columns if c not in result.columns]
            if missing:
                raise TransformError(f"Columns not found: {missing}")

            parts = []
            for col in self.columns:
                parts.append(result[col].fillna(self.na_repr).astype(str))

            result[self.output_column] = parts[0]
            for part in parts[1:]:
                result[self.output_column] = (
                    result[self.output_column] + self.separator + part
                )

            if self.drop_source:
                cols_to_drop = [c for c in self.columns if c != self.output_column]
                result = result.drop(columns=cols_to_drop)

            logger.info("Merge: combined %d columns into '%s'",
                        len(self.columns), self.output_column)
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Merge columns failed: {exc}", transform_name=self.name
            ) from exc
