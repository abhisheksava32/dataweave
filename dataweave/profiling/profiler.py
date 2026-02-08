"""Data profiler for generating dataset statistics."""

import logging
from datetime import datetime

import pandas as pd
import numpy as np

from dataweave.profiling.statistics import ColumnStatistics

logger = logging.getLogger(__name__)


class DataProfiler:
    """Generates comprehensive data profiles."""

    def __init__(self, sample_size=None):
        self.sample_size = sample_size
        self._profiles = {}

    def profile(self, df, name="dataset"):
        if self.sample_size and len(df) > self.sample_size:
            sample = df.sample(n=self.sample_size, random_state=42)
        else:
            sample = df

        profile = {
            "name": name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "sample_size": len(sample),
            "memory_bytes": df.memory_usage(deep=True).sum(),
            "profiled_at": datetime.utcnow().isoformat(),
            "columns": {},
        }

        for col_name in df.columns:
            stats_calc = ColumnStatistics(sample[col_name])
            profile["columns"][col_name] = stats_calc.compute()

        profile["completeness"] = self._calc_completeness(df)
        profile["duplicate_rows"] = int(df.duplicated().sum())
        profile["duplicate_rate"] = df.duplicated().mean()

        self._profiles[name] = profile
        logger.info("Profiled '%s': %d rows, %d columns",
                     name, len(df), len(df.columns))
        return profile

    def _calc_completeness(self, df):
        total_cells = df.shape[0] * df.shape[1]
        if total_cells == 0:
            return 1.0
        null_cells = df.isna().sum().sum()
        return 1.0 - (null_cells / total_cells)

    def get_profile(self, name):
        return self._profiles.get(name)

    def compare_profiles(self, name1, name2):
        p1 = self._profiles.get(name1)
        p2 = self._profiles.get(name2)
        if not p1 or not p2:
            return None

        comparison = {
            "row_count_diff": p2["row_count"] - p1["row_count"],
            "column_diff": set(p2["columns"].keys()) - set(p1["columns"].keys()),
            "completeness_diff": p2["completeness"] - p1["completeness"],
        }

        column_diffs = {}
        common_cols = set(p1["columns"].keys()) & set(p2["columns"].keys())
        for col in common_cols:
            c1 = p1["columns"][col]
            c2 = p2["columns"][col]
            diffs = {}
            if c1.get("null_count") != c2.get("null_count"):
                diffs["null_count"] = (c1.get("null_count"), c2.get("null_count"))
            if c1.get("unique_count") != c2.get("unique_count"):
                diffs["unique_count"] = (c1.get("unique_count"), c2.get("unique_count"))
            if diffs:
                column_diffs[col] = diffs

        comparison["column_diffs"] = column_diffs
        return comparison

    def summary(self, name=None):
        profile = self._profiles.get(name) if name else None
        if not profile and self._profiles:
            profile = list(self._profiles.values())[-1]
        if not profile:
            return {}

        return {
            "name": profile["name"],
            "rows": profile["row_count"],
            "columns": profile["column_count"],
            "completeness": f"{profile['completeness']:.1%}",
            "duplicates": profile["duplicate_rows"],
        }
