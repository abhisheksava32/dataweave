"""Tests for SQLite connector."""

import os
import pytest
import pandas as pd

from dataweave.connectors.sqlite_connector import SqliteConnector
from dataweave.core.exceptions import ConnectorError


class TestSqliteConnector:

    def test_write_and_read(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="test_data")
        connector.write(sample_df)

        result = connector.read()
        assert len(result) == 5
        assert "name" in result.columns

    def test_read_with_query(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="test_data")
        connector.write(sample_df)

        result = connector.read(query="SELECT * FROM test_data WHERE age > 30")
        assert len(result) == 2

    def test_list_tables(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="table1")
        connector.write(sample_df)
        tables = connector.list_tables()
        assert "table1" in tables

    def test_table_exists(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="test_data")
        assert connector.table_exists() is False
        connector.write(sample_df)
        assert connector.table_exists() is True

    def test_row_count(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="test_data")
        connector.write(sample_df)
        assert connector.row_count() == 5

    def test_get_table_schema(self, sqlite_path, sample_df):
        connector = SqliteConnector(sqlite_path, table_name="test_data")
        connector.write(sample_df)
        schema = connector.get_table_schema()
        col_names = [c["name"] for c in schema]
        assert "id" in col_names
        assert "name" in col_names

    def test_validate_connection(self, sqlite_path):
        connector = SqliteConnector(sqlite_path)
        assert connector.validate_connection() is True

    def test_no_table_name_read(self, sqlite_path):
        connector = SqliteConnector(sqlite_path)
        with pytest.raises(ConnectorError):
            connector.read()

    def test_context_manager(self, sqlite_path, sample_df):
        with SqliteConnector(sqlite_path, table_name="ctx_test") as conn:
            conn.write(sample_df)
            result = conn.read()
            assert len(result) == 5
