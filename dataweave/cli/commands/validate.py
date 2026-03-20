"""Validate pipeline command."""

import os
import sys
import logging

import yaml
import click

logger = logging.getLogger(__name__)


def validate_pipeline(pipeline_file):
    if not os.path.exists(pipeline_file):
        click.echo(f"Error: File not found: {pipeline_file}", err=True)
        sys.exit(1)

    try:
        with open(pipeline_file, "r") as f:
            spec = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        click.echo(f"Error: Invalid YAML syntax: {exc}", err=True)
        sys.exit(1)

    errors = []
    warnings = []

    if not isinstance(spec, dict):
        errors.append("Pipeline definition must be a YAML mapping")
        _print_results(errors, warnings)
        return

    if "name" not in spec:
        warnings.append("Pipeline has no 'name' field")

    stages = spec.get("stages", [])
    if not stages:
        errors.append("Pipeline has no stages defined")
    else:
        _validate_stages(stages, errors, warnings)

    retry_config = spec.get("retry", {})
    if retry_config:
        _validate_retry(retry_config, errors, warnings)

    _print_results(errors, warnings)

    if errors:
        sys.exit(1)


def _validate_stages(stages, errors, warnings):
    valid_types = {"extract", "transform", "validate", "load"}
    stage_names = set()

    for i, stage in enumerate(stages):
        if not isinstance(stage, dict):
            errors.append(f"Stage {i} is not a valid mapping")
            continue

        name = stage.get("name", f"stage_{i}")
        if name in stage_names:
            errors.append(f"Duplicate stage name: '{name}'")
        stage_names.add(name)

        stage_type = stage.get("type")
        if stage_type not in valid_types:
            errors.append(f"Stage '{name}': invalid type '{stage_type}'")

        if stage_type == "extract" and not stage.get("connector") and not stage.get("component"):
            errors.append(f"Stage '{name}': extract stage needs a connector")

        if stage_type in ("extract", "load"):
            path = stage.get("path")
            if path and not os.path.exists(path) and stage_type == "extract":
                warnings.append(f"Stage '{name}': source path does not exist: {path}")


def _validate_retry(config, errors, warnings):
    max_retries = config.get("max_retries", 3)
    if not isinstance(max_retries, int) or max_retries < 0:
        errors.append("retry.max_retries must be a non-negative integer")

    delay = config.get("delay_seconds", 5)
    if not isinstance(delay, (int, float)) or delay < 0:
        errors.append("retry.delay_seconds must be a non-negative number")


def _print_results(errors, warnings):
    if not errors and not warnings:
        click.echo("Pipeline definition is valid.")
        return

    if warnings:
        click.echo(f"Warnings ({len(warnings)}):")
        for w in warnings:
            click.echo(f"  - {w}")

    if errors:
        click.echo(f"Errors ({len(errors)}):")
        for e in errors:
            click.echo(f"  - {e}")
    else:
        click.echo("Pipeline definition is valid (with warnings).")
