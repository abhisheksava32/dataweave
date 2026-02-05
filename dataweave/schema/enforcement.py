"""Schema enforcement for data validation."""

import logging

import pandas as pd

from dataweave.core.exceptions import SchemaError
from dataweave.schema.types import SchemaDefinition, ColumnSchema
from dataweave.core.types import DataType

logger = logging.getLogger(__name__)


class SchemaEnforcer:
    """Enforces a schema on DataFrame data."""

    def __init__(self, schema, strict=False, coerce=True):
        self.schema = schema
        self.strict = strict
        self.coerce = coerce

    def enforce(self, df):
        errors = []

        for col_name, col_schema in self.schema.columns.items():
            if col_name not in df.columns:
                if not col_schema.nullable:
                    errors.append(f"Required column '{col_name}' is missing")
                continue

        if self.schema.extra_columns == "deny":
            extra = set(df.columns) - set(self.schema.columns.keys())
            if extra:
                if self.strict:
                    errors.append(f"Unexpected columns: {extra}")
                else:
                    df = df.drop(columns=list(extra))

        if errors:
            raise SchemaError(
                f"Schema enforcement failed: {'; '.join(errors)}"
            )

        result = df.copy()
        if self.coerce:
            result = self._coerce_types(result)

        return result

    def _coerce_types(self, df):
        for col_name, col_schema in self.schema.columns.items():
            if col_name not in df.columns:
                if col_schema.default is not None:
                    df[col_name] = col_schema.default
                continue

            target = col_schema.data_type
            try:
                if target == DataType.INTEGER:
                    df[col_name] = pd.to_numeric(df[col_name], errors="coerce").astype("Int64")
                elif target == DataType.FLOAT:
                    df[col_name] = pd.to_numeric(df[col_name], errors="coerce")
                elif target == DataType.STRING:
                    df[col_name] = df[col_name].astype(str).replace("nan", None)
                elif target == DataType.BOOLEAN:
                    df[col_name] = df[col_name].map(
                        lambda x: str(x).strip().lower() in ("true", "1", "yes")
                        if pd.notna(x) else None
                    )
                elif target in (DataType.DATE, DataType.DATETIME):
                    df[col_name] = pd.to_datetime(df[col_name], errors="coerce")
            except Exception as exc:
                logger.warning("Could not coerce column '%s': %s", col_name, exc)

        return df

    def validate(self, df):
        violations = []

        for col_name, col_schema in self.schema.columns.items():
            if col_name not in df.columns:
                if not col_schema.nullable:
                    violations.append({
                        "column": col_name,
                        "issue": "missing_required_column",
                    })
                continue

            if not col_schema.nullable and df[col_name].isna().any():
                null_count = df[col_name].isna().sum()
                violations.append({
                    "column": col_name,
                    "issue": "null_values",
                    "count": int(null_count),
                })

            if col_schema.unique:
                dup_count = df[col_name].duplicated().sum()
                if dup_count > 0:
                    violations.append({
                        "column": col_name,
                        "issue": "duplicate_values",
                        "count": int(dup_count),
                    })

        return violations
