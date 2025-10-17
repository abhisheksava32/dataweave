"""SQLite database connector."""

import os
import logging

import pandas as pd
from sqlalchemy import create_engine, text, inspect

from dataweave.connectors.base import BaseConnector
from dataweave.core.exceptions import ConnectorError

logger = logging.getLogger(__name__)


class SqliteConnector(BaseConnector):
    """Reads and writes data from SQLite databases."""

    def __init__(self, db_path, table_name=None, echo=False):
        super().__init__(name=os.path.basename(db_path), connector_type="sqlite")
        self.db_path = db_path
        self.table_name = table_name
        self._engine = create_engine(f"sqlite:///{db_path}", echo=echo)

    def read(self, query=None, **kwargs):
        try:
            if query:
                df = pd.read_sql(query, self._engine, **kwargs)
            elif self.table_name:
                df = pd.read_sql_table(self.table_name, self._engine, **kwargs)
            else:
                raise ConnectorError(
                    "Either query or table_name must be specified",
                    connector_type="sqlite",
                )
            self._metadata["row_count"] = len(df)
            self._metadata["columns"] = list(df.columns)
            logger.info("Read %d rows from SQLite", len(df))
            return df
        except ConnectorError:
            raise
        except Exception as exc:
            raise ConnectorError(
                f"Failed to read from SQLite: {exc}", connector_type="sqlite"
            ) from exc

    def write(self, data, if_exists="replace", **kwargs):
        if not self.table_name:
            raise ConnectorError(
                "table_name is required for write operations",
                connector_type="sqlite",
            )
        try:
            data.to_sql(
                self.table_name,
                self._engine,
                if_exists=if_exists,
                index=False,
                **kwargs,
            )
            self._metadata["rows_written"] = len(data)
            logger.info("Wrote %d rows to table '%s'", len(data), self.table_name)
        except Exception as exc:
            raise ConnectorError(
                f"Failed to write to SQLite table '{self.table_name}': {exc}",
                connector_type="sqlite",
            ) from exc

    def execute(self, sql, params=None):
        with self._engine.connect() as conn:
            result = conn.execute(text(sql), params or {})
            conn.commit()
            return result

    def list_tables(self):
        inspector = inspect(self._engine)
        return inspector.get_table_names()

    def get_table_schema(self, table_name=None):
        table = table_name or self.table_name
        inspector = inspect(self._engine)
        columns = inspector.get_columns(table)
        return [
            {"name": col["name"], "type": str(col["type"])}
            for col in columns
        ]

    def table_exists(self, table_name=None):
        table = table_name or self.table_name
        return table in self.list_tables()

    def row_count(self, table_name=None):
        table = table_name or self.table_name
        with self._engine.connect() as conn:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            return result.scalar()

    def validate_connection(self):
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def close(self):
        self._engine.dispose()
