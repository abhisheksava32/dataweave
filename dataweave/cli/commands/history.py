"""View execution history command."""

import logging

import click

logger = logging.getLogger(__name__)


def show_history(pipeline_name=None, limit=20):
    try:
        from dataweave.pipeline.history import ExecutionHistory
        history = ExecutionHistory()
        records = history.get_history(
            pipeline_name=pipeline_name, limit=limit
        )
    except Exception as exc:
        click.echo(f"Could not load history: {exc}", err=True)
        return

    if not records:
        click.echo("No execution history found.")
        return

    click.echo(f"Execution History (last {len(records)} runs):")
    click.echo(f"{'Pipeline':25s} {'Status':10s} {'Duration':10s} {'Date':20s}")
    click.echo("-" * 70)

    for record in records:
        name = record.get("pipeline_name", "unknown")[:24]
        status = record.get("status", "?")
        duration = record.get("duration_seconds", 0)
        started = record.get("started_at", "")[:19]
        duration_str = f"{duration:.2f}s" if duration else "N/A"
        click.echo(f"{name:25s} {status:10s} {duration_str:10s} {started:20s}")

    if pipeline_name:
        stats = history.get_stats(pipeline_name)
        if stats:
            click.echo()
            click.echo(f"Stats for '{pipeline_name}':")
            click.echo(f"  Total runs: {stats.get('total_runs', 0)}")
            click.echo(f"  Success rate: {stats.get('success_rate', 0):.1%}")
            click.echo(f"  Avg duration: {stats.get('avg_duration', 0):.2f}s")
