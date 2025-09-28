"""Core pipeline execution engine."""

import time
import logging
from datetime import datetime

import pandas as pd

from dataweave.core.types import StageType, PipelineStatus
from dataweave.core.context import ExecutionContext
from dataweave.core.config import PipelineConfig
from dataweave.core.exceptions import PipelineError, TransformError, ValidationError

logger = logging.getLogger(__name__)


class PipelineEngine:
    """Orchestrates pipeline execution across stages."""

    def __init__(self, config=None):
        self.config = config or PipelineConfig()
        self._stages = []
        self._hooks = {"before_stage": [], "after_stage": [], "on_error": []}
        self.status = PipelineStatus.PENDING
        self._current_context = None

    def add_stage(self, stage_type, component, name=None):
        stage = {
            "type": stage_type,
            "component": component,
            "name": name or f"{stage_type.value}_{len(self._stages)}",
        }
        self._stages.append(stage)
        return self

    def add_hook(self, event, handler):
        if event in self._hooks:
            self._hooks[event].append(handler)

    def execute(self, initial_data=None):
        ctx = ExecutionContext(config=self.config)
        self._current_context = ctx
        self.status = PipelineStatus.RUNNING
        data = initial_data

        logger.info("Pipeline execution started: run_id=%s", ctx.run_id)

        try:
            for stage in self._stages:
                data = self._execute_stage(stage, data, ctx)
            self.status = PipelineStatus.SUCCESS
            logger.info("Pipeline completed successfully in %.2fs", ctx.duration_seconds)
        except Exception as exc:
            self.status = PipelineStatus.FAILED
            ctx.add_error(stage.get("name", "unknown"), str(exc), exc)
            self._fire_hooks("on_error", stage, exc, ctx)
            logger.error("Pipeline failed: %s", exc)
            raise PipelineError(f"Pipeline failed at stage '{stage.get('name')}': {exc}") from exc
        finally:
            ctx.finish()
            self._current_context = None

        return data, ctx

    def _execute_stage(self, stage, data, ctx):
        stage_name = stage["name"]
        stage_type = stage["type"]
        component = stage["component"]

        self._fire_hooks("before_stage", stage, data, ctx)
        logger.debug("Executing stage: %s (%s)", stage_name, stage_type.value)

        start = time.time()
        try:
            if stage_type == StageType.EXTRACT:
                result = component.read()
            elif stage_type == StageType.TRANSFORM:
                result = component.execute(data)
            elif stage_type == StageType.VALIDATE:
                violations = component.validate(data)
                if violations:
                    raise ValidationError(
                        f"Validation failed with {len(violations)} violations",
                        violations=violations,
                    )
                result = data
            elif stage_type == StageType.LOAD:
                component.write(data)
                result = data
            else:
                raise PipelineError(f"Unknown stage type: {stage_type}")
        except (PipelineError, TransformError, ValidationError):
            raise
        except Exception as exc:
            raise TransformError(
                f"Stage '{stage_name}' failed: {exc}", transform_name=stage_name
            ) from exc

        elapsed = (time.time() - start) * 1000
        row_count = len(result) if isinstance(result, pd.DataFrame) else 0
        ctx.record_stage_result(stage_name, row_count, round(elapsed, 2))

        self._fire_hooks("after_stage", stage, result, ctx)
        logger.debug("Stage %s completed: %d rows in %.1fms", stage_name, row_count, elapsed)

        return result

    def _fire_hooks(self, event, *args):
        for handler in self._hooks.get(event, []):
            try:
                handler(*args)
            except Exception as exc:
                logger.warning("Hook %s failed: %s", event, exc)

    def reset(self):
        self.status = PipelineStatus.PENDING
        self._current_context = None

    @property
    def context(self):
        return self._current_context

    @property
    def stage_count(self):
        return len(self._stages)

    def get_stages(self):
        return [
            {"name": s["name"], "type": s["type"].value}
            for s in self._stages
        ]

    def clear_stages(self):
        self._stages.clear()

    def __repr__(self):
        return f"PipelineEngine(stages={len(self._stages)}, status={self.status.value})"
