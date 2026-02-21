"""Data quality scoring and reporting."""

import logging
from collections import OrderedDict

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class DataQualityScorer:
    """Calculates data quality scores across multiple dimensions."""

    def __init__(self, weights=None):
        self.weights = weights or {
            "completeness": 0.25,
            "uniqueness": 0.15,
            "consistency": 0.20,
            "accuracy": 0.20,
            "timeliness": 0.10,
            "validity": 0.10,
        }

    def score(self, df, schema=None, reference_date=None):
        scores = OrderedDict()

        scores["completeness"] = self._score_completeness(df)
        scores["uniqueness"] = self._score_uniqueness(df)
        scores["consistency"] = self._score_consistency(df)
        scores["accuracy"] = self._score_accuracy(df, schema)
        scores["timeliness"] = self._score_timeliness(df, reference_date)
        scores["validity"] = self._score_validity(df, schema)

        overall = sum(
            scores[dim] * self.weights.get(dim, 0)
            for dim in scores
        )

        result = {
            "overall_score": round(overall, 4),
            "dimensions": {k: round(v, 4) for k, v in scores.items()},
            "grade": self._grade(overall),
            "row_count": len(df),
            "column_count": len(df.columns),
        }

        logger.info("Quality score for dataset: %.2f (%s)",
                     overall, result["grade"])
        return result

    def _score_completeness(self, df):
        if df.shape[0] == 0 or df.shape[1] == 0:
            return 0.0
        total_cells = df.shape[0] * df.shape[1]
        filled = total_cells - int(df.isna().sum().sum())
        return filled / total_cells

    def _score_uniqueness(self, df):
        if len(df) == 0:
            return 1.0
        dup_rate = df.duplicated().mean()
        return 1.0 - dup_rate

    def _score_consistency(self, df):
        consistency_scores = []
        for col in df.columns:
            series = df[col].dropna()
            if len(series) == 0:
                continue

            n_types = len(set(type(v).__name__ for v in series.head(100)))
            type_score = 1.0 if n_types <= 1 else max(0, 1.0 - (n_types - 1) * 0.2)
            consistency_scores.append(type_score)

        return sum(consistency_scores) / len(consistency_scores) if consistency_scores else 1.0

    def _score_accuracy(self, df, schema=None):
        if schema is None:
            return 0.8

        violations = 0
        total_checks = 0

        for col_name, col_schema in schema.columns.items():
            if col_name not in df.columns:
                continue

            series = df[col_name].dropna()
            total_checks += len(series)

            if col_schema.min_value is not None:
                violations += int((pd.to_numeric(series, errors="coerce") < col_schema.min_value).sum())
            if col_schema.max_value is not None:
                violations += int((pd.to_numeric(series, errors="coerce") > col_schema.max_value).sum())

        if total_checks == 0:
            return 1.0
        return max(0, 1.0 - violations / total_checks)

    def _score_timeliness(self, df, reference_date=None):
        if reference_date is None:
            return 0.8

        datetime_cols = df.select_dtypes(include=["datetime64"]).columns
        if len(datetime_cols) == 0:
            return 0.8

        scores = []
        for col in datetime_cols:
            max_date = df[col].max()
            if pd.notna(max_date):
                age_days = (reference_date - max_date).days
                score = max(0, 1.0 - age_days / 365)
                scores.append(score)

        return sum(scores) / len(scores) if scores else 0.8

    def _score_validity(self, df, schema=None):
        if schema is None:
            return 0.8

        valid_count = 0
        total = 0

        for col_name, col_schema in schema.columns.items():
            if col_name not in df.columns:
                continue

            series = df[col_name].dropna()
            total += len(series)

            if col_schema.allowed_values:
                valid_count += int(series.isin(col_schema.allowed_values).sum())
            else:
                valid_count += len(series)

        if total == 0:
            return 1.0
        return valid_count / total

    def _grade(self, score):
        if score >= 0.95:
            return "A"
        elif score >= 0.85:
            return "B"
        elif score >= 0.70:
            return "C"
        elif score >= 0.50:
            return "D"
        return "F"
