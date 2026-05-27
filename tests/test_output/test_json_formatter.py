"""Tests for JSON output formatter."""

import os
import json
import pytest
import pandas as pd

from dataweave.output.json_formatter import JsonFormatter


class TestJsonFormatter:

    def test_format_dataframe(self, sample_df):
        formatter = JsonFormatter()
        output = formatter.format(sample_df)
        data = json.loads(output)
        assert len(data) == 5

    def test_format_dict(self):
        formatter = JsonFormatter()
        output = formatter.format({"key": "value"})
        data = json.loads(output)
        assert data["key"] == "value"

    def test_write_to_file(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "out.json")
        formatter = JsonFormatter(output_path=path)
        formatter.write(sample_df)
        assert os.path.exists(path)

    def test_lines_format(self, sample_df):
        formatter = JsonFormatter(lines=True)
        output = formatter.format(sample_df)
        lines = output.strip().split("\n")
        assert len(lines) == 5
