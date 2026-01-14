"""Pipeline scheduling and cron-like execution."""

import time
import threading
import logging
from datetime import datetime, timedelta
from dataweave.core.exceptions import SchedulerError

logger = logging.getLogger(__name__)


class ScheduleEntry:
    """Represents a scheduled pipeline run."""

    def __init__(self, pipeline_def, executor, interval_seconds=None,
                 run_at=None, name=None):
        self.pipeline_def = pipeline_def
        self.executor = executor
        self.interval_seconds = interval_seconds
        self.run_at = run_at
        self.name = name or pipeline_def.name
        self.enabled = True
        self.last_run = None
        self.next_run = None
        self.run_count = 0
        self._calculate_next_run()

    def _calculate_next_run(self):
        now = datetime.utcnow()
        if self.run_at:
            self.next_run = self.run_at
        elif self.interval_seconds:
            if self.last_run:
                self.next_run = self.last_run + timedelta(
                    seconds=self.interval_seconds
                )
            else:
                self.next_run = now
        else:
            self.next_run = now

    def is_due(self):
        if not self.enabled:
            return False
        return datetime.utcnow() >= self.next_run

    def mark_complete(self):
        self.last_run = datetime.utcnow()
        self.run_count += 1
        self._calculate_next_run()

    def to_dict(self):
        return {
            "name": self.name,
            "enabled": self.enabled,
            "interval_seconds": self.interval_seconds,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None,
            "run_count": self.run_count,
        }


class PipelineScheduler:
    """Manages scheduled pipeline executions."""

    def __init__(self):
        self._entries = {}
        self._running = False
        self._thread = None

    def add(self, entry):
        if entry.name in self._entries:
            raise SchedulerError(f"Schedule '{entry.name}' already exists")
        self._entries[entry.name] = entry
        logger.info("Added schedule: %s", entry.name)

    def remove(self, name):
        if name in self._entries:
            del self._entries[name]
            logger.info("Removed schedule: %s", name)

    def get(self, name):
        return self._entries.get(name)

    def list_schedules(self):
        return [e.to_dict() for e in self._entries.values()]

    def run_due(self):
        results = []
        for entry in self._entries.values():
            if entry.is_due():
                try:
                    logger.info("Running scheduled pipeline: %s", entry.name)
                    data, ctx = entry.executor.execute(entry.pipeline_def)
                    entry.mark_complete()
                    results.append({
                        "name": entry.name,
                        "status": "success",
                        "run_id": ctx.run_id,
                    })
                except Exception as exc:
                    entry.mark_complete()
                    results.append({
                        "name": entry.name,
                        "status": "failed",
                        "error": str(exc),
                    })
                    logger.error("Scheduled run failed for %s: %s",
                                 entry.name, exc)
        return results

    def start(self, check_interval=60):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._run_loop, args=(check_interval,), daemon=True
        )
        self._thread.start()
        logger.info("Scheduler started (check every %ds)", check_interval)

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=10)
        logger.info("Scheduler stopped")

    def _run_loop(self, interval):
        while self._running:
            self.run_due()
            time.sleep(interval)

    @property
    def is_running(self):
        return self._running

    @property
    def schedule_count(self):
        return len(self._entries)
