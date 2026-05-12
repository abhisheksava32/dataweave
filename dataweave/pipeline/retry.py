"""Retry logic for failed pipeline executions."""

import time
import logging

from dataweave.core.types import PipelineStatus
from dataweave.core.exceptions import RetryError, PipelineError
from dataweave.pipeline.executor import PipelineExecutor

logger = logging.getLogger(__name__)


class RetryPolicy:
    """Configures retry behavior for pipeline execution."""

    def __init__(self, max_retries=3, delay_seconds=5,
                 backoff_factor=2.0, retry_on=None):
        self.max_retries = max_retries
        self.delay_seconds = delay_seconds
        self.backoff_factor = backoff_factor
        self.retry_on = retry_on or [PipelineError]

    def should_retry(self, exception, attempt):
        if attempt >= self.max_retries:
            return False
        for exc_type in self.retry_on:
            if isinstance(exception, exc_type):
                return True
        return False

    def get_delay(self, attempt):
        return self.delay_seconds * (self.backoff_factor ** attempt)


class RetryExecutor:
    """Wraps pipeline execution with retry logic."""

    def __init__(self, executor=None, policy=None):
        self.executor = executor or PipelineExecutor()
        self.policy = policy or RetryPolicy()
        self._attempt_history = []

    def execute_with_retry(self, pipeline_def):
        last_error = None

        for attempt in range(self.policy.max_retries + 1):
            attempt_record = {
                "attempt": attempt + 1,
                "started_at": time.time(),
            }

            try:
                if attempt > 0:
                    logger.info(
                        "Retry attempt %d/%d for pipeline '%s'",
                        attempt, self.policy.max_retries, pipeline_def.name,
                    )
                    pipeline_def.status = PipelineStatus.RETRYING
                    self._reset_pipeline_state(pipeline_def)

                result = self.executor.execute(pipeline_def)
                attempt_record["status"] = "success"
                self._attempt_history.append(attempt_record)
                return result

            except Exception as exc:
                last_error = exc
                attempt_record["status"] = "failed"
                attempt_record["error"] = str(exc)
                self._attempt_history.append(attempt_record)

                if not self.policy.should_retry(exc, attempt):
                    break

                delay = self.policy.get_delay(attempt)
                logger.warning(
                    "Pipeline failed (attempt %d), retrying in %.1fs: %s",
                    attempt + 1, delay, exc,
                )
                time.sleep(delay)

        raise RetryError(
            f"Pipeline '{pipeline_def.name}' failed after "
            f"{len(self._attempt_history)} attempts",
            attempts=len(self._attempt_history),
            last_error=last_error,
        )

    def _reset_pipeline_state(self, pipeline_def):
        pipeline_def.status = PipelineStatus.RETRYING
        for stage in pipeline_def.stages:
            component = stage.get("component")
            if component and hasattr(component, "reset"):
                component.reset()

    @property
    def attempt_history(self):
        return list(self._attempt_history)

    def reset(self):
        self._attempt_history.clear()
