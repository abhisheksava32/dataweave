"""Inspect data command."""

import os
import sys
import logging

import click
import pandas as pd

from dataweave.cli.formatters import format_table, format_summary

logger = logging.getLogger(__name__)


def inspect_data(data_path, fmt="auto", rows=10):
    if not os.path.exists(data_path):
        click.echo(f"Error: File not found: {data_path}", err=True)
        sys.exit(1)

    df = _load_data(data_path, fmt)

    click.echo(f"File: {data_path}")
    click.echo(f"Rows: {len(df)}")
    click.echo(f"Columns: {len(df.columns)}")
    click.echo()

    click.echo("Column Info:")
    for col in df.columns:
        dtype = df[col].dtype
        null_count = df[col].isna().sum()
        unique_count = df[col].nunique()
        click.echo(f"  {col:30s} {str(dtype):15s} nulls={null_count:<6d} unique={unique_count}")

    click.echo()
    click.echo(f"First {rows} rows:")
    click.echo(format_table(df.head(rows)))

    null_total = df.isna().sum().sum()
    total_cells = df.shape[0] * df.shape[1]
    completeness = (1 - null_total / total_cells) * 100 if total_cells > 0 else 100
    click.echo(f"Completeness: {completeness:.1f}%")
    click.echo(f"Duplicate rows: {df.duplicated().sum()}")


def _load_data(path, fmt):
    if fmt == "auto":
        ext = os.path.splitext(path)[1].lower()
        fmt = ext.lstrip(".")

    try:
        if fmt in ("csv", "tsv"):
            delimiter = "\t" if fmt == "tsv" else ","
            return pd.read_csv(path, delimiter=delimiter)
        elif fmt == "json":
            return pd.read_json(path)
        elif fmt in ("sqlite", "db"):
            from sqlalchemy import create_engine
            engine = create_engine(f"sqlite:///{path}")
            from sqlalchemy import inspect as sa_inspect
            inspector = sa_inspect(engine)
            tables = inspector.get_table_names()
            if not tables:
                click.echo("No tables found in database", err=True)
                sys.exit(1)
            return pd.read_sql_table(tables[0], engine)
        else:
            return pd.read_csv(path)
    except Exception as exc:
        click.echo(f"Error loading data: {exc}", err=True)
        sys.exit(1)
