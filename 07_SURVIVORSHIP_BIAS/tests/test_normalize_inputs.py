import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import numpy as np
import pandas as pd


NOTES = Path(__file__).resolve().parents[1] / "NOTES"
sys.path.insert(0, str(NOTES))
spec = importlib.util.spec_from_file_location("normalize_inputs", NOTES / "normalize_inputs.py")
normalizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalizer)


class NormalizationTests(unittest.TestCase):
    def test_monthly_index_preserves_first_and_following_returns(self):
        returns = pd.Series([0.02, -0.03], index=pd.to_datetime(["2020-01-01", "2020-02-01"]))
        index = normalizer.return_index(returns, monthly=True)
        self.assertEqual(index.index.strftime("%Y-%m-%d").tolist(), ["2019-12-31", "2020-01-31", "2020-02-29"])
        np.testing.assert_allclose(index.pct_change().iloc[1:], returns.to_numpy(), atol=1e-12)
        with self.assertRaisesRegex(ValueError, "greater than -100%"):
            normalizer.return_index(pd.Series([-1.0], index=[pd.Timestamp("2020-01-01")]), monthly=True)

    def test_normalizes_inputs_and_preserves_existing_metadata(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = root / "inputs"
            for name in ("snapshot", "yahoo_1994_backfill", "french"):
                (inputs / name).mkdir(parents=True)
            pd.DataFrame({
                "date": pd.to_datetime(["1995-01-03", "1995-01-04", "1995-01-03"]),
                "ticker": ["SPY", "SPY", "ABC"], "adj_close": [10.0, 11.0, 20.0],
                "source": ["yahoo", "yahoo", "crsp"], "dividends": [0.0, 0.5, 0.0],
                "stock_splits": [0.0, 0.0, 1.0],
            }).to_parquet(inputs / "snapshot" / "prices.parquet")
            (inputs / "yahoo_1994_backfill" / "ABC.CSV").write_text("date,adjusted_price\n1994-12-30,8\n1995-01-03,9\n")
            for filename, digits, names in normalizer.FACTOR_FILES:
                date = "19950103" if digits == 8 else "199501"
                data = f"header\n{date}," + ",".join(["1.00"] * len(names)) + "\n"
                with zipfile.ZipFile(inputs / "french" / filename, "w") as archive:
                    archive.writestr("source.csv", data)
            data_dir = root / "data"
            (data_dir / "07_survivorship_bias").mkdir(parents=True)
            metadata_path = data_dir / "metadata.csv"
            original = "ticker,asset_name,ter,currency\nSPY,SPDR S&P 500 ETF Trust,0.000945,USD\nEXISTING,Existing ETF,0.01,EUR\n"
            metadata_path.write_text(original)
            manifest = root / "normalized.json"

            with patch.object(normalizer, "verify_captured_inputs"):
                normalizer.normalize(inputs, data_dir, manifest)

            self.assertTrue(metadata_path.read_text().startswith(original))
            metadata = pd.read_csv(metadata_path)
            self.assertEqual(len(metadata), 13)
            self.assertNotIn("ABC", set(metadata.ticker))
            self.assertEqual(len(json.loads(manifest.read_text())["records"]), 14)
            snapshot = pd.read_csv(data_dir / "07_survivorship_bias" / "snapshot_prices" / "SPY.CSV")
            self.assertEqual(list(snapshot.columns), ["date", "adjusted_price"])
            self.assertEqual(snapshot.adjusted_price.tolist(), [10.0, 11.0])
            actions = pd.read_csv(data_dir / "07_survivorship_bias" / "corporate_action_events.csv")
            self.assertEqual(actions.ticker.tolist(), ["SPY"])
            saved_metadata = metadata_path.read_bytes()
            with patch.object(normalizer, "verify_captured_inputs"), self.assertRaises(FileExistsError):
                normalizer.normalize(inputs, data_dir, manifest)
            self.assertEqual(metadata_path.read_bytes(), saved_metadata)


if __name__ == "__main__":
    unittest.main()
