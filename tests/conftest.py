"""Shared test fixtures and configuration."""

import os
import tempfile
import shutil

import pytest
import pandas as pd


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "age": [25, 30, 35, 28, 32],
        "salary": [50000.0, 60000.0, 75000.0, 55000.0, 65000.0],
        "city": ["Mumbai", "Delhi", "Mumbai", "Chennai", "Delhi"],
    })


@pytest.fixture
def large_df():
    import random
    n = 1000
    return pd.DataFrame({
        "id": range(n),
        "value": [random.uniform(0, 100) for _ in range(n)],
        "category": [random.choice(["A", "B", "C"]) for _ in range(n)],
        "flag": [random.choice([True, False]) for _ in range(n)],
    })


@pytest.fixture
def temp_dir():
    d = tempfile.mkdtemp(prefix="dataweave_test_")
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def csv_file(temp_dir, sample_df):
    path = os.path.join(temp_dir, "test.csv")
    sample_df.to_csv(path, index=False)
    return path


@pytest.fixture
def json_file(temp_dir, sample_df):
    path = os.path.join(temp_dir, "test.json")
    sample_df.to_json(path, orient="records")
    return path


@pytest.fixture
def sqlite_path(temp_dir):
    return os.path.join(temp_dir, "test.db")


@pytest.fixture
def df_with_nulls():
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["Alice", None, "Charlie", "Diana", None],
        "score": [90.5, 85.0, None, 70.0, 95.0],
        "grade": ["A", "B", None, "C", "A"],
    })
