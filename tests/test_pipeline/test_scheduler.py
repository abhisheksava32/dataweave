"""Tests for pipeline scheduler."""

import pytest
from unittest.mock import MagicMock
from datetime import datetime, timedelta

from dataweave.pipeline.scheduler import PipelineScheduler, ScheduleEntry
from dataweave.pipeline.definition import PipelineDefinition


class TestScheduleEntry:

    def test_create_entry(self):
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=60)
        assert entry.enabled is True
        assert entry.run_count == 0

    def test_is_due(self):
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=0)
        assert entry.is_due() is True

    def test_disabled_not_due(self):
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=0)
        entry.enabled = False
        assert entry.is_due() is False


class TestPipelineScheduler:

    def test_add_schedule(self):
        scheduler = PipelineScheduler()
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=60)
        scheduler.add(entry)
        assert scheduler.schedule_count == 1

    def test_remove_schedule(self):
        scheduler = PipelineScheduler()
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=60)
        scheduler.add(entry)
        scheduler.remove("test")
        assert scheduler.schedule_count == 0

    def test_list_schedules(self):
        scheduler = PipelineScheduler()
        pipeline = PipelineDefinition("test")
        executor = MagicMock()
        entry = ScheduleEntry(pipeline, executor, interval_seconds=60)
        scheduler.add(entry)
        schedules = scheduler.list_schedules()
        assert len(schedules) == 1
        assert schedules[0]["name"] == "test"
