"""Tests for pipeline engine."""

import pytest
import pandas as pd
from unittest.mock import MagicMock

from dataweave.core.engine import PipelineEngine
from dataweave.core.types import StageType, PipelineStatus
from dataweave.core.exceptions import PipelineError


class TestPipelineEngine:

    def test_creation(self):
        engine = PipelineEngine()
        assert engine.status == PipelineStatus.PENDING
        assert engine.stage_count == 0

    def test_add_stage(self):
        engine = PipelineEngine()
        engine.add_stage(StageType.EXTRACT, MagicMock(), name="src")
        assert engine.stage_count == 1

    def test_execute_extract_load(self, sample_df):
        engine = PipelineEngine()
        source = MagicMock()
        source.read.return_value = sample_df
        sink = MagicMock()

        engine.add_stage(StageType.EXTRACT, source, name="read")
        engine.add_stage(StageType.LOAD, sink, name="write")

        data, ctx = engine.execute()
        source.read.assert_called_once()
        sink.write.assert_called_once()
        assert engine.status == PipelineStatus.SUCCESS

    def test_execute_with_transform(self, sample_df):
        engine = PipelineEngine()
        source = MagicMock()
        source.read.return_value = sample_df
        transform = MagicMock()
        transform.execute.return_value = sample_df.head(2)

        engine.add_stage(StageType.EXTRACT, source)
        engine.add_stage(StageType.TRANSFORM, transform)

        data, ctx = engine.execute()
        assert len(data) == 2

    def test_execute_failure(self):
        engine = PipelineEngine()
        source = MagicMock()
        source.read.side_effect = RuntimeError("conn refused")
        engine.add_stage(StageType.EXTRACT, source)

        with pytest.raises(PipelineError):
            engine.execute()
        assert engine.status == PipelineStatus.FAILED

    def test_hooks(self, sample_df):
        engine = PipelineEngine()
        source = MagicMock()
        source.read.return_value = sample_df
        engine.add_stage(StageType.EXTRACT, source)

        hook_calls = []
        engine.add_hook("before_stage", lambda *a: hook_calls.append("before"))
        engine.add_hook("after_stage", lambda *a: hook_calls.append("after"))

        engine.execute()
        assert "before" in hook_calls
        assert "after" in hook_calls

    def test_reset(self):
        engine = PipelineEngine()
        engine.status = PipelineStatus.FAILED
        engine.reset()
        assert engine.status == PipelineStatus.PENDING

    def test_get_stages(self):
        engine = PipelineEngine()
        engine.add_stage(StageType.EXTRACT, MagicMock(), name="src")
        stages = engine.get_stages()
        assert len(stages) == 1
        assert stages[0]["name"] == "src"

    def test_clear_stages(self):
        engine = PipelineEngine()
        engine.add_stage(StageType.EXTRACT, MagicMock())
        engine.clear_stages()
        assert engine.stage_count == 0
