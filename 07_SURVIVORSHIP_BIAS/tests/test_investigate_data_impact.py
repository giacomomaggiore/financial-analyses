import importlib.util
from pathlib import Path
import unittest

import numpy as np
import pandas as pd


SCRIPT = Path(__file__).resolve().parents[1] / "NOTES" / "investigate_data_impact.py"
spec = importlib.util.spec_from_file_location("investigate_data_impact", SCRIPT)
impact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(impact)


class ImpactDiagnosticsTests(unittest.TestCase):
    def test_momentum_and_reversal_use_quintiles_and_deterministic_ties(self):
        scores = pd.Series([0.5, -0.5, 0.5, 0.0, -0.2, 0.1], index=["B", "F", "A", "C", "D", "E"])
        momentum = impact.select_ranked(scores, "momentum")
        reversal = impact.select_ranked(scores, "reversal")
        self.assertEqual(momentum.index[momentum.selected].tolist(), ["A", "B"])
        self.assertEqual(reversal.index[reversal.selected].tolist(), ["F", "D"])
        self.assertEqual(momentum.loc["A", "rank"], 1)

    def test_invalid_or_ambiguous_signals_fail(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            impact.select_ranked(pd.Series([np.nan], index=["A"]), "momentum")
        with self.assertRaisesRegex(ValueError, "unique"):
            impact.select_ranked(pd.Series([0.1, 0.2], index=["A", "A"]), "momentum")
        with self.assertRaisesRegex(ValueError, "Unknown"):
            impact.select_ranked(pd.Series([0.1], index=["A"]), "other")

    def test_period_return_accounts_for_weight_drift(self):
        dates = pd.to_datetime(["2020-01-02", "2020-01-31", "2020-02-03"])
        prices = pd.DataFrame({"A": [100.0, 200.0, 220.0], "B": [100.0, 100.0, 100.0]}, index=dates)
        self.assertAlmostEqual(impact.equal_weight_period(prices, dates[0], dates[0], dates[2]), 0.6)
        self.assertAlmostEqual(impact.equal_weight_period(prices, dates[0], dates[1], dates[2]), 1.6 / 1.5 - 1)
        prices.loc[dates[2], "A"] = np.nan
        with self.assertRaisesRegex(ValueError, "complete"):
            impact.equal_weight_period(prices, dates[0], dates[1], dates[2])


if __name__ == "__main__":
    unittest.main()
