"""Profile data command."""

import os
import sys
import logging

import click

from dataweave.cli.commands.inspect import _load_data

logger = logging.getLogger(__name__)


def profile_data(data_path, output=None, fmt="text"):
    if not os.path.exists(data_path):
        click.echo(f"Error: File not found: {data_path}", err=True)
        sys.exit(1)

    df = _load_data(data_path, "auto")

    from dataweave.profiling.profiler import DataProfiler
    profiler = DataProfiler()
    profile = profiler.profile(df, name=os.path.basename(data_path))

    if output:
        _write_profile(profile, output, fmt, df)
    else:
        _print_profile(profile)


def _print_profile(profile):
    click.echo(f"Profile: {profile['name']}")
    click.echo(f"Rows: {profile['row_count']}")
    click.echo(f"Columns: {profile['column_count']}")
    click.echo(f"Completeness: {profile['completeness']:.1%}")
    click.echo(f"Duplicate rows: {profile['duplicate_rows']}")
    click.echo()

    for col_name, col_stats in profile["columns"].items():
        click.echo(f"--- {col_name} ---")
        click.echo(f"  Type: {col_stats.get('dtype', 'unknown')}")
        click.echo(f"  Nulls: {col_stats.get('null_count', 0)} ({col_stats.get('null_rate', 0):.1%})")
        click.echo(f"  Unique: {col_stats.get('unique_count', 0)}")

        if "mean" in col_stats:
            click.echo(f"  Mean: {col_stats['mean']:.4f}")
            click.echo(f"  Std: {col_stats['std']:.4f}")
            click.echo(f"  Min: {col_stats['min']}")
            click.echo(f"  Max: {col_stats['max']}")
            click.echo(f"  Median: {col_stats['median']:.4f}")

        if "top_values" in col_stats:
            click.echo("  Top values:")
            for val, count in list(col_stats["top_values"].items())[:5]:
                click.echo(f"    {val}: {count}")

        click.echo()


def _write_profile(profile, output_path, fmt, df):
    if fmt == "html":
        from dataweave.output.html_formatter import HtmlFormatter
        formatter = HtmlFormatter(output_path=output_path, title="Data Profile")
        formatter.write(df, profile=profile.get("columns"))
    elif fmt == "json":
        import json
        with open(output_path, "w") as f:
            json.dump(profile, f, indent=2, default=str)
    else:
        with open(output_path, "w") as f:
            for col_name, stats in profile["columns"].items():
                f.write(f"{col_name}: {stats}\n")

    click.echo(f"Profile written to {output_path}")
