"""Tests for pipeline stage."""

import pytest
import pandas as pd
from unittest.mock import MagicMock

from dataweave.pipeline.stage import PipelineStage
from dataweave.core.types import StageType


class TestPipelineStage:

    def test_extract_stage(self, sample_df):
        source = MagicMock()
        source.read.return_value = sample_df
        stage = PipelineStage("src", StageType.EXTRACT, source)
        result = stage.execute()
        assert len(result) == 5

    def test_transform_stage(self, sample_df):
        transform = MagicMock()
        transform.execute.return_value = sample_df.head(2)
        stage = PipelineStage("tf", StageType.TRANSFORM, transform)
        result = stage.execute(sample_df)
        assert len(result) == 2

    def test_disabled_stage(self, sample_df):
        transform = MagicMock()
        stage = PipelineStage("tf", StageType.TRANSFORM, transform)
        stage.disable()
        result = stage.execute(sample_df)
        transform.execute.assert_not_called()
        assert result is sample_df

    def test_enable_stage(self):
        stage = PipelineStage("tf", StageType.TRANSFORM, MagicMock())
        stage.disable()
        stage.enable()
        assert stage.enabled is True

    def test_stats(self, sample_df):
        source = MagicMock()
        source.read.return_value = sample_df
        stage = PipelineStage("src", StageType.EXTRACT, source)
        stage.execute()
        stats = stage.stats
        assert stats["executions"] == 1
        assert stats["name"] == "src"
