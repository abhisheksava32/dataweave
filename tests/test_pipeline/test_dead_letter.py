"""Tests for dead letter queue."""

import os
import pytest
import pandas as pd

from dataweave.pipeline.dead_letter import DeadLetterQueue


class TestDeadLetterQueue:

    def test_add_record(self):
        dlq = DeadLetterQueue()
        dlq.add({"id": 1}, "parse error", stage_name="transform")
        assert dlq.size == 1

    def test_get_all(self):
        dlq = DeadLetterQueue()
        dlq.add({"id": 1}, "err1")
        dlq.add({"id": 2}, "err2")
        assert len(dlq.get_all()) == 2

    def test_get_by_stage(self):
        dlq = DeadLetterQueue()
        dlq.add({"id": 1}, "err", stage_name="s1")
        dlq.add({"id": 2}, "err", stage_name="s2")
        assert len(dlq.get_by_stage("s1")) == 1

    def test_clear(self):
        dlq = DeadLetterQueue()
        dlq.add({"id": 1}, "err")
        dlq.clear()
        assert dlq.size == 0

    def test_max_size(self):
        dlq = DeadLetterQueue(max_size=3)
        for i in range(5):
            dlq.add({"id": i}, "err")
        assert dlq.size == 3

    def test_flush_to_file(self, temp_dir):
        path = os.path.join(temp_dir, "dlq.json")
        dlq = DeadLetterQueue(storage_path=path)
        dlq.add({"id": 1}, "err")
        count = dlq.flush_to_file()
        assert count == 1
        assert os.path.exists(path)
        assert dlq.size == 0

    def test_to_dataframe(self):
        dlq = DeadLetterQueue()
        dlq.add({"id": 1}, "err")
        df = dlq.to_dataframe()
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1
