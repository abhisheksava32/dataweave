"""Null checking validator."""

import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class NullValidator(BaseValidator):
    """Validates that columns do not contain null values."""

    def __init__(self, columns, max_null_fraction=0.0):
        if isinstance(columns, str):
            columns = [columns]
        super().__init__("null_check", "Null value validation")
        self.columns = columns
        self.max_null_fraction = max_null_fraction

    def validate(self, df):
        results = []
        for column in self.columns:
            if column not in df.columns:
                results.append(ValidationResult(
                    False, column, None, None,
                    f"Column '{column}' does not exist",
                    self.name,
                ))
                continue

            col_results = self._validate_column(df, column)
            results.extend(col_results)

        return results

    def _validate_column(self, df, column):
        results = []
        null_count = 0
        total = len(df)

        for idx, value in df[column].items():
            if not self._is_valid_value(value):
                null_count += 1
                if self.max_null_fraction == 0.0:
                    results.append(ValidationResult(
                        False, column, idx, value,
                        f"Null value found in '{column}' at row {idx}",
                        self.name,
                    ))

        if self.max_null_fraction > 0.0 and total > 0:
            null_fraction = null_count / total
            if null_fraction > self.max_null_fraction:
                results.append(ValidationResult(
                    False, column, None, null_fraction,
                    f"Null fraction {null_fraction:.2%} exceeds threshold "
                    f"{self.max_null_fraction:.2%} in '{column}'",
                    self.name,
                ))

        return results

    def _is_valid_value(self, value):
        if value is None:
            return False
        if pd.isna(value):
            return False
        if isinstance(value, str) and value.strip().lower() in ("null", "none", ""):
            return False
        return True

    def get_null_counts(self, df):
        counts = {}
        for column in self.columns:
            if column in df.columns:
                null_count = sum(
                    1 for _, v in df[column].items()
                    if not self._is_valid_value(v)
                )
                counts[column] = null_count
        return counts
