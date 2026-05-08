"""CSV file connector."""

import os
import logging

import pandas as pd

from dataweave.connectors.base import BaseConnector
from dataweave.core.exceptions import ConnectorError

logger = logging.getLogger(__name__)


class CsvConnector(BaseConnector):
    """Reads and writes CSV files."""

    def __init__(self, path, delimiter=",", quotechar='"', encoding="utf-8",
                 has_header=True, dtypes=None, na_values=None):
        super().__init__(name=os.path.basename(path), connector_type="csv")
        self.path = path
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.encoding = encoding
        self.has_header = has_header
        self.dtypes = dtypes
        self.na_values = na_values or ["", "NA", "N/A", "NaN"]

    def read(self, **kwargs):
        if not os.path.exists(self.path):
            raise ConnectorError(
                f"CSV file not found: {self.path}", connector_type="csv"
            )
        try:
            read_encoding = self.encoding
            if read_encoding == "utf-8":
                read_encoding = "utf-8-sig"

            header = 0 if self.has_header else None
            df = pd.read_csv(
                self.path,
                delimiter=self.delimiter,
                quotechar=self.quotechar,
                encoding=read_encoding,
                header=header,
                dtype=self.dtypes,
                na_values=self.na_values,
                **kwargs,
            )
            self._metadata["row_count"] = len(df)
            self._metadata["columns"] = list(df.columns)
            logger.info("Read %d rows from %s", len(df), self.path)
            return df
        except pd.errors.EmptyDataError:
            logger.warning("Empty CSV file: %s", self.path)
            return pd.DataFrame()
        except Exception as exc:
            raise ConnectorError(
                f"Failed to read CSV file {self.path}: {exc}", connector_type="csv"
            ) from exc

    def write(self, data, **kwargs):
        try:
            output_dir = os.path.dirname(self.path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            data.to_csv(
                self.path,
                index=False,
                sep=self.delimiter,
                quotechar=self.quotechar,
                encoding=self.encoding,
                **kwargs,
            )
            self._metadata["rows_written"] = len(data)
            logger.info("Wrote %d rows to %s", len(data), self.path)
        except Exception as exc:
            raise ConnectorError(
                f"Failed to write CSV file {self.path}: {exc}", connector_type="csv"
            ) from exc

    def read_chunked(self, chunk_size=10000):
        try:
            read_encoding = self.encoding
            if read_encoding == "utf-8":
                read_encoding = "utf-8-sig"
            reader = pd.read_csv(
                self.path,
                delimiter=self.delimiter,
                quotechar=self.quotechar,
                encoding=read_encoding,
                header=0 if self.has_header else None,
                chunksize=chunk_size,
                na_values=self.na_values,
            )
            for chunk in reader:
                yield chunk
        except Exception as exc:
            raise ConnectorError(
                f"Failed to read CSV in chunks: {exc}", connector_type="csv"
            ) from exc

    def count_rows(self):
        count = 0
        with open(self.path, "r", encoding=self.encoding) as f:
            for _ in f:
                count += 1
        if self.has_header:
            count -= 1
        return max(0, count)

    def get_columns(self):
        read_encoding = "utf-8-sig" if self.encoding == "utf-8" else self.encoding
        df = pd.read_csv(self.path, nrows=0, delimiter=self.delimiter,
                         encoding=read_encoding)
        return list(df.columns)

    def validate_connection(self):
        return os.path.exists(self.path)
