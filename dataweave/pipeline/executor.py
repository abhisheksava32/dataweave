"""Pipeline executor for running pipeline definitions."""

import time
import logging
from datetime import datetime

import pandas as pd

from dataweave.core.types import PipelineStatus, StageType
from dataweave.core.context import ExecutionContext
from dataweave.core.exceptions import PipelineError
from dataweave.pipeline.stage import PipelineStage

logger = logging.getLogger(__name__)


class PipelineExecutor:
    """Executes a pipeline definition."""

    def __init__(self, config=None):
        self.config = config or {}
        self._hooks = {"before_run": [], "after_run": [], "on_error": []}
        self._history = []

    def execute(self, pipeline_def):
        ctx = ExecutionContext(pipeline_id=pipeline_def.name)
        pipeline_def.status = PipelineStatus.RUNNING

        run_record = {
            "pipeline_id": pipeline_def.pipeline_id,
            "pipeline_name": pipeline_def.name,
            "run_id": ctx.run_id,
            "start_time": datetime.utcnow().isoformat(),
            "status": "running",
            "stages_completed": 0,
        }

        self._fire_hooks("before_run", pipeline_def, ctx)

        data = None
        stages_completed = 0

        try:
            for stage_def in pipeline_def.stages:
                stage = PipelineStage(
                    name=stage_def["name"],
                    stage_type=stage_def["type"],
                    component=stage_def["component"],
                )
                data = stage.execute(data)
                stages_completed += 1
                ctx.record_stage_result(
                    stage_def["name"],
                    len(data) if isinstance(data, pd.DataFrame) else 0,
                    stage.avg_time_ms,
                )

            pipeline_def.status = PipelineStatus.SUCCESS
            run_record["status"] = "success"
            logger.info("Pipeline '%s' completed successfully", pipeline_def.name)

        except Exception as exc:
            pipeline_def.status = PipelineStatus.FAILED
            run_record["status"] = "failed"
            run_record["error"] = str(exc)
            ctx.add_error(stage_def.get("name", "unknown"), str(exc), exc)
            self._fire_hooks("on_error", pipeline_def, exc, ctx)
            logger.error("Pipeline '%s' failed: %s", pipeline_def.name, exc)
            raise PipelineError(
                f"Pipeline '{pipeline_def.name}' failed: {exc}"
            ) from exc
        finally:
            ctx.finish()
            run_record["end_time"] = datetime.utcnow().isoformat()
            run_record["stages_completed"] = stages_completed
            run_record["duration_seconds"] = ctx.duration_seconds
            self._history.append(run_record)
            self._fire_hooks("after_run", pipeline_def, data, ctx)

        return data, ctx

    def add_hook(self, event, handler):
        if event in self._hooks:
            self._hooks[event].append(handler)

    def _fire_hooks(self, event, *args):
        for handler in self._hooks.get(event, []):
            try:
                handler(*args)
            except Exception as exc:
                logger.warning("Hook '%s' failed: %s", event, exc)

    @property
    def history(self):
        return list(self._history)

    def clear_history(self):
        self._history.clear()
