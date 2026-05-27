"""Tests for event system."""

import pytest
from dataweave.core.events import EventType, Event, EventEmitter


class TestEvent:

    def test_create_event(self):
        ev = Event(EventType.PIPELINE_START, source="test")
        assert ev.event_type == EventType.PIPELINE_START
        assert ev.source == "test"
        assert ev.timestamp is not None

    def test_event_data(self):
        ev = Event(EventType.STAGE_END, data={"rows": 100})
        assert ev.data["rows"] == 100


class TestEventEmitter:

    def test_on_and_emit(self):
        emitter = EventEmitter()
        results = []
        emitter.on(EventType.PIPELINE_START, lambda e: results.append(e))
        emitter.emit(Event(EventType.PIPELINE_START))
        assert len(results) == 1

    def test_multiple_handlers(self):
        emitter = EventEmitter()
        results = []
        emitter.on(EventType.PIPELINE_START, lambda e: results.append("a"))
        emitter.on(EventType.PIPELINE_START, lambda e: results.append("b"))
        emitter.emit(Event(EventType.PIPELINE_START))
        assert results == ["a", "b"]

    def test_off_all(self):
        emitter = EventEmitter()
        results = []
        emitter.on(EventType.PIPELINE_START, lambda e: results.append("x"))
        emitter.off(EventType.PIPELINE_START)
        emitter.emit(Event(EventType.PIPELINE_START))
        assert len(results) == 0

    def test_emit_simple(self):
        emitter = EventEmitter()
        results = []
        emitter.on(EventType.DATA_LOADED, lambda e: results.append(e.data))
        emitter.emit_simple(EventType.DATA_LOADED, source="csv", rows=50)
        assert results[0]["rows"] == 50

    def test_has_listeners(self):
        emitter = EventEmitter()
        assert not emitter.has_listeners(EventType.PIPELINE_START)
        emitter.on(EventType.PIPELINE_START, lambda e: None)
        assert emitter.has_listeners(EventType.PIPELINE_START)

    def test_clear(self):
        emitter = EventEmitter()
        emitter.on(EventType.PIPELINE_START, lambda e: None)
        emitter.clear()
        assert emitter.listener_count == 0

    def test_handler_exception_ignored(self):
        emitter = EventEmitter()
        emitter.on(EventType.PIPELINE_START, lambda e: 1 / 0)
        emitter.emit(Event(EventType.PIPELINE_START))
