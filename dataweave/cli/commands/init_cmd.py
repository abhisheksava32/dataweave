"""Initialize new pipeline command."""

import os
import logging

import click
import yaml

logger = logging.getLogger(__name__)


def init_project(name, template=None):
    project_dir = os.path.join(os.getcwd(), name)

    if os.path.exists(project_dir):
        click.echo(f"Error: Directory '{name}' already exists", err=True)
        return

    os.makedirs(project_dir)
    os.makedirs(os.path.join(project_dir, "data"))
    os.makedirs(os.path.join(project_dir, "output"))

    pipeline_spec = _get_template_spec(name, template)

    pipeline_path = os.path.join(project_dir, "pipeline.yaml")
    with open(pipeline_path, "w") as f:
        yaml.dump(pipeline_spec, f, default_flow_style=False, sort_keys=False)

    config_path = os.path.join(project_dir, "config.yaml")
    config = {
        "batch_size": 10000,
        "max_retries": 3,
        "log_level": "INFO",
        "output_dir": "./output",
    }
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False)

    click.echo(f"Initialized pipeline project '{name}'")
    click.echo(f"  Pipeline: {pipeline_path}")
    click.echo(f"  Config: {config_path}")
    click.echo()
    click.echo(f"Run with: dataweave run {pipeline_path}")


def _get_template_spec(name, template):
    if template == "csv_to_sqlite":
        return {
            "name": name,
            "description": f"CSV to SQLite pipeline for {name}",
            "stages": [
                {
                    "name": "read_csv",
                    "type": "extract",
                    "connector": "csv",
                    "path": "./data/input.csv",
                },
                {
                    "name": "write_db",
                    "type": "load",
                    "connector": "sqlite",
                    "db_path": f"./output/{name}.db",
                    "table_name": name,
                },
            ],
        }

    return {
        "name": name,
        "description": f"Pipeline: {name}",
        "stages": [
            {
                "name": "read_source",
                "type": "extract",
                "connector": "csv",
                "path": "./data/input.csv",
            },
            {
                "name": "write_output",
                "type": "load",
                "connector": "csv",
                "path": "./output/result.csv",
            },
        ],
        "retry": {
            "enabled": False,
            "max_retries": 3,
            "delay_seconds": 5,
        },
    }
