"""Tests for schema inference."""

import pytest
import pandas as pd

from dataweave.schema.inference import SchemaInferrer
from dataweave.core.types import DataType


class TestSchemaInferrer:

    def test_infer_basic(self, sample_df):
        inferrer = SchemaInferrer()
        schema = inferrer.infer(sample_df)
        assert len(schema.columns) == 5

    def test_detect_integer(self):
        df = pd.DataFrame({"val": [1, 2, 3]})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["val"].data_type == DataType.INTEGER

    def test_detect_float(self):
        df = pd.DataFrame({"val": [1.5, 2.5, 3.5]})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["val"].data_type == DataType.FLOAT

    def test_detect_string(self):
        df = pd.DataFrame({"name": ["Alice", "Bob"]})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["name"].data_type == DataType.STRING

    def test_nullable_detection(self):
        df = pd.DataFrame({"val": [1, None, 3]})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["val"].nullable is True

    def test_unique_detection(self):
        df = pd.DataFrame({"id": [1, 2, 3]})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["id"].unique is True

    def test_allowed_values_detection(self):
        df = pd.DataFrame({"cat": ["A", "B", "A", "B", "A"] * 10})
        inferrer = SchemaInferrer()
        schema = inferrer.infer(df)
        assert schema.columns["cat"].allowed_values is not None
