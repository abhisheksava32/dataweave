"""Tests for SQLite output formatter."""

import os
import pytest
import pandas as pd

from dataweave.output.sqlite_formatter import SqliteFormatter


class TestSqliteFormatter:

    def test_write_and_verify(self, temp_dir, sample_df):
        db_path = os.path.join(temp_dir, "out.db")
        formatter = SqliteFormatter(db_path, "test_data")
        formatter.write(sample_df)

        from sqlalchemy import create_engine
        engine = create_engine(f"sqlite:///{db_path}")
        result = pd.read_sql("SELECT * FROM test_data", engine)
        assert len(result) == 5
        engine.dispose()

    def test_format_list(self):
        formatter = SqliteFormatter("test.db", "t")
        result = formatter.format([{"a": 1}, {"a": 2}])
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2

    def test_metadata(self, temp_dir, sample_df):
        db_path = os.path.join(temp_dir, "meta.db")
        formatter = SqliteFormatter(db_path, "data")
        formatter.write(sample_df)
        meta = formatter.get_metadata()
        assert meta["row_count"] == 5
        formatter.close()
