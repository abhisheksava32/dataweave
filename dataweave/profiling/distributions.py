"""Distribution analysis for data profiling."""

import logging
import math

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class DistributionAnalyzer:
    """Analyzes the distribution of data in columns."""

    def __init__(self):
        self._results = {}

    def analyze(self, df, columns=None):
        cols = columns or df.select_dtypes(include=[np.number]).columns.tolist()
        results = {}

        for col in cols:
            if col not in df.columns:
                continue
            series = df[col].dropna()
            if len(series) < 3:
                continue

            results[col] = self._analyze_column(series)

        self._results = results
        return results

    def _analyze_column(self, series):
        result = {
            "distribution_type": self._detect_distribution(series),
            "normality": self._test_normality(series),
            "modality": self._detect_modality(series),
        }
        return result

    def _detect_distribution(self, series):
        skew = float(series.skew())
        kurt = float(series.kurtosis())

        if abs(skew) < 0.5 and abs(kurt) < 1.0:
            return "normal"
        elif skew > 1.0:
            return "right_skewed"
        elif skew < -1.0:
            return "left_skewed"
        elif kurt > 3.0:
            return "leptokurtic"
        elif kurt < -1.0:
            return "platykurtic"
        else:
            return "unknown"

    def _test_normality(self, series):
        if len(series) < 8:
            return {"is_normal": False, "confidence": 0.0}

        mean = float(series.mean())
        std = float(series.std())
        if std == 0:
            return {"is_normal": False, "confidence": 0.0}

        normalized = (series - mean) / std
        within_1std = ((normalized.abs() <= 1).sum()) / len(series)
        within_2std = ((normalized.abs() <= 2).sum()) / len(series)

        score = 0.0
        if 0.60 <= within_1std <= 0.76:
            score += 0.5
        if 0.90 <= within_2std <= 0.99:
            score += 0.5

        return {
            "is_normal": score >= 0.7,
            "confidence": round(score, 2),
            "within_1std": round(within_1std, 4),
            "within_2std": round(within_2std, 4),
        }

    def _detect_modality(self, series):
        if len(series) < 10:
            return "insufficient_data"

        try:
            hist, _ = np.histogram(series, bins="auto")
            peaks = 0
            for i in range(1, len(hist) - 1):
                if hist[i] > hist[i-1] and hist[i] > hist[i+1]:
                    peaks += 1

            if peaks <= 1:
                return "unimodal"
            elif peaks == 2:
                return "bimodal"
            else:
                return "multimodal"
        except Exception:
            return "unknown"

    def get_results(self):
        return dict(self._results)
