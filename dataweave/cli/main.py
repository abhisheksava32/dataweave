"""CLI entry point for DataWeave."""

import click
import logging

from dataweave import __version__
from dataweave.core.log import setup_logging


@click.group()
@click.version_option(version=__version__, prog_name="dataweave")
@click.option("--log-level", default="INFO",
              type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"]),
              help="Set logging level")
@click.option("--log-file", default=None, help="Log to file")
@click.pass_context
def cli(ctx, log_level, log_file):
    """DataWeave - A data pipeline framework."""
    ctx.ensure_object(dict)
    setup_logging(level=log_level, log_file=log_file)
    ctx.obj["log_level"] = log_level


@cli.command()
@click.argument("pipeline_file")
@click.option("--config", "-c", default=None, help="Config file path")
@click.option("--dry-run", is_flag=True, help="Validate without executing")
@click.pass_context
def run(ctx, pipeline_file, config, dry_run):
    """Run a pipeline from a YAML definition file."""
    from dataweave.cli.commands.run import execute_pipeline
    execute_pipeline(pipeline_file, config=config, dry_run=dry_run)


@cli.command()
@click.argument("pipeline_file")
@click.pass_context
def validate(ctx, pipeline_file):
    """Validate a pipeline definition."""
    from dataweave.cli.commands.validate import validate_pipeline
    validate_pipeline(pipeline_file)


@cli.command()
@click.argument("data_path")
@click.option("--format", "-f", "fmt", default="auto", help="Data format")
@click.option("--rows", "-n", default=10, help="Number of rows to show")
@click.pass_context
def inspect(ctx, data_path, fmt, rows):
    """Inspect a data file."""
    from dataweave.cli.commands.inspect import inspect_data
    inspect_data(data_path, fmt=fmt, rows=rows)


@cli.command()
@click.argument("data_path")
@click.option("--output", "-o", default=None, help="Output report path")
@click.option("--format", "-f", "fmt", default="text", help="Output format")
@click.pass_context
def profile(ctx, data_path, output, fmt):
    """Profile a data file."""
    from dataweave.cli.commands.profile import profile_data
    profile_data(data_path, output=output, fmt=fmt)


@cli.command()
@click.option("--pipeline", "-p", default=None, help="Filter by pipeline name")
@click.option("--limit", "-n", default=20, help="Max records to show")
@click.pass_context
def history(ctx, pipeline, limit):
    """View pipeline execution history."""
    from dataweave.cli.commands.history import show_history
    show_history(pipeline_name=pipeline, limit=limit)


@cli.command("init")
@click.argument("name")
@click.option("--template", "-t", default=None, help="Pipeline template")
@click.pass_context
def init_pipeline(ctx, name, template):
    """Initialize a new pipeline project."""
    from dataweave.cli.commands.init_cmd import init_project
    init_project(name, template=template)


def main_entry():
    cli()


if __name__ == "__main__":
    main_entry()
