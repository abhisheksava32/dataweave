"""SQLite output formatter."""

import logging

import pandas as pd
from sqlalchemy import create_engine

from dataweave.output.base import BaseFormatter

logger = logging.getLogger(__name__)


class SqliteFormatter(BaseFormatter):
    """Writes data to SQLite tables."""

    def __init__(self, db_path, table_name, if_exists="replace"):
        super().__init__("sqlite", db_path)
        self.db_path = db_path
        self.table_name = table_name
        self.if_exists = if_exists
        self._engine = None

    def _get_engine(self):
        if self._engine is None:
            self._engine = create_engine(f"sqlite:///{self.db_path}")
        return self._engine

    def format(self, data, **kwargs):
        if isinstance(data, pd.DataFrame):
            return data
        elif isinstance(data, list):
            return pd.DataFrame(data)
        else:
            raise TypeError(f"Cannot format type {type(data)} for SQLite")

    def write(self, data, path=None, **kwargs):
        df = self.format(data)
        engine = self._get_engine()
        df.to_sql(
            self.table_name,
            engine,
            if_exists=self.if_exists,
            index=False,
        )
        self._metadata["row_count"] = len(df)
        self._metadata["table_name"] = self.table_name
        self._metadata["db_path"] = self.db_path
        logger.info("Wrote %d rows to SQLite table '%s'", len(df), self.table_name)
        return self.db_path

    def close(self):
        if self._engine:
            self._engine.dispose()
            self._engine = None
