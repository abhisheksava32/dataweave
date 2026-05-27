"""Tests for hash utilities."""

import pytest
import pandas as pd

from dataweave.utils.hash_utils import (
    hash_string, hash_dict, hash_row, hash_dataframe, fingerprint,
)


class TestHashUtils:

    def test_hash_string(self):
        h = hash_string("hello")
        assert isinstance(h, str)
        assert len(h) == 64

    def test_hash_deterministic(self):
        assert hash_string("test") == hash_string("test")

    def test_hash_different(self):
        assert hash_string("a") != hash_string("b")

    def test_hash_dict(self):
        h = hash_dict({"a": 1, "b": 2})
        assert isinstance(h, str)
        assert hash_dict({"b": 2, "a": 1}) == h

    def test_hash_row(self):
        row = {"name": "Alice", "age": 25}
        h = hash_row(row)
        assert isinstance(h, str)

    def test_hash_dataframe(self):
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        h = hash_dataframe(df)
        assert isinstance(h, str)

    def test_fingerprint(self):
        fp = fingerprint("hello")
        assert len(fp) == 12
