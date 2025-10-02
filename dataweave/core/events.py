"""Event system for pipeline lifecycle."""

from enum import Enum
from datetime import datetime


class EventType(Enum):
    PIPELINE_START = "pipeline_start"
    PIPELINE_END = "pipeline_end"
    PIPELINE_ERROR = "pipeline_error"
    STAGE_START = "stage_start"
    STAGE_END = "stage_end"
    STAGE_ERROR = "stage_error"
    DATA_LOADED = "data_loaded"
    DATA_TRANSFORMED = "data_transformed"
    DATA_VALIDATED = "data_validated"
    DATA_WRITTEN = "data_written"
    RETRY_ATTEMPT = "retry_attempt"


class Event:
    """Represents a pipeline event."""

    def __init__(self, event_type, source=None, data=None):
        self.event_type = event_type
        self.source = source
        self.data = data or {}
        self.timestamp = datetime.utcnow()

    def __repr__(self):
        return f"Event({self.event_type.value}, source={self.source})"


class EventEmitter:
    """Manages event subscriptions and dispatching."""

    def __init__(self):
        self._handlers = {}

    def on(self, event_type, handler):
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        return self

    def off(self, event_type, handler=None):
        if handler is None:
            self._handlers.pop(event_type, None)
        elif event_type in self._handlers:
            self._handlers[event_type] = [
                h for h in self._handlers[event_type] if h != handler
            ]

    def emit(self, event):
        handlers = self._handlers.get(event.event_type, [])
        for handler in handlers:
            try:
                handler(event)
            except Exception:
                pass

    def emit_simple(self, event_type, source=None, **data):
        event = Event(event_type, source=source, data=data)
        self.emit(event)

    def has_listeners(self, event_type):
        return bool(self._handlers.get(event_type))

    def clear(self):
        self._handlers.clear()

    @property
    def listener_count(self):
        return sum(len(v) for v in self._handlers.values())
