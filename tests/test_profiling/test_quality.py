"""Tests for data quality scoring."""

import pytest
import pandas as pd

from dataweave.profiling.quality import DataQualityScorer


class TestDataQualityScorer:

    def test_perfect_data(self):
        df = pd.DataFrame({
            "id": [1, 2, 3],
            "name": ["A", "B", "C"],
        })
        scorer = DataQualityScorer()
        result = scorer.score(df)
        assert result["overall_score"] > 0.8
        assert result["grade"] in ("A", "B")

    def test_data_with_nulls(self):
        df = pd.DataFrame({
            "id": [1, 2, 3],
            "name": [None, None, "C"],
        })
        scorer = DataQualityScorer()
        result = scorer.score(df)
        assert result["dimensions"]["completeness"] < 1.0

    def test_data_with_duplicates(self):
        df = pd.DataFrame({
            "id": [1, 1, 2],
            "name": ["A", "A", "B"],
        })
        scorer = DataQualityScorer()
        result = scorer.score(df)
        assert result["dimensions"]["uniqueness"] < 1.0

    def test_grade_assignment(self):
        scorer = DataQualityScorer()
        assert scorer._grade(0.96) == "A"
        assert scorer._grade(0.86) == "B"
        assert scorer._grade(0.71) == "C"
        assert scorer._grade(0.51) == "D"
        assert scorer._grade(0.30) == "F"
