"""Tests for CSV connector."""

import os
import pytest
import pandas as pd

from dataweave.connectors.csv_connector import CsvConnector
from dataweave.core.exceptions import ConnectorError


class TestCsvConnector:

    def test_read_basic(self, csv_file):
        connector = CsvConnector(csv_file)
        df = connector.read()
        assert len(df) == 5
        assert "id" in df.columns
        assert "name" in df.columns

    def test_read_nonexistent(self, temp_dir):
        connector = CsvConnector(os.path.join(temp_dir, "missing.csv"))
        with pytest.raises(ConnectorError):
            connector.read()

    def test_write_and_read(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "output.csv")
        connector = CsvConnector(path)
        connector.write(sample_df)
        assert os.path.exists(path)

        result = connector.read()
        assert len(result) == len(sample_df)
        assert list(result.columns) == list(sample_df.columns)

    def test_read_with_delimiter(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "test.tsv")
        sample_df.to_csv(path, sep="\t", index=False)

        connector = CsvConnector(path, delimiter="\t")
        df = connector.read()
        assert len(df) == 5

    def test_read_empty_file(self, temp_dir):
        path = os.path.join(temp_dir, "empty.csv")
        with open(path, "w") as f:
            f.write("")
        connector = CsvConnector(path)
        df = connector.read()
        assert df.empty

    def test_count_rows(self, csv_file):
        connector = CsvConnector(csv_file)
        count = connector.count_rows()
        assert count == 5

    def test_get_columns(self, csv_file):
        connector = CsvConnector(csv_file)
        columns = connector.get_columns()
        assert "id" in columns
        assert "name" in columns
        assert len(columns) == 5

    def test_validate_connection(self, csv_file, temp_dir):
        connector = CsvConnector(csv_file)
        assert connector.validate_connection() is True

        connector2 = CsvConnector(os.path.join(temp_dir, "nope.csv"))
        assert connector2.validate_connection() is False

    def test_metadata_after_read(self, csv_file):
        connector = CsvConnector(csv_file)
        connector.read()
        meta = connector.get_metadata()
        assert meta["row_count"] == 5
        assert "columns" in meta

    def test_read_chunked(self, csv_file):
        connector = CsvConnector(csv_file)
        chunks = list(connector.read_chunked(chunk_size=2))
        assert len(chunks) >= 2
        total_rows = sum(len(c) for c in chunks)
        assert total_rows == 5

    def test_write_creates_directory(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "subdir", "nested", "out.csv")
        connector = CsvConnector(path)
        connector.write(sample_df)
        assert os.path.exists(path)
