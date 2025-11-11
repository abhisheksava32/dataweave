"""Sort transform for ordering data."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.types import SortOrder
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class SortTransform(BaseTransform):
    """Sorts DataFrame by specified columns."""

    def __init__(self, sort_keys=None):
        super().__init__("sort", "Sort data by columns")
        self.sort_keys = sort_keys or []

    def add_key(self, column, order=SortOrder.ASC, na_position="last"):
        self.sort_keys.append({
            "column": column,
            "order": order if isinstance(order, SortOrder) else SortOrder(order),
            "na_position": na_position,
        })
        return self

    def execute(self, df):
        if not self.sort_keys:
            return df.copy()

        try:
            columns = [k["column"] for k in self.sort_keys]
            ascending = [k["order"] == SortOrder.ASC for k in self.sort_keys]
            na_pos = self.sort_keys[0].get("na_position", "last")

            for col in columns:
                if col not in df.columns:
                    raise TransformError(f"Sort column '{col}' not found")

            result = df.sort_values(
                by=columns,
                ascending=ascending,
                na_position=na_pos,
            ).reset_index(drop=True)

            logger.info("Sort: ordered %d rows by %s", len(result), columns)
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Sort transform failed: {exc}", transform_name=self.name
            ) from exc
