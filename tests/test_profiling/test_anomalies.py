"""Tests for anomaly detection."""

import pytest
import pandas as pd
import numpy as np

from dataweave.profiling.anomalies import AnomalyDetector


class TestAnomalyDetector:

    def test_iqr_detection(self):
        values = list(range(100)) + [500]
        df = pd.DataFrame({"val": values})
        detector = AnomalyDetector(method="iqr")
        anomalies = detector.detect(df, columns=["val"])
        assert "val" in anomalies
        assert anomalies["val"]["count"] >= 1

    def test_zscore_detection(self):
        values = [10] * 50 + [100]
        df = pd.DataFrame({"val": values})
        detector = AnomalyDetector(method="zscore", threshold=2.0)
        anomalies = detector.detect(df, columns=["val"])
        assert "val" in anomalies

    def test_no_anomalies(self):
        df = pd.DataFrame({"val": [1, 2, 3, 4, 5]})
        detector = AnomalyDetector(method="iqr")
        anomalies = detector.detect(df, columns=["val"])
        if "val" in anomalies:
            assert anomalies["val"]["count"] == 0

    def test_mad_detection(self):
        values = [10] * 50 + [200]
        df = pd.DataFrame({"val": values})
        detector = AnomalyDetector(method="mad", threshold=3.0)
        anomalies = detector.detect(df, columns=["val"])
        assert "val" in anomalies
