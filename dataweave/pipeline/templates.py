"""Pre-built pipeline templates for common patterns."""

import logging

from dataweave.pipeline.definition import PipelineDefinition
from dataweave.core.types import StageType

logger = logging.getLogger(__name__)


class PipelineTemplate:
    """Base class for pipeline templates."""

    def __init__(self, name, description=""):
        self.name = name
        self.description = description

    def build(self, **kwargs):
        raise NotImplementedError


class CsvToSqliteTemplate(PipelineTemplate):
    """Template for CSV to SQLite ETL pipelines."""

    def __init__(self):
        super().__init__(
            "csv_to_sqlite",
            "Load CSV data into a SQLite database",
        )

    def build(self, csv_path, db_path, table_name, transforms=None,
              validators=None):
        from dataweave.connectors.csv_connector import CsvConnector
        from dataweave.connectors.sqlite_connector import SqliteConnector

        pipeline = PipelineDefinition(
            name=f"csv_to_sqlite_{table_name}",
            description=f"Load {csv_path} into {table_name}",
        )

        pipeline.add_extract(CsvConnector(csv_path), name="read_csv")

        if transforms:
            for i, transform in enumerate(transforms):
                pipeline.add_transform(transform, name=f"transform_{i}")

        if validators:
            for i, validator in enumerate(validators):
                pipeline.add_validate(validator, name=f"validate_{i}")

        pipeline.add_load(
            SqliteConnector(db_path, table_name=table_name),
            name="write_sqlite",
        )

        return pipeline


class DataQualityTemplate(PipelineTemplate):
    """Template for data quality check pipelines."""

    def __init__(self):
        super().__init__(
            "data_quality",
            "Run data quality checks on a dataset",
        )

    def build(self, source_connector, validators, report_path=None):
        pipeline = PipelineDefinition(
            name="data_quality_check",
            description="Validate data quality",
        )

        pipeline.add_extract(source_connector, name="read_source")

        for i, validator in enumerate(validators):
            pipeline.add_validate(validator, name=f"validate_{i}")

        return pipeline


class TransformPipelineTemplate(PipelineTemplate):
    """Template for multi-step transformation pipelines."""

    def __init__(self):
        super().__init__(
            "transform_pipeline",
            "Apply a chain of transformations to data",
        )

    def build(self, source_connector, transforms, output_connector=None):
        pipeline = PipelineDefinition(
            name="transform_pipeline",
            description="Multi-step data transformation",
        )

        pipeline.add_extract(source_connector, name="read_source")

        for i, transform in enumerate(transforms):
            pipeline.add_transform(transform, name=f"step_{i}")

        if output_connector:
            pipeline.add_load(output_connector, name="write_output")

        return pipeline


TEMPLATES = {
    "csv_to_sqlite": CsvToSqliteTemplate,
    "data_quality": DataQualityTemplate,
    "transform_pipeline": TransformPipelineTemplate,
}


def get_template(name):
    if name not in TEMPLATES:
        available = list(TEMPLATES.keys())
        raise ValueError(f"Unknown template '{name}'. Available: {available}")
    return TEMPLATES[name]()


def list_templates():
    return [
        {"name": name, "description": cls().description}
        for name, cls in TEMPLATES.items()
    ]
