"""JSON output formatter."""

import json
import logging
from datetime import datetime, date

import pandas as pd
import numpy as np

from dataweave.output.base import BaseFormatter

logger = logging.getLogger(__name__)


class JsonFormatter(BaseFormatter):
    """Formats data as JSON output."""

    def __init__(self, output_path=None, orient="records", indent=2,
                 lines=False):
        super().__init__("json", output_path)
        self.orient = orient
        self.indent = indent
        self.lines = lines

    def format(self, data, **kwargs):
        if isinstance(data, pd.DataFrame):
            if self.lines:
                return data.to_json(orient="records", lines=True, default_handler=str)

            records = data.to_dict(orient=self.orient)
            output = json.dumps(records, indent=self.indent, default=self._json_serial)
            self._metadata["row_count"] = len(data)
            return output
        elif isinstance(data, (dict, list)):
            return json.dumps(data, indent=self.indent, default=self._json_serial)
        else:
            raise TypeError(f"Cannot format type {type(data)} as JSON")

    @staticmethod
    def _json_serial(obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if pd.isna(obj):
            return None
        return str(obj)
