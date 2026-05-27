"""Tests for pipeline templates."""

import pytest
from unittest.mock import MagicMock

from dataweave.pipeline.templates import (
    get_template, list_templates,
    CsvToSqliteTemplate, DataQualityTemplate, TransformPipelineTemplate,
)


class TestPipelineTemplates:

    def test_list_templates(self):
        templates = list_templates()
        assert len(templates) >= 3
        names = [t["name"] for t in templates]
        assert "csv_to_sqlite" in names

    def test_get_template(self):
        t = get_template("csv_to_sqlite")
        assert isinstance(t, CsvToSqliteTemplate)

    def test_get_unknown(self):
        with pytest.raises(ValueError):
            get_template("nonexistent")

    def test_csv_to_sqlite_build(self):
        t = CsvToSqliteTemplate()
        pipeline = t.build(
            csv_path="input.csv",
            db_path="output.db",
            table_name="data",
        )
        assert pipeline.stage_count >= 2

    def test_data_quality_build(self):
        t = DataQualityTemplate()
        source = MagicMock()
        validator = MagicMock()
        pipeline = t.build(source, [validator])
        assert pipeline.stage_count >= 2

    def test_transform_pipeline_build(self):
        t = TransformPipelineTemplate()
        source = MagicMock()
        transform = MagicMock()
        pipeline = t.build(source, [transform])
        assert pipeline.stage_count >= 2
