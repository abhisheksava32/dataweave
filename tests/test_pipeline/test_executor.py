"""Tests for pipeline executor."""

import pytest
import pandas as pd
from unittest.mock import MagicMock

from dataweave.pipeline.definition import PipelineDefinition
from dataweave.pipeline.executor import PipelineExecutor
from dataweave.core.types import StageType
from dataweave.core.exceptions import PipelineError


class TestPipelineExecutor:

    def test_simple_execution(self, sample_df):
        source = MagicMock()
        source.read.return_value = sample_df

        sink = MagicMock()

        pipeline = PipelineDefinition("test")
        pipeline.add_extract(source, name="read")
        pipeline.add_load(sink, name="write")

        executor = PipelineExecutor()
        data, ctx = executor.execute(pipeline)

        source.read.assert_called_once()
        sink.write.assert_called_once()
        assert not ctx.has_errors

    def test_execution_with_transform(self, sample_df):
        source = MagicMock()
        source.read.return_value = sample_df

        transform = MagicMock()
        transform.execute.return_value = sample_df.head(3)

        pipeline = PipelineDefinition("test")
        pipeline.add_extract(source, name="read")
        pipeline.add_transform(transform, name="filter")

        executor = PipelineExecutor()
        data, ctx = executor.execute(pipeline)

        assert len(data) == 3

    def test_failed_execution(self):
        source = MagicMock()
        source.read.side_effect = Exception("Connection failed")

        pipeline = PipelineDefinition("test")
        pipeline.add_extract(source, name="read")

        executor = PipelineExecutor()
        with pytest.raises(PipelineError):
            executor.execute(pipeline)

    def test_history_tracking(self, sample_df):
        source = MagicMock()
        source.read.return_value = sample_df

        pipeline = PipelineDefinition("test")
        pipeline.add_extract(source)

        executor = PipelineExecutor()
        executor.execute(pipeline)

        assert len(executor.history) == 1
        assert executor.history[0]["status"] == "success"
