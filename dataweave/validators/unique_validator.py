"""Uniqueness validator."""

import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class UniqueValidator(BaseValidator):
    """Validates that values in a column (or combination) are unique."""

    def __init__(self, columns, ignore_null=True):
        if isinstance(columns, str):
            columns = [columns]
        col_str = "+".join(columns)
        super().__init__(f"unique_{col_str}", f"Uniqueness check for {col_str}")
        self.columns = columns
        self.ignore_null = ignore_null

    def validate(self, df):
        results = []
        missing = [c for c in self.columns if c not in df.columns]
        if missing:
            results.append(ValidationResult(
                False, str(self.columns), None, None,
                f"Columns not found: {missing}",
                self.name,
            ))
            return results

        subset = df[self.columns]
        if self.ignore_null:
            subset = subset.dropna()

        duplicated = subset.duplicated(keep=False)
        dup_indices = subset[duplicated].index

        seen = set()
        for idx in dup_indices:
            key = tuple(df.loc[idx, self.columns].values)
            if key in seen:
                results.append(ValidationResult(
                    False, str(self.columns), idx, str(key),
                    f"Duplicate value: {key}",
                    self.name,
                ))
            seen.add(key)

        return results
