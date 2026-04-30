"""Tests for data lineage tracking."""

import pytest

from dataweave.pipeline.lineage import LineageTracker


class TestLineageTracker:

    def test_add_source(self):
        tracker = LineageTracker()
        node_id = tracker.add_source("customers.csv", "csv")
        assert node_id is not None
        assert tracker.node_count == 1

    def test_add_transform(self):
        tracker = LineageTracker()
        src_id = tracker.add_source("data.csv", "csv")
        tf_id = tracker.add_transform("filter", [src_id])
        assert tracker.node_count == 2
        assert tracker.edge_count == 1

    def test_upstream_downstream(self):
        tracker = LineageTracker()
        src = tracker.add_source("input.csv", "csv")
        tf = tracker.add_transform("filter", [src])
        out = tracker.add_output("output.csv", [tf])

        upstream = tracker.get_upstream(tf)
        assert len(upstream) == 1
        assert upstream[0].name == "input.csv"

        downstream = tracker.get_downstream(tf)
        assert len(downstream) == 1
        assert downstream[0].name == "output.csv"

    def test_column_lineage(self):
        tracker = LineageTracker()
        tracker.track_column("full_name", "first_name", "merge")
        tracker.track_column("full_name", "last_name", "merge")
        lineage = tracker.get_column_lineage("full_name")
        assert len(lineage) == 2

    def test_full_lineage(self):
        tracker = LineageTracker()
        src = tracker.add_source("data.csv", "csv")
        tracker.add_output("result.csv", [src])
        full = tracker.get_full_lineage()
        assert len(full["nodes"]) == 2
        assert len(full["edges"]) == 1

    def test_clear(self):
        tracker = LineageTracker()
        tracker.add_source("data.csv", "csv")
        tracker.clear()
        assert tracker.node_count == 0
