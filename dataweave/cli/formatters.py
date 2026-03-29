"""Output formatting utilities for CLI."""

import pandas as pd


def format_table(df, max_col_width=30):
    if df is None or df.empty:
        return "(empty)"

    headers = list(df.columns)
    rows = df.values.tolist()

    col_widths = []
    for i, header in enumerate(headers):
        width = len(str(header))
        for row in rows:
            if i < len(row):
                width = max(width, len(str(row[i])[:max_col_width]))
        col_widths.append(min(width, max_col_width))

    lines = []

    header_line = " | ".join(
        str(h)[:w].ljust(w) for h, w in zip(headers, col_widths)
    )
    lines.append(header_line)
    lines.append("-+-".join("-" * w for w in col_widths))

    for row in rows:
        row_line = " | ".join(
            str(v)[:w].ljust(w) for v, w in zip(row, col_widths)
        )
        lines.append(row_line)

    return "\n".join(lines)


def format_summary(data):
    if isinstance(data, dict):
        lines = []
        max_key_len = max(len(str(k)) for k in data.keys()) if data else 0
        for key, value in data.items():
            lines.append(f"  {str(key).ljust(max_key_len)}: {value}")
        return "\n".join(lines)
    return str(data)


def format_status(status):
    status_icons = {
        "success": "[OK]",
        "failed": "[FAIL]",
        "running": "[..]",
        "pending": "[--]",
        "cancelled": "[XX]",
    }
    return status_icons.get(status, f"[{status}]")


def format_duration(seconds):
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def format_bytes(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.1f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):.1f} GB"
