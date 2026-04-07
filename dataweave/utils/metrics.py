"""Performance metrics collection."""

import time
import logging
from collections import defaultdict
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects and reports performance metrics."""

    def __init__(self):
        self._timers = defaultdict(list)
        self._counters = defaultdict(int)
        self._gauges = {}

    def record_time(self, name, duration_ms):
        self._timers[name].append(duration_ms)

    def increment(self, name, value=1):
        self._counters[name] += value

    def set_gauge(self, name, value):
        self._gauges[name] = value

    @contextmanager
    def timer(self, name):
        start = time.time()
        try:
            yield
        finally:
            elapsed = (time.time() - start) * 1000
            self.record_time(name, elapsed)

    def get_timer_stats(self, name):
        times = self._timers.get(name, [])
        if not times:
            return {}
        return {
            "count": len(times),
            "total_ms": sum(times),
            "avg_ms": sum(times) / len(times),
            "min_ms": min(times),
            "max_ms": max(times),
        }

    def get_counter(self, name):
        return self._counters.get(name, 0)

    def get_gauge(self, name):
        return self._gauges.get(name)

    def get_all_stats(self):
        stats = {
            "timers": {},
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
        }
        for name in self._timers:
            stats["timers"][name] = self.get_timer_stats(name)
        return stats

    def reset(self):
        self._timers.clear()
        self._counters.clear()
        self._gauges.clear()

    def report(self):
        lines = []
        lines.append("Performance Metrics:")

        if self._timers:
            lines.append("  Timers:")
            for name, stats in sorted(self._timers.items()):
                avg = sum(stats) / len(stats)
                lines.append(f"    {name}: avg={avg:.1f}ms count={len(stats)}")

        if self._counters:
            lines.append("  Counters:")
            for name, value in sorted(self._counters.items()):
                lines.append(f"    {name}: {value}")

        if self._gauges:
            lines.append("  Gauges:")
            for name, value in sorted(self._gauges.items()):
                lines.append(f"    {name}: {value}")

        return "\n".join(lines)


metrics = MetricsCollector()
