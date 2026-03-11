"""Output formatter registration and factory."""

from dataweave.core.registry import formatter_registry
from dataweave.output.csv_formatter import CsvFormatter
from dataweave.output.json_formatter import JsonFormatter
from dataweave.output.sqlite_formatter import SqliteFormatter
from dataweave.output.html_formatter import HtmlFormatter


def register_default_formatters():
    formatter_registry.register("csv", CsvFormatter)
    formatter_registry.register("json", JsonFormatter)
    formatter_registry.register("sqlite", SqliteFormatter)
    formatter_registry.register("html", HtmlFormatter)


def get_formatter(formatter_type, **kwargs):
    return formatter_registry.create(formatter_type, **kwargs)


register_default_formatters()
