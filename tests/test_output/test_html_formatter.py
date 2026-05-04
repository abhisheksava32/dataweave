"""Tests for HTML output formatter."""

import os
import pytest
import pandas as pd

from dataweave.output.html_formatter import HtmlFormatter


class TestHtmlFormatter:

    def test_format_basic(self, sample_df):
        formatter = HtmlFormatter(title="Test Report")
        output = formatter.format(sample_df)
        assert "<html>" in output
        assert "Test Report" in output

    def test_includes_preview(self, sample_df):
        formatter = HtmlFormatter(include_preview=True)
        output = formatter.format(sample_df)
        assert "Data Preview" in output

    def test_no_preview(self, sample_df):
        formatter = HtmlFormatter(include_preview=False)
        output = formatter.format(sample_df)
        assert "Data Preview" not in output

    def test_write_to_file(self, temp_dir, sample_df):
        path = os.path.join(temp_dir, "report.html")
        formatter = HtmlFormatter(output_path=path)
        formatter.write(sample_df)
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "<html>" in content
