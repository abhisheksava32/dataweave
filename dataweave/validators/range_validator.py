"""Range validator for numeric bounds checking."""

import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class RangeValidator(BaseValidator):
    """Validates that numeric values fall within specified bounds."""

    def __init__(self, column, min_value=None, max_value=None,
                 inclusive_min=True, inclusive_max=True):
        super().__init__(f"range_{column}", f"Range check for {column}")
        self.column = column
        self.min_value = min_value
        self.max_value = max_value
        self.inclusive_min = inclusive_min
        self.inclusive_max = inclusive_max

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

            try:
                num_val = float(value)
            except (ValueError, TypeError):
                results.append(ValidationResult(
                    False, self.column, idx, value,
                    f"Cannot convert to numeric: {value}",
                    self.name,
                ))
                continue

            if self.min_value is not None:
                if self.inclusive_min and num_val < self.min_value:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Value {num_val} below minimum {self.min_value}",
                        self.name,
                    ))
                elif not self.inclusive_min and num_val <= self.min_value:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Value {num_val} must be > {self.min_value}",
                        self.name,
                    ))

            if self.max_value is not None:
                if self.inclusive_max and num_val > self.max_value:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Value {num_val} above maximum {self.max_value}",
                        self.name,
                    ))
                elif not self.inclusive_max and num_val >= self.max_value:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Value {num_val} must be < {self.max_value}",
                        self.name,
                    ))

        return results
