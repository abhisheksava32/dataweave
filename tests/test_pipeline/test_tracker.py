"""Tests for execution tracker."""

import pytest
from dataweave.pipeline.tracker import ExecutionTracker


class TestExecutionTracker:

    def test_record_run(self):
        tracker = ExecutionTracker()
        tracker.record_run("pipe1", "run-1", "success", 1.5)
        runs = tracker.get_runs()
        assert len(runs) == 1

    def test_get_runs_filtered(self):
        tracker = ExecutionTracker()
        tracker.record_run("pipe1", "r1", "success", 1.0)
        tracker.record_run("pipe2", "r2", "failed", 2.0)
        runs = tracker.get_runs(pipeline_name="pipe1")
        assert len(runs) == 1

    def test_pipeline_stats(self):
        tracker = ExecutionTracker()
        tracker.record_run("p1", "r1", "success", 1.0)
        tracker.record_run("p1", "r2", "success", 2.0)
        tracker.record_run("p1", "r3", "failed", 0.5)
        stats = tracker.get_pipeline_stats("p1")
        assert stats["total_runs"] == 3
        assert stats["success_count"] == 2
        assert stats["failure_count"] == 1

    def test_recent_failures(self):
        tracker = ExecutionTracker()
        tracker.record_run("p1", "r1", "success", 1.0)
        tracker.record_run("p1", "r2", "failed", 0.5, error="bad data")
        failures = tracker.get_recent_failures()
        assert len(failures) == 1

    def test_clear(self):
        tracker = ExecutionTracker()
        tracker.record_run("p1", "r1", "success", 1.0)
        tracker.clear()
        assert len(tracker.get_runs()) == 0
