"""Deduplication transform."""

import logging

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)


class DeduplicateTransform(BaseTransform):
    """Removes duplicate rows from data."""

    def __init__(self, columns=None, keep="first"):
        super().__init__("deduplicate", "Remove duplicate rows")
        self.columns = columns
        self.keep = keep

    def execute(self, df):
        try:
            subset = self.columns if self.columns else None
            original_count = len(df)
            result = df.drop_duplicates(
                subset=subset, keep=self.keep
            ).reset_index(drop=True)
            removed = original_count - len(result)
            logger.info("Deduplicate: removed %d duplicates (%d -> %d rows)",
                        removed, original_count, len(result))
            return result
        except Exception as exc:
            raise TransformError(
                f"Deduplicate transform failed: {exc}", transform_name=self.name
            ) from exc

    def count_duplicates(self, df):
        subset = self.columns if self.columns else None
        return len(df) - len(df.drop_duplicates(subset=subset))
