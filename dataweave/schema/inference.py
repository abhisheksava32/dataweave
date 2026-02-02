"""Automatic schema inference from data."""

import re
import logging
from datetime import datetime

import pandas as pd
import numpy as np

from dataweave.core.types import DataType
from dataweave.schema.types import SchemaDefinition, ColumnSchema

logger = logging.getLogger(__name__)


class SchemaInferrer:
    """Infers schema from DataFrame data."""

    def __init__(self, sample_size=1000, date_formats=None):
        self.sample_size = sample_size
        self.date_formats = date_formats or [
            "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y", "%m/%d/%Y",
        ]

    def infer(self, df, name="inferred"):
        schema = SchemaDefinition(name=name)

        sample = df.head(self.sample_size) if len(df) > self.sample_size else df

        for col_name in df.columns:
            col_schema = self._infer_column(sample, col_name)
            schema.add_column(col_schema)

        logger.info("Inferred schema with %d columns from %d rows",
                     len(schema.columns), len(sample))
        return schema

    def _infer_column(self, df, col_name):
        series = df[col_name]
        non_null = series.dropna()

        nullable = series.isna().any()
        unique = non_null.nunique() == len(non_null) if len(non_null) > 0 else False
        data_type = self._detect_type(non_null)

        col = ColumnSchema(
            name=col_name,
            data_type=data_type,
            nullable=nullable,
            unique=unique,
        )

        if data_type in (DataType.INTEGER, DataType.FLOAT) and len(non_null) > 0:
            try:
                numeric = pd.to_numeric(non_null, errors="coerce").dropna()
                if len(numeric) > 0:
                    col.min_value = float(numeric.min())
                    col.max_value = float(numeric.max())
            except (ValueError, TypeError):
                pass

        if data_type == DataType.STRING and len(non_null) > 0:
            n_unique = non_null.nunique()
            if n_unique <= 20 and n_unique < len(non_null) * 0.5:
                col.allowed_values = sorted(non_null.unique().tolist())

        return col

    def _detect_type(self, series):
        if len(series) == 0:
            return DataType.STRING

        dtype = series.dtype

        if pd.api.types.is_bool_dtype(dtype):
            return DataType.BOOLEAN
        if pd.api.types.is_integer_dtype(dtype):
            return DataType.INTEGER
        if pd.api.types.is_float_dtype(dtype):
            return DataType.FLOAT
        if pd.api.types.is_datetime64_any_dtype(dtype):
            return DataType.DATETIME

        if dtype == object:
            sample = series.head(50)
            if self._is_integer_like(sample):
                return DataType.INTEGER
            if self._is_float_like(sample):
                return DataType.FLOAT
            if self._is_boolean_like(sample):
                return DataType.BOOLEAN
            if self._is_date_like(sample):
                return DataType.DATE

        return DataType.STRING

    def _is_integer_like(self, series):
        try:
            for val in series:
                if not re.match(r"^-?\d+$", str(val).strip()):
                    return False
            return True
        except (ValueError, TypeError):
            return False

    def _is_float_like(self, series):
        try:
            for val in series:
                float(val)
            return True
        except (ValueError, TypeError):
            return False

    def _is_boolean_like(self, series):
        bool_values = {"true", "false", "yes", "no", "1", "0", "t", "f", "y", "n"}
        return all(str(v).strip().lower() in bool_values for v in series)

    def _is_date_like(self, series):
        match_count = 0
        for val in series.head(20):
            for fmt in self.date_formats:
                try:
                    datetime.strptime(str(val).strip(), fmt)
                    match_count += 1
                    break
                except (ValueError, TypeError):
                    continue
        return match_count > len(series.head(20)) * 0.8
