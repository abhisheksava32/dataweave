"""JSON file connector."""

import os
import json
import logging

import pandas as pd

from dataweave.connectors.base import BaseConnector
from dataweave.core.exceptions import ConnectorError

logger = logging.getLogger(__name__)


class JsonConnector(BaseConnector):
    """Reads and writes JSON files."""

    def __init__(self, path, orient="records", lines=False, encoding="utf-8"):
        super().__init__(name=os.path.basename(path), connector_type="json")
        self.path = path
        self.orient = orient
        self.lines = lines
        self.encoding = encoding

    def read(self, **kwargs):
        if not os.path.exists(self.path):
            raise ConnectorError(
                f"JSON file not found: {self.path}", connector_type="json"
            )
        try:
            df = pd.read_json(
                self.path,
                orient=self.orient,
                lines=self.lines,
                encoding=self.encoding,
                **kwargs,
            )
            self._metadata["row_count"] = len(df)
            self._metadata["columns"] = list(df.columns)
            logger.info("Read %d rows from %s", len(df), self.path)
            return df
        except ValueError as exc:
            raise ConnectorError(
                f"Invalid JSON format in {self.path}: {exc}", connector_type="json"
            ) from exc
        except Exception as exc:
            raise ConnectorError(
                f"Failed to read JSON file {self.path}: {exc}", connector_type="json"
            ) from exc

    def write(self, data, **kwargs):
        try:
            output_dir = os.path.dirname(self.path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            data.to_json(
                self.path,
                orient=self.orient,
                lines=self.lines,
                force_ascii=False,
                **kwargs,
            )
            self._metadata["rows_written"] = len(data)
            logger.info("Wrote %d rows to %s", len(data), self.path)
        except Exception as exc:
            raise ConnectorError(
                f"Failed to write JSON file {self.path}: {exc}", connector_type="json"
            ) from exc

    def read_raw(self):
        with open(self.path, "r", encoding=self.encoding) as f:
            return json.load(f)

    def write_raw(self, data):
        output_dir = os.path.dirname(self.path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        with open(self.path, "w", encoding=self.encoding) as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    def validate_connection(self):
        return os.path.exists(self.path)
