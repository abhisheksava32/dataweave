"""Schema-level validation."""

import logging

import pandas as pd

from dataweave.validators.base import BaseValidator, ValidationResult

logger = logging.getLogger(__name__)


class SchemaValidator(BaseValidator):
    """Validates DataFrame structure against a schema definition."""

    def __init__(self, schema):
        super().__init__("schema_validator", "Schema validation")
        self.schema = schema

    def validate(self, df):
        results = []
        expected_columns = self.schema.get("columns", {})

        for col_name, col_spec in expected_columns.items():
            if col_spec.get("required", True) and col_name not in df.columns:
                results.append(ValidationResult(
                    False, col_name, None, None,
                    f"Required column '{col_name}' is missing",
                    self.name,
                ))
                continue

            if col_name not in df.columns:
                continue

            col_type = col_spec.get("type")
            if col_type:
                type_errors = self._validate_column_type(df, col_name, col_type)
                results.extend(type_errors)

            nullable = col_spec.get("nullable", True)
            if not nullable:
                null_errors = self._validate_not_null(df, col_name)
                results.extend(null_errors)

            allowed = col_spec.get("allowed_values")
            if allowed:
                val_errors = self._validate_allowed(df, col_name, allowed)
                results.extend(val_errors)

        extra_policy = self.schema.get("extra_columns", "allow")
        if extra_policy == "deny":
            extra = set(df.columns) - set(expected_columns.keys())
            for col in extra:
                results.append(ValidationResult(
                    False, col, None, None,
                    f"Unexpected column '{col}'",
                    self.name,
                ))

        return results

    def _validate_column_type(self, df, col_name, expected):
        results = []
        dtype = df[col_name].dtype

        type_map = {
            "string": ["object", "string"],
            "integer": ["int64", "int32", "Int64", "Int32"],
            "float": ["float64", "float32"],
            "boolean": ["bool"],
            "datetime": ["datetime64[ns]"],
        }

        allowed_dtypes = type_map.get(expected, [])
        if allowed_dtypes and str(dtype) not in allowed_dtypes:
            results.append(ValidationResult(
                False, col_name, None, str(dtype),
                f"Column '{col_name}' has type '{dtype}', expected '{expected}'",
                self.name,
            ))

        return results

    def _validate_not_null(self, df, col_name):
        results = []
        null_mask = df[col_name].isna()
        for idx in df[null_mask].index:
            results.append(ValidationResult(
                False, col_name, idx, None,
                f"Null value in non-nullable column '{col_name}'",
                self.name,
            ))
        return results

    def _validate_allowed(self, df, col_name, allowed_values):
        results = []
        invalid = df[~df[col_name].isin(allowed_values) & df[col_name].notna()]
        for idx, row in invalid.iterrows():
            results.append(ValidationResult(
                False, col_name, idx, row[col_name],
                f"Value '{row[col_name]}' not in allowed values",
                self.name,
            ))
        return results
