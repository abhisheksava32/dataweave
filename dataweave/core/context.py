"""Pipeline execution context."""

import uuid
from datetime import datetime


class ExecutionContext:
    """Tracks state and metadata during pipeline execution."""

    def __init__(self, pipeline_id=None, config=None):
        self.pipeline_id = pipeline_id or "unnamed"
        self.run_id = str(uuid.uuid4())
        self.start_time = datetime.utcnow()
        self.end_time = None
        self.config = config
        self._variables = {}
        self._metadata = {}
        self._stage_results = {}
        self._errors = []
        self._warnings = []

    def set_variable(self, name, value):
        self._variables[name] = value

    def get_variable(self, name, default=None):
        return self._variables.get(name, default)

    def set_metadata(self, key, value):
        self._metadata[key] = value

    def get_metadata(self, key, default=None):
        return self._metadata.get(key, default)

    def record_stage_result(self, stage_name, row_count, duration_ms):
        self._stage_results[stage_name] = {
            "row_count": row_count,
            "duration_ms": duration_ms,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def add_error(self, stage, message, exception=None):
        self._errors.append({
            "stage": stage,
            "message": message,
            "exception": str(exception) if exception else None,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def add_warning(self, stage, message):
        self._warnings.append({
            "stage": stage,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        })

    def finish(self):
        self.end_time = datetime.utcnow()

    @property
    def duration_seconds(self):
        end = self.end_time or datetime.utcnow()
        return (end - self.start_time).total_seconds()

    @property
    def errors(self):
        return list(self._errors)

    @property
    def warnings(self):
        return list(self._warnings)

    @property
    def stage_results(self):
        return dict(self._stage_results)

    @property
    def has_errors(self):
        return len(self._errors) > 0

    def summary(self):
        return {
            "pipeline_id": self.pipeline_id,
            "run_id": self.run_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration_seconds,
            "stages": self._stage_results,
            "error_count": len(self._errors),
            "warning_count": len(self._warnings),
        }

    def __repr__(self):
        return f"ExecutionContext(pipeline={self.pipeline_id}, run={self.run_id[:8]})"
