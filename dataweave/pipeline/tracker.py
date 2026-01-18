"""Execution tracking for pipeline runs."""

import logging
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class ExecutionTracker:
    """Tracks and stores pipeline execution metrics."""

    def __init__(self):
        self._runs = []
        self._stage_metrics = defaultdict(list)
        self._pipeline_metrics = defaultdict(list)

    def record_run(self, pipeline_name, run_id, status, duration_seconds,
                   stage_results=None, error=None):
        record = {
            "pipeline_name": pipeline_name,
            "run_id": run_id,
            "status": status,
            "duration_seconds": round(duration_seconds, 3),
            "timestamp": datetime.utcnow().isoformat(),
            "stage_results": stage_results or {},
            "error": str(error) if error else None,
        }
        self._runs.append(record)
        self._pipeline_metrics[pipeline_name].append(duration_seconds)

        if stage_results:
            for stage_name, metrics in stage_results.items():
                self._stage_metrics[stage_name].append(metrics)

        logger.debug("Recorded run %s for pipeline '%s': %s",
                      run_id, pipeline_name, status)

    def get_runs(self, pipeline_name=None, limit=50):
        runs = self._runs
        if pipeline_name:
            runs = [r for r in runs if r["pipeline_name"] == pipeline_name]
        return runs[-limit:]

    def get_pipeline_stats(self, pipeline_name):
        times = self._pipeline_metrics.get(pipeline_name, [])
        if not times:
            return {}

        runs = [r for r in self._runs if r["pipeline_name"] == pipeline_name]
        success = sum(1 for r in runs if r["status"] == "success")
        failed = sum(1 for r in runs if r["status"] == "failed")

        return {
            "total_runs": len(runs),
            "success_count": success,
            "failure_count": failed,
            "success_rate": success / len(runs) if runs else 0,
            "avg_duration": sum(times) / len(times),
            "min_duration": min(times),
            "max_duration": max(times),
        }

    def get_stage_stats(self, stage_name):
        metrics = self._stage_metrics.get(stage_name, [])
        if not metrics:
            return {}

        durations = [
            m.get("duration_ms", 0) for m in metrics if isinstance(m, dict)
        ]
        row_counts = [
            m.get("row_count", 0) for m in metrics if isinstance(m, dict)
        ]

        return {
            "executions": len(metrics),
            "avg_duration_ms": sum(durations) / len(durations) if durations else 0,
            "avg_row_count": sum(row_counts) / len(row_counts) if row_counts else 0,
        }

    def get_recent_failures(self, limit=10):
        failures = [r for r in self._runs if r["status"] == "failed"]
        return failures[-limit:]

    def clear(self):
        self._runs.clear()
        self._stage_metrics.clear()
        self._pipeline_metrics.clear()
