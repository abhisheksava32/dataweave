"""Regex pattern validator."""

import re
import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class RegexValidator(BaseValidator):
    """Validates that string values match a regex pattern."""

    def __init__(self, column, pattern, invert=False):
        super().__init__(f"regex_{column}", f"Regex validation for {column}")
        self.column = column
        self.pattern = pattern
        self.invert = invert
        self._compiled = re.compile(pattern)

    def validate(self, df):
        results = []
        if self.column not in df.columns:
            results.append(ValidationResult(
                False, self.column, None, None,
                f"Column '{self.column}' does not exist",
                self.name,
            ))
            return results

        for idx, value in df[self.column].items():
            if pd.isna(value):
                continue

            str_val = str(value)
            matches = bool(self._compiled.search(str_val))

            if self.invert:
                matches = not matches

            if not matches:
                results.append(ValidationResult(
                    False, self.column, idx, value,
                    f"Value '{str_val}' does not match pattern '{self.pattern}'",
                    self.name,
                ))

        return results
