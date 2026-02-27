"""CSV output formatter."""

import io
import logging

import pandas as pd

from dataweave.output.base import BaseFormatter

logger = logging.getLogger(__name__)


class CsvFormatter(BaseFormatter):
    """Formats data as CSV output."""

    def __init__(self, output_path=None, delimiter=",", quotechar='"',
                 include_header=True, encoding="utf-8"):
        super().__init__("csv", output_path)
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.include_header = include_header
        self.encoding = encoding

    def format(self, data, **kwargs):
        if isinstance(data, pd.DataFrame):
            output = data.to_csv(
                index=False,
                sep=self.delimiter,
                quotechar=self.quotechar,
                header=self.include_header,
            )
            self._metadata["row_count"] = len(data)
            self._metadata["column_count"] = len(data.columns)
            return output
        elif isinstance(data, list):
            df = pd.DataFrame(data)
            return df.to_csv(index=False, sep=self.delimiter)
        else:
            raise TypeError(f"Cannot format type {type(data)} as CSV")

    def format_to_buffer(self, data):
        content = self.format(data)
        buffer = io.StringIO(content)
        return buffer
