import ast
import copy
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd
import torch


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = json.loads((ROOT / "08_HEDGING/08_main.ipynb").read_text())
namespace = {"np": np, "pd": pd, "torch": torch, "copy": copy,
             "maturity": 21, "EPOCHS": 10, "LEARNING_RATE": 0.003}
for cell in NOTEBOOK["cells"]:
    if cell["cell_type"] != "code":
        continue
    definitions = [node for node in ast.parse("".join(cell["source"])).body
                   if isinstance(node, ast.FunctionDef)]
    exec(compile(ast.Module(body=definitions, type_ignores=[]), "notebook", "exec"), namespace)


class HedgingTests(unittest.TestCase):
    def test_neural_training_is_invariant_to_each_contracts_price_scale(self):
        rng = np.random.default_rng(17)
        spot = np.exp(np.c_[np.zeros(32), rng.normal(0, 0.015, (32, 21)).cumsum(axis=1)])
        variance = rng.uniform(0.01, 0.1, spot.shape)
        premium = np.full(len(spot), 0.025)
        scales = (2.0 ** (np.arange(len(spot)) % 5))[:, None]
        results = []
        for level in (np.ones_like(scales), scales):
            results.append(namespace["train_neural"](
                4, 19, spot * level, variance, premium * level[:, 0],
                spot[::-1] * level, variance[::-1], premium * level[:, 0]))
        for left, right in zip(results[0][0].parameters(), results[1][0].parameters()):
            np.testing.assert_allclose(left.detach().numpy(), right.detach().numpy(), atol=1e-7)
        np.testing.assert_allclose(results[0][1], results[1][1], rtol=1e-6)
        np.testing.assert_allclose(results[0][3], results[1][3], rtol=1e-6)

    def test_error_metrics_include_outliers_and_validate_inputs(self):
        metrics = namespace["error_metrics"](np.array([-0.03, 0.0, 0.04]))
        self.assertAlmostEqual(metrics["normalized_rmse"], np.sqrt(0.0025 / 3))
        self.assertAlmostEqual(metrics["median_absolute_normalized_error"], 0.03)
        self.assertAlmostEqual(metrics["mean_normalized_error"], 0.01 / 3)
        for invalid in (np.array([]), np.array([np.nan]), np.array([np.inf]), np.zeros((2, 2))):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                namespace["error_metrics"](invalid)

    def test_signature_refit_preserves_causality_and_normalized_replication(self):
        rng = np.random.default_rng(23)
        spot = np.exp(np.c_[np.zeros(32), rng.normal(0, 0.02, (32, 21)).cumsum(axis=1)])
        variance = rng.uniform(0.02, 0.08, spot.shape)
        premium = np.full(32, 0.03)
        model = namespace["signature_fit"](spot, variance, premium, 2, 0.001)
        holdings = namespace["signature_holdings"](model, spot, variance)
        changed_spot, changed_variance = spot.copy(), variance.copy()
        changed_spot[:, 11:] *= 1.3
        changed_variance[:, 11:] *= 2
        changed = namespace["signature_holdings"](model, changed_spot, changed_variance)
        np.testing.assert_array_equal(holdings[:, :11], changed[:, :11])
        scaled = namespace["signature_fit"](8 * spot, variance, 8 * premium, 2, 0.001)
        np.testing.assert_allclose(model["coef"], scaled["coef"], atol=1e-12)
        for positions in (holdings, holdings.astype(np.float32)):
            error = namespace["terminal_error"](spot, premium, positions)
            ledger_positions = positions.astype(np.float64)
            cash = premium - ledger_positions[:, 0] * spot[:, 0]
            for n in range(1, 21):
                cash -= (ledger_positions[:, n] - ledger_positions[:, n - 1]) * spot[:, n]
            expected = cash + ledger_positions[:, -1] * spot[:, -1] - np.maximum(spot[:, -1] - 1, 0)
            np.testing.assert_allclose(error, expected, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
