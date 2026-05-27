"""Tests for distribution analysis."""

import pytest
import pandas as pd
import numpy as np

from dataweave.profiling.distributions import DistributionAnalyzer


class TestDistributionAnalyzer:

    def test_analyze_normal(self):
        np.random.seed(42)
        df = pd.DataFrame({"val": np.random.normal(0, 1, 1000)})
        analyzer = DistributionAnalyzer()
        results = analyzer.analyze(df)
        assert "val" in results
        assert "distribution_type" in results["val"]

    def test_analyze_skewed(self):
        np.random.seed(42)
        df = pd.DataFrame({"val": np.random.exponential(1, 1000)})
        analyzer = DistributionAnalyzer()
        results = analyzer.analyze(df)
        assert results["val"]["distribution_type"] in ("right_skewed", "unknown", "leptokurtic")

    def test_analyze_insufficient_data(self):
        df = pd.DataFrame({"val": [1, 2]})
        analyzer = DistributionAnalyzer()
        results = analyzer.analyze(df)
        assert "val" not in results

    def test_get_results(self):
        np.random.seed(42)
        df = pd.DataFrame({"val": np.random.normal(0, 1, 100)})
        analyzer = DistributionAnalyzer()
        analyzer.analyze(df)
        results = analyzer.get_results()
        assert isinstance(results, dict)
