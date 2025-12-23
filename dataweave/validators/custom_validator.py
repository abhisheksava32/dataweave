"""Custom validation rules."""

import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class CustomValidator(BaseValidator):
    """Applies user-defined validation functions."""

    def __init__(self, name, validate_fn, column=None, row_level=True):
        super().__init__(name, f"Custom validation: {name}")
        self.validate_fn = validate_fn
        self.column = column
        self.row_level = row_level

    def validate(self, df):
        results = []
        try:
            if self.row_level and self.column:
                results = self._validate_column(df)
            elif self.row_level:
                results = self._validate_rows(df)
            else:
                results = self._validate_dataframe(df)
        except Exception as exc:
            results.append(ValidationResult(
                False, self.column, None, None,
                f"Custom validation error: {exc}",
                self.name,
            ))
        return results

    def _validate_column(self, df):
        results = []
        if self.column not in df.columns:
            results.append(ValidationResult(
                False, self.column, None, None,
                f"Column '{self.column}' not found",
                self.name,
            ))
            return results

        for idx, value in df[self.column].items():
            try:
                is_valid = self.validate_fn(value)
                if not is_valid:
                    results.append(ValidationResult(
                        False, self.column, idx, value,
                        f"Custom validation failed for value '{value}'",
                        self.name,
                    ))
            except Exception as exc:
                results.append(ValidationResult(
                    False, self.column, idx, value,
                    f"Validation error: {exc}",
                    self.name,
                ))
        return results

    def _validate_rows(self, df):
        results = []
        for idx, row in df.iterrows():
            try:
                is_valid = self.validate_fn(row)
                if not is_valid:
                    results.append(ValidationResult(
                        False, None, idx, None,
                        "Custom row validation failed",
                        self.name,
                    ))
            except Exception as exc:
                results.append(ValidationResult(
                    False, None, idx, None,
                    f"Row validation error: {exc}",
                    self.name,
                ))
        return results

    def _validate_dataframe(self, df):
        results = []
        try:
            is_valid = self.validate_fn(df)
            if not is_valid:
                results.append(ValidationResult(
                    False, None, None, None,
                    "Custom DataFrame validation failed",
                    self.name,
                ))
        except Exception as exc:
            results.append(ValidationResult(
                False, None, None, None,
                f"DataFrame validation error: {exc}",
                self.name,
            ))
        return results


class CrossFieldValidator(BaseValidator):
    """Validates relationships between columns."""

    def __init__(self, name, columns, validate_fn):
        super().__init__(name, f"Cross-field validation: {name}")
        self.columns = columns
        self.validate_fn = validate_fn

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

        for idx, row in df.iterrows():
            values = {col: row[col] for col in self.columns}
            try:
                is_valid = self.validate_fn(values)
                if not is_valid:
                    results.append(ValidationResult(
                        False, str(self.columns), idx, str(values),
                        "Cross-field validation failed",
                        self.name,
                    ))
            except Exception as exc:
                results.append(ValidationResult(
                    False, str(self.columns), idx, None,
                    f"Cross-field validation error: {exc}",
                    self.name,
                ))
        return results
