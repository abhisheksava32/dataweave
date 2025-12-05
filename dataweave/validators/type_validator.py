"""Type checking validator."""

import logging

import pandas as pd
import numpy as np

from dataweave.validators.base import BaseValidator, ValidationResult
from dataweave.core.types import DataType

logger = logging.getLogger(__name__)


class TypeValidator(BaseValidator):
    """Validates that column values match expected data types."""

    def __init__(self, column, expected_type, allow_null=True):
        super().__init__(f"type_check_{column}", f"Type check for {column}")
        self.column = column
        self.expected_type = (
            expected_type if isinstance(expected_type, DataType)
            else DataType(expected_type)
        )
        self.allow_null = allow_null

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
            if pd.isna(value) or value is None:
                if not self.allow_null:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Null value not allowed in '{self.column}'",
                        self.name,
                    ))
                continue

            if not self._check_type(value):
                results.append(ValidationResult(
                    False, self.column, idx, value,
                    f"Expected {self.expected_type.value}, got {type(value).__name__}",
                    self.name,
                ))

        return results

    def _check_type(self, value):
        if self.expected_type == DataType.STRING:
            return isinstance(value, str)
        elif self.expected_type == DataType.INTEGER:
            return isinstance(value, (int, np.integer))
        elif self.expected_type == DataType.FLOAT:
            return isinstance(value, (int, float, np.integer, np.floating))
        elif self.expected_type == DataType.BOOLEAN:
            return isinstance(value, (bool, np.bool_))
        return True
