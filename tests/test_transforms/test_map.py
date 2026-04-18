"""Tests for map transform."""

import pytest
import pandas as pd

from dataweave.transforms.map import MapTransform


class TestMapTransform:

    def test_add_constant(self, sample_df):
        mt = MapTransform()
        mt.add_constant("country", "India")
        result = mt.execute(sample_df)
        assert "country" in result.columns
        assert all(result["country"] == "India")

    def test_apply_function(self, sample_df):
        mt = MapTransform()
        mt.add_mapping("name_upper", lambda x: x.upper(), ["name"])
        result = mt.execute(sample_df)
        assert result.iloc[0]["name_upper"] == "ALICE"

    def test_computed_column(self, sample_df):
        mt = MapTransform()
        mt.add_computed(
            "tax", lambda sal: sal * 0.3, ["salary"]
        )
        result = mt.execute(sample_df)
        assert "tax" in result.columns
        assert abs(result.iloc[0]["tax"] - 15000.0) < 0.01

    def test_dict_mapping(self, sample_df):
        city_map = {"Mumbai": "MH", "Delhi": "DL", "Chennai": "TN"}
        mt = MapTransform()
        mt.add_mapping("state", city_map, ["city"])
        result = mt.execute(sample_df)
        assert result.iloc[0]["state"] == "MH"

    def test_preserve_original_columns(self, sample_df):
        mt = MapTransform()
        mt.add_constant("new_col", 42)
        result = mt.execute(sample_df)
        assert len(result.columns) == len(sample_df.columns) + 1
        assert "name" in result.columns
