"""Tests for JSON connector."""

import os
import json
import pytest
import pandas as pd

from dataweave.connectors.json_connector import JsonConnector
from dataweave.core.exceptions import ConnectorError


class TestJsonConnector:

    def test_read_basic(self, json_file):
        connector = JsonConnector(json_file)
        df = connector.read()
        assert len(df) == 5
        assert "name" in df.columns

    def test_read_nonexistent(self, temp_dir):
        connector = JsonConnector(os.path.join(temp_dir, "missing.json"))
        with pytest.raises(ConnectorError):
            connector.read()

    def test_write_and_read(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "output.json")
        connector = JsonConnector(path)
        connector.write(sample_df)
        assert os.path.exists(path)

        result = connector.read()
        assert len(result) == len(sample_df)

    def test_read_raw(self, temp_dir):
        path = os.path.join(temp_dir, "raw.json")
        data = {"key": "value", "number": 42}
        with open(path, "w") as f:
            json.dump(data, f)

        connector = JsonConnector(path)
        result = connector.read_raw()
        assert result["key"] == "value"
        assert result["number"] == 42

    def test_write_raw(self, temp_dir):
        path = os.path.join(temp_dir, "out_raw.json")
        connector = JsonConnector(path)
        connector.write_raw({"items": [1, 2, 3]})

        with open(path, "r") as f:
            data = json.load(f)
        assert data["items"] == [1, 2, 3]

    def test_metadata_after_read(self, json_file):
        connector = JsonConnector(json_file)
        connector.read()
        meta = connector.get_metadata()
        assert meta["row_count"] == 5
