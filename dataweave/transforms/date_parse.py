"""Date parsing transform."""

import re
import logging
from datetime import datetime, timezone, timedelta

import pandas as pd

from dataweave.transforms.base import BaseTransform
from dataweave.core.exceptions import TransformError

logger = logging.getLogger(__name__)

_TZ_PATTERN = re.compile(
    r"^(.*?)([+-])(\d{2}):?(\d{2})$"
)


class DateParseTransform(BaseTransform):
    """Parses date strings into datetime objects."""

    def __init__(self, column, output_column=None, formats=None,
                 output_format=None, errors="coerce"):
        super().__init__("date_parse", "Parse date strings")
        self.column = column
        self.output_column = output_column or column
        self.formats = formats or [
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
            "%d/%m/%Y",
            "%m/%d/%Y",
            "%d-%m-%Y",
            "%Y/%m/%d",
            "%d %b %Y",
            "%d %B %Y",
            "%Y-%m-%d %H:%M:%S",
        ]
        self.output_format = output_format
        self.errors = errors

    def execute(self, df):
        if self.column not in df.columns:
            raise TransformError(f"Column '{self.column}' not found")

        try:
            result = df.copy()
            result[self.output_column] = result[self.column].apply(
                self._parse_value
            )

            if self.output_format:
                result[self.output_column] = result[self.output_column].apply(
                    lambda x: x.strftime(self.output_format) if pd.notna(x) and isinstance(x, datetime) else x
                )

            parsed_count = result[self.output_column].notna().sum()
            logger.info("DateParse: parsed %d/%d values in '%s'",
                        parsed_count, len(df), self.column)
            return result
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(
                f"Date parse failed: {exc}", transform_name=self.name
            ) from exc

    def _parse_value(self, value):
        if pd.isna(value):
            return pd.NaT

        value_str = str(value).strip()
        if not value_str:
            return pd.NaT

        tz_parsed = self._try_parse_with_timezone(value_str)
        if tz_parsed is not None:
            return tz_parsed

        for fmt in self.formats:
            try:
                return datetime.strptime(value_str, fmt)
            except (ValueError, TypeError):
                continue

        if self.errors == "coerce":
            return pd.NaT
        elif self.errors == "raise":
            raise TransformError(f"Cannot parse date: '{value_str}'")
        return value

    def _try_parse_with_timezone(self, value_str):
        if value_str.endswith("Z"):
            base = value_str[:-1]
            for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
                try:
                    dt = datetime.strptime(base, fmt)
                    return dt.replace(tzinfo=timezone.utc)
                except (ValueError, TypeError):
                    continue
            return None

        match = _TZ_PATTERN.match(value_str)
        if match:
            base_str = match.group(1)
            sign = match.group(2)
            tz_hours = int(match.group(3))
            tz_minutes = int(match.group(4))

            offset_minutes = tz_hours * 60 + tz_minutes
            if sign == "-":
                offset_minutes = -offset_minutes
            tz = timezone(timedelta(minutes=offset_minutes))

            for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S",
                        "%Y-%m-%dT%H:%M", "%Y-%m-%d"]:
                try:
                    dt = datetime.strptime(base_str, fmt)
                    return dt.replace(tzinfo=tz)
                except (ValueError, TypeError):
                    continue

        return None

    def add_format(self, fmt):
        self.formats.append(fmt)
        return self

    def detect_format(self, series, sample_size=100):
        sample = series.dropna().head(sample_size)
        format_counts = {}
        for val in sample:
            for fmt in self.formats:
                try:
                    datetime.strptime(str(val).strip(), fmt)
                    format_counts[fmt] = format_counts.get(fmt, 0) + 1
                    break
                except (ValueError, TypeError):
                    continue
        if format_counts:
            return max(format_counts, key=format_counts.get)
        return None
