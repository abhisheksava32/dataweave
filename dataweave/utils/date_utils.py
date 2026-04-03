"""Date and time utilities."""

from datetime import datetime, timedelta, date
import re


DEFAULT_FORMATS = [
    "%Y-%m-%d",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%m-%Y",
    "%Y/%m/%d",
    "%d %b %Y",
    "%d %B %Y",
]


def parse_date(value, formats=None):
    """Parse a date string using multiple formats."""
    if value is None:
        return None

    if isinstance(value, (datetime, date)):
        return value

    value_str = str(value).strip()
    if not value_str:
        return None

    fmts = formats or DEFAULT_FORMATS
    for fmt in fmts:
        try:
            return datetime.strptime(value_str, fmt)
        except (ValueError, TypeError):
            continue

    return None


def format_date(dt, fmt="%Y-%m-%d"):
    """Format a datetime object as a string."""
    if dt is None:
        return ""
    if isinstance(dt, str):
        return dt
    return dt.strftime(fmt)


def date_range(start, end, step_days=1):
    """Generate a list of dates between start and end."""
    if isinstance(start, str):
        start = parse_date(start)
    if isinstance(end, str):
        end = parse_date(end)

    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current += timedelta(days=step_days)
    return dates


def days_between(date1, date2):
    """Calculate the number of days between two dates."""
    if isinstance(date1, str):
        date1 = parse_date(date1)
    if isinstance(date2, str):
        date2 = parse_date(date2)
    if date1 and date2:
        return abs((date2 - date1).days)
    return None


def is_weekend(dt):
    """Check if a date falls on a weekend."""
    if isinstance(dt, str):
        dt = parse_date(dt)
    if dt:
        return dt.weekday() >= 5
    return False


def start_of_month(dt):
    """Get the first day of the month."""
    if isinstance(dt, str):
        dt = parse_date(dt)
    return dt.replace(day=1) if dt else None


def end_of_month(dt):
    """Get the last day of the month."""
    if isinstance(dt, str):
        dt = parse_date(dt)
    if dt is None:
        return None
    if dt.month == 12:
        return dt.replace(day=31)
    next_month = dt.replace(month=dt.month + 1, day=1)
    return next_month - timedelta(days=1)
