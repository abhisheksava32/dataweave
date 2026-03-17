"""Run pipeline command."""

import os
import sys
import logging

import yaml
import click

from dataweave.core.config import PipelineConfig
from dataweave.pipeline.definition import PipelineDefinition
from dataweave.pipeline.executor import PipelineExecutor
from dataweave.pipeline.retry import RetryExecutor, RetryPolicy
from dataweave.connectors.csv_connector import CsvConnector
from dataweave.connectors.json_connector import JsonConnector
from dataweave.connectors.sqlite_connector import SqliteConnector

logger = logging.getLogger(__name__)


def execute_pipeline(pipeline_file, config=None, dry_run=False):
    if not os.path.exists(pipeline_file):
        click.echo(f"Error: Pipeline file not found: {pipeline_file}", err=True)
        sys.exit(1)

    try:
        with open(pipeline_file, "r") as f:
            pipeline_spec = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        click.echo(f"Error: Invalid YAML: {exc}", err=True)
        sys.exit(1)

    pipeline_config = PipelineConfig()
    if config:
        pipeline_config = PipelineConfig(config_file=config)

    pipeline_def = _build_pipeline(pipeline_spec)

    if dry_run:
        click.echo(f"Pipeline: {pipeline_def.name}")
        click.echo(f"Stages: {pipeline_def.stage_count}")
        for stage in pipeline_def.stages:
            click.echo(f"  - {stage['name']} ({stage['type'].value})")
        click.echo("Dry run complete. No data was processed.")
        return

    executor = PipelineExecutor(config=pipeline_config.as_dict())

    retry_config = pipeline_spec.get("retry", {})
    if retry_config.get("enabled", False):
        policy = RetryPolicy(
            max_retries=retry_config.get("max_retries", 3),
            delay_seconds=retry_config.get("delay_seconds", 5),
        )
        retry_executor = RetryExecutor(executor=executor, policy=policy)
        data, ctx = retry_executor.execute_with_retry(pipeline_def)
    else:
        data, ctx = executor.execute(pipeline_def)

    click.echo(f"Pipeline '{pipeline_def.name}' completed successfully")
    click.echo(f"Duration: {ctx.duration_seconds:.2f}s")
    click.echo(f"Stages completed: {len(ctx.stage_results)}")


def _build_pipeline(spec):
    pipeline = PipelineDefinition(
        name=spec.get("name", "unnamed"),
        description=spec.get("description", ""),
    )

    for stage_spec in spec.get("stages", []):
        stage_type_str = stage_spec.get("type", "transform")
        component = _build_component(stage_spec)

        from dataweave.core.types import StageType
        stage_type = StageType(stage_type_str)
        pipeline._add_stage(stage_type, component, stage_spec.get("name"))

    return pipeline


def _build_component(spec):
    component_type = spec.get("component", spec.get("connector", ""))

    if component_type == "csv":
        return CsvConnector(
            path=spec.get("path", ""),
            delimiter=spec.get("delimiter", ","),
        )
    elif component_type == "json":
        return JsonConnector(path=spec.get("path", ""))
    elif component_type == "sqlite":
        return SqliteConnector(
            db_path=spec.get("db_path", ""),
            table_name=spec.get("table_name"),
        )

    raise ValueError(f"Unknown component type: {component_type}")
