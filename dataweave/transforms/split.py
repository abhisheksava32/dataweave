"""Split transform for splitting columns."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class SplitTransform(BaseTransform):
    """Splits a column into multiple columns."""

    def __init__(self, column, delimiter=",", output_columns=None,
                 max_splits=-1, drop_original=False):
        super().__init__("split", "Split column into multiple columns")
        self.column = column
        self.delimiter = delimiter
        self.output_columns = output_columns
        self.max_splits = max_splits
        self.drop_original = drop_original

    def execute(self, df):
        if self.column not in df.columns:
            raise TransformError(f"Column '{self.column}' not found")

        try:
            result = df.copy()
            n = self.max_splits if self.max_splits > 0 else -1
            split_data = result[self.column].astype(str).str.split(
                self.delimiter, n=n, expand=True
            )

            if self.output_columns:
                for i, name in enumerate(self.output_columns):
                    if i < split_data.shape[1]:
                        result[name] = split_data[i]
                    else:
                        result[name] = None
            else:
                for i in range(split_data.shape[1]):
                    result[f"{self.column}_{i}"] = split_data[i]

            if self.drop_original:
                result = result.drop(columns=[self.column])

            logger.info("Split: split '%s' into %d columns",
                        self.column, split_data.shape[1])
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Split transform failed: {exc}", transform_name=self.name
            ) from exc
