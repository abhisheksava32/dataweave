"""Statistical analysis functions for data profiling."""

import math
import logging

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class ColumnStatistics:
    """Computes statistics for a single column."""

    def __init__(self, series):
        self.series = series
        self.name = series.name

    def compute(self):
        stats = {
            "name": self.name,
            "dtype": str(self.series.dtype),
            "count": len(self.series),
            "null_count": int(self.series.isna().sum()),
            "null_rate": float(self.series.isna().mean()),
            "unique_count": int(self.series.nunique()),
        }

        non_null = self.series.dropna()

        if len(non_null) == 0:
            return stats

        if pd.api.types.is_numeric_dtype(self.series):
            stats.update(self._numeric_stats(non_null))
        elif pd.api.types.is_datetime64_any_dtype(self.series):
            stats.update(self._datetime_stats(non_null))
        else:
            stats.update(self._string_stats(non_null))

        return stats

    def _numeric_stats(self, series):
        values = series.values.tolist()
        sorted_values = sorted(values)

        return {
            "mean": float(np.mean(values)),
            "std": float(np.std(values, ddof=1)) if len(values) > 1 else 0.0,
            "min": float(min(values)),
            "max": float(max(values)),
            "median": float(np.median(values)),
            "p25": self._percentile(sorted_values, 25),
            "p75": self._percentile(sorted_values, 75),
            "p5": self._percentile(sorted_values, 5),
            "p95": self._percentile(sorted_values, 95),
            "skewness": float(series.skew()) if len(values) > 2 else 0.0,
            "kurtosis": float(series.kurtosis()) if len(values) > 3 else 0.0,
            "sum": float(sum(values)),
            "zeros": sum(1 for v in values if v == 0),
            "negatives": sum(1 for v in values if v < 0),
        }

    def _percentile(self, sorted_data, p):
        n = len(sorted_data)
        if n == 0:
            return 0.0
        if n == 1:
            return float(sorted_data[0])

        k = (n - 1) * p / 100.0
        f = int(math.floor(k))
        c = min(f + 1, n - 1)
        d = k - f

        if f == c:
            return float(sorted_data[f])

        return float(sorted_data[f]) + d * (float(sorted_data[c]) - float(sorted_data[f]))

    def _datetime_stats(self, series):
        return {
            "min": str(series.min()),
            "max": str(series.max()),
            "range_days": (series.max() - series.min()).days,
        }

    def _string_stats(self, series):
        lengths = series.astype(str).str.len()
        value_counts = series.value_counts()
        top_values = value_counts.head(5).to_dict()

        return {
            "min_length": int(lengths.min()),
            "max_length": int(lengths.max()),
            "avg_length": float(lengths.mean()),
            "top_values": {str(k): int(v) for k, v in top_values.items()},
            "empty_count": int((series.astype(str).str.strip() == "").sum()),
        }


def compute_correlation_matrix(df):
    """Compute correlation matrix for numeric columns."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) < 2:
        return {}

    corr = df[numeric_cols].corr()
    result = {}
    for col1 in corr.columns:
        result[col1] = {}
        for col2 in corr.columns:
            result[col1][col2] = round(float(corr.loc[col1, col2]), 4)

    return result


def compute_histogram(series, bins=20):
    """Compute histogram for a numeric series."""
    non_null = series.dropna()
    if len(non_null) == 0:
        return {"bins": [], "counts": []}

    counts, bin_edges = np.histogram(non_null, bins=bins)
    return {
        "bins": [round(float(b), 4) for b in bin_edges],
        "counts": [int(c) for c in counts],
    }
