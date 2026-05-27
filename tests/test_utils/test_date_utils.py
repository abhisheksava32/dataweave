"""Tests for date utilities."""

import pytest
from datetime import datetime

from dataweave.utils.date_utils import (
    parse_date, format_date, date_range, days_between,
    is_weekend, start_of_month, end_of_month,
)


class TestDateUtils:

    def test_parse_iso(self):
        dt = parse_date("2024-01-15")
        assert dt.year == 2024
        assert dt.month == 1
        assert dt.day == 15

    def test_parse_slash(self):
        dt = parse_date("15/01/2024")
        assert dt.day == 15

    def test_parse_none(self):
        assert parse_date(None) is None
        assert parse_date("") is None

    def test_parse_invalid(self):
        assert parse_date("not-a-date") is None

    def test_format_date(self):
        dt = datetime(2024, 6, 15)
        assert format_date(dt) == "2024-06-15"
        assert format_date(dt, "%d/%m/%Y") == "15/06/2024"

    def test_date_range(self):
        dates = date_range("2024-01-01", "2024-01-05")
        assert len(dates) == 5

    def test_days_between(self):
        assert days_between("2024-01-01", "2024-01-11") == 10

    def test_is_weekend(self):
        assert is_weekend("2024-01-06") is True
        assert is_weekend("2024-01-08") is False

    def test_start_of_month(self):
        dt = start_of_month("2024-06-15")
        assert dt.day == 1

    def test_end_of_month(self):
        dt = end_of_month("2024-02-15")
        assert dt.day == 29
