"""Tests for performance metrics."""

import pytest
from dataweave.utils.metrics import MetricsCollector


class TestMetricsCollector:

    def test_record_time(self):
        mc = MetricsCollector()
        mc.record_time("op1", 100.0)
        mc.record_time("op1", 200.0)
        stats = mc.get_timer_stats("op1")
        assert stats["count"] == 2
        assert stats["avg_ms"] == 150.0

    def test_increment(self):
        mc = MetricsCollector()
        mc.increment("requests")
        mc.increment("requests")
        assert mc.get_counter("requests") == 2

    def test_gauge(self):
        mc = MetricsCollector()
        mc.set_gauge("memory", 512)
        assert mc.get_gauge("memory") == 512

    def test_timer_context(self):
        mc = MetricsCollector()
        with mc.timer("fast_op"):
            x = sum(range(100))
        stats = mc.get_timer_stats("fast_op")
        assert stats["count"] == 1

    def test_get_all_stats(self):
        mc = MetricsCollector()
        mc.record_time("op", 10)
        mc.increment("cnt")
        mc.set_gauge("g", 1)
        all_stats = mc.get_all_stats()
        assert "timers" in all_stats
        assert "counters" in all_stats
        assert "gauges" in all_stats

    def test_reset(self):
        mc = MetricsCollector()
        mc.record_time("op", 10)
        mc.reset()
        assert mc.get_timer_stats("op") == {}

    def test_report(self):
        mc = MetricsCollector()
        mc.record_time("op", 10)
        report = mc.report()
        assert "op" in report
