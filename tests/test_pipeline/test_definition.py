"""Tests for pipeline definition."""

import pytest

from dataweave.pipeline.definition import PipelineDefinition
from dataweave.core.types import StageType, PipelineStatus


class TestPipelineDefinition:

    def test_create_pipeline(self):
        p = PipelineDefinition("test_pipeline", description="Test")
        assert p.name == "test_pipeline"
        assert p.status == PipelineStatus.PENDING
        assert p.stage_count == 0

    def test_add_stages(self):
        from unittest.mock import MagicMock
        p = PipelineDefinition("test")
        connector = MagicMock()
        transform = MagicMock()

        p.add_extract(connector, name="read")
        p.add_transform(transform, name="process")
        p.add_load(connector, name="write")

        assert p.stage_count == 3

    def test_get_stage(self):
        from unittest.mock import MagicMock
        p = PipelineDefinition("test")
        p.add_extract(MagicMock(), name="source")
        stage = p.get_stage("source")
        assert stage is not None
        assert stage["name"] == "source"

    def test_remove_stage(self):
        from unittest.mock import MagicMock
        p = PipelineDefinition("test")
        p.add_extract(MagicMock(), name="s1")
        p.add_transform(MagicMock(), name="s2")
        p.remove_stage("s1")
        assert p.stage_count == 1

    def test_to_dict(self):
        p = PipelineDefinition("test", version="2.0")
        d = p.to_dict()
        assert d["name"] == "test"
        assert d["version"] == "2.0"

    def test_tags(self):
        p = PipelineDefinition("test")
        p.add_tag("etl").add_tag("daily")
        assert "etl" in p.get_tags()
        assert len(p.get_tags()) == 2
