"""Dead letter queue for failed records."""

import json
import os
import logging
from datetime import datetime

import pandas as pd

logger = logging.getLogger(__name__)


class DeadLetterQueue:
    """Stores records that failed processing."""

    def __init__(self, storage_path=None, max_size=10000):
        self.storage_path = storage_path
        self.max_size = max_size
        self._queue = []

    def add(self, record, error, stage_name=None, pipeline_name=None):
        entry = {
            "record": record if isinstance(record, dict) else record.to_dict()
                     if hasattr(record, "to_dict") else str(record),
            "error": str(error),
            "stage": stage_name,
            "pipeline": pipeline_name,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._queue.append(entry)

        if len(self._queue) > self.max_size:
            self._queue = self._queue[-self.max_size:]

        logger.debug("Added record to DLQ (size=%d)", len(self._queue))

    def add_dataframe(self, df, error, stage_name=None):
        for _, row in df.iterrows():
            self.add(row, error, stage_name)

    def get_all(self):
        return list(self._queue)

    def get_by_stage(self, stage_name):
        return [e for e in self._queue if e.get("stage") == stage_name]

    def get_by_pipeline(self, pipeline_name):
        return [e for e in self._queue if e.get("pipeline") == pipeline_name]

    @property
    def size(self):
        return len(self._queue)

    def clear(self):
        self._queue.clear()

    def flush_to_file(self, path=None):
        output_path = path or self.storage_path
        if not output_path:
            raise ValueError("No storage path configured for DLQ")

        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, "w") as f:
            json.dump(self._queue, f, indent=2, default=str)

        count = len(self._queue)
        self._queue.clear()
        logger.info("Flushed %d DLQ entries to %s", count, output_path)
        return count

    def load_from_file(self, path=None):
        input_path = path or self.storage_path
        if not input_path or not os.path.exists(input_path):
            return 0

        with open(input_path, "r") as f:
            entries = json.load(f)

        self._queue.extend(entries)
        logger.info("Loaded %d DLQ entries from %s", len(entries), input_path)
        return len(entries)

    def to_dataframe(self):
        if not self._queue:
            return pd.DataFrame()
        return pd.DataFrame(self._queue)

    def __len__(self):
        return len(self._queue)
