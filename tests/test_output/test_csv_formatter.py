"""Tests for CSV output formatter."""

import os
import pytest
import pandas as pd

from dataweave.output.csv_formatter import CsvFormatter


class TestCsvFormatter:

    def test_format_dataframe(self, sample_df):
        formatter = CsvFormatter()
        output = formatter.format(sample_df)
        assert isinstance(output, str)
        lines = output.strip().split("\n")
        assert len(lines) == 6  # header + 5 rows

    def test_write_to_file(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "output.csv")
        formatter = CsvFormatter(output_path=path)
        formatter.write(sample_df)
        assert os.path.exists(path)

        result = pd.read_csv(path)
        assert len(result) == 5

    def test_custom_delimiter(self, sample_df):
        formatter = CsvFormatter(delimiter=";")
        output = formatter.format(sample_df)
        assert ";" in output

    def test_no_header(self, sample_df):
        formatter = CsvFormatter(include_header=False)
        output = formatter.format(sample_df)
        lines = output.strip().split("\n")
        assert len(lines) == 5
