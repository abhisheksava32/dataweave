"""Tests for execution context."""

import pytest
from dataweave.core.context import ExecutionContext


class TestExecutionContext:

    def test_creation(self):
        ctx = ExecutionContext(pipeline_id="test_pipe")
        assert ctx.pipeline_id == "test_pipe"
        assert ctx.run_id is not None
        assert ctx.start_time is not None

    def test_variables(self):
        ctx = ExecutionContext()
        ctx.set_variable("key", "value")
        assert ctx.get_variable("key") == "value"
        assert ctx.get_variable("missing", "default") == "default"

    def test_metadata(self):
        ctx = ExecutionContext()
        ctx.set_metadata("source", "csv")
        assert ctx.get_metadata("source") == "csv"

    def test_stage_results(self):
        ctx = ExecutionContext()
        ctx.record_stage_result("extract_0", 100, 50.5)
        results = ctx.stage_results
        assert "extract_0" in results
        assert results["extract_0"]["row_count"] == 100

    def test_errors(self):
        ctx = ExecutionContext()
        assert not ctx.has_errors
        ctx.add_error("stage1", "something broke", ValueError("bad"))
        assert ctx.has_errors
        assert len(ctx.errors) == 1

    def test_warnings(self):
        ctx = ExecutionContext()
        ctx.add_warning("stage1", "slow query")
        assert len(ctx.warnings) == 1

    def test_finish(self):
        ctx = ExecutionContext()
        ctx.finish()
        assert ctx.end_time is not None
        assert ctx.duration_seconds >= 0

    def test_summary(self):
        ctx = ExecutionContext(pipeline_id="test")
        ctx.finish()
        s = ctx.summary()
        assert s["pipeline_id"] == "test"
        assert "run_id" in s
        assert "duration_seconds" in s
