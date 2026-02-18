"""Anomaly detection for data quality."""

import logging

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Detects anomalies in data using statistical methods."""

    def __init__(self, method="iqr", threshold=1.5):
        self.method = method
        self.threshold = threshold

    def detect(self, df, columns=None):
        cols = columns or df.select_dtypes(include=[np.number]).columns.tolist()
        all_anomalies = {}

        for col in cols:
            if col not in df.columns:
                continue

            series = df[col].dropna()
            if len(series) < 4:
                continue

            if self.method == "iqr":
                anomalies = self._detect_iqr(df, col)
            elif self.method == "zscore":
                anomalies = self._detect_zscore(df, col)
            elif self.method == "mad":
                anomalies = self._detect_mad(df, col)
            else:
                anomalies = self._detect_iqr(df, col)

            if anomalies:
                all_anomalies[col] = anomalies

        logger.info("Detected anomalies in %d columns", len(all_anomalies))
        return all_anomalies

    def _detect_iqr(self, df, column):
        series = df[column].dropna()
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1

        lower = q1 - self.threshold * iqr
        upper = q3 + self.threshold * iqr

        mask = (df[column] < lower) | (df[column] > upper)
        anomaly_indices = df[mask & df[column].notna()].index.tolist()

        return {
            "method": "iqr",
            "lower_bound": lower,
            "upper_bound": upper,
            "count": len(anomaly_indices),
            "indices": anomaly_indices[:100],
            "rate": len(anomaly_indices) / len(series) if len(series) > 0 else 0,
        }

    def _detect_zscore(self, df, column):
        series = df[column].dropna()
        mean = float(series.mean())
        std = float(series.std())

        if std == 0:
            return {"method": "zscore", "count": 0, "indices": [], "rate": 0}

        z_scores = ((series - mean) / std).abs()
        anomaly_mask = z_scores > self.threshold
        anomaly_indices = series[anomaly_mask].index.tolist()

        return {
            "method": "zscore",
            "mean": mean,
            "std": std,
            "count": len(anomaly_indices),
            "indices": anomaly_indices[:100],
            "rate": len(anomaly_indices) / len(series) if len(series) > 0 else 0,
        }

    def _detect_mad(self, df, column):
        series = df[column].dropna()
        median = float(series.median())
        mad = float((series - median).abs().median())

        if mad == 0:
            return {"method": "mad", "count": 0, "indices": [], "rate": 0}

        modified_z = 0.6745 * (series - median) / mad
        anomaly_mask = modified_z.abs() > self.threshold
        anomaly_indices = series[anomaly_mask].index.tolist()

        return {
            "method": "mad",
            "median": median,
            "mad": mad,
            "count": len(anomaly_indices),
            "indices": anomaly_indices[:100],
            "rate": len(anomaly_indices) / len(series) if len(series) > 0 else 0,
        }
