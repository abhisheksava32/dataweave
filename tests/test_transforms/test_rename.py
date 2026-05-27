"""Tests for rename transform."""

import pytest
import pandas as pd

from dataweave.transforms.rename import RenameTransform


class TestRenameTransform:

    def test_rename_columns(self, sample_df):
        rt = RenameTransform(rename_map={"name": "full_name"})
        result = rt.execute(sample_df)
        assert "full_name" in result.columns
        assert "name" not in result.columns

    def test_add_prefix(self, sample_df):
        rt = RenameTransform(prefix="col_")
        result = rt.execute(sample_df)
        assert all(c.startswith("col_") for c in result.columns)

    def test_add_suffix(self, sample_df):
        rt = RenameTransform(suffix="_v2")
        result = rt.execute(sample_df)
        assert all(c.endswith("_v2") for c in result.columns)

    def test_case_lower(self):
        df = pd.DataFrame({"Name": [1], "AGE": [2]})
        rt = RenameTransform(case_transform="lower")
        result = rt.execute(df)
        assert "name" in result.columns
        assert "age" in result.columns

    def test_case_upper(self):
        df = pd.DataFrame({"name": [1]})
        rt = RenameTransform(case_transform="upper")
        result = rt.execute(df)
        assert "NAME" in result.columns

    def test_snake_case(self):
        df = pd.DataFrame({"firstName": [1], "LastName": [2]})
        rt = RenameTransform(case_transform="snake")
        result = rt.execute(df)
        assert "first_name" in result.columns
