"""Pipeline stage abstraction."""

import time
import logging
from dataweave.core.types import StageType

logger = logging.getLogger(__name__)


class PipelineStage:
    """Wraps a component with execution metadata."""

    def __init__(self, name, stage_type, component, config=None):
        self.name = name
        self.stage_type = stage_type
        self.component = component
        self.config = config or {}
        self.enabled = True
        self._execution_count = 0
        self._total_time_ms = 0
        self._last_row_count = 0

    def execute(self, data=None):
        if not self.enabled:
            logger.info("Stage '%s' is disabled, skipping", self.name)
            return data

        start = time.time()
        try:
            if self.stage_type == StageType.EXTRACT:
                result = self.component.read()
            elif self.stage_type == StageType.TRANSFORM:
                result = self.component.execute(data)
            elif self.stage_type == StageType.VALIDATE:
                violations = self.component.validate(data)
                if violations:
                    from dataweave.core.exceptions import ValidationError
                    raise ValidationError(
                        f"Validation failed: {len(violations)} violations",
                        violations=violations,
                    )
                result = data
            elif self.stage_type == StageType.LOAD:
                self.component.write(data)
                result = data
            else:
                raise ValueError(f"Unknown stage type: {self.stage_type}")

            elapsed = (time.time() - start) * 1000
            self._execution_count += 1
            self._total_time_ms += elapsed

            import pandas as pd
            if isinstance(result, pd.DataFrame):
                self._last_row_count = len(result)

            logger.debug("Stage '%s' completed in %.1fms", self.name, elapsed)
            return result
        except Exception:
            elapsed = (time.time() - start) * 1000
            self._total_time_ms += elapsed
            raise

    def disable(self):
        self.enabled = False
        return self

    def enable(self):
        self.enabled = True
        return self

    @property
    def avg_time_ms(self):
        if self._execution_count == 0:
            return 0
        return self._total_time_ms / self._execution_count

    @property
    def stats(self):
        return {
            "name": self.name,
            "type": self.stage_type.value,
            "executions": self._execution_count,
            "total_time_ms": round(self._total_time_ms, 2),
            "avg_time_ms": round(self.avg_time_ms, 2),
            "last_row_count": self._last_row_count,
            "enabled": self.enabled,
        }

    def __repr__(self):
        return f"PipelineStage(name={self.name}, type={self.stage_type.value})"
