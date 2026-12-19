from contextlib import redirect_stdout
from datetime import date
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import pandas as pd


SCRIPT = Path(__file__).resolve().parents[1] / "NOTES" / "download_yahoo_1994.py"


class BackfillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        snapshot = self.root / "snapshot"
        snapshot.mkdir()
        pd.DataFrame({"date": [pd.Timestamp("2026-11-03")] * 2, "ticker": ["GOOD", "BAD"]}).to_parquet(snapshot / "members.parquet")
        pd.DataFrame({
            "date": [pd.Timestamp("1995-01-03"), pd.Timestamp("1995-01-04")] * 2,
            "ticker": ["GOOD", "GOOD", "BAD", "BAD"],
            "adj_close": [10.0, 11.0, 20.0, 22.0],
        }).to_parquet(snapshot / "prices.parquet")

    def run_script(self, download):
        output = StringIO()
        with patch.object(sys, "argv", [str(SCRIPT), str(self.root)]), patch("helpers.data.download_yahoo_prices", side_effect=download), patch("time.sleep"), redirect_stdout(output):
            try:
                runpy.run_path(str(SCRIPT), run_name="__main__")
                exit_code = 0
            except SystemExit as exc:
                exit_code = exc.code
        results = json.loads((self.root / "yahoo_backfill_results.json").read_text())
        return exit_code, output.getvalue(), results

    @staticmethod
    def good_download(ticker, start):
        scale = 1 if ticker == "GOOD" else 2
        return pd.Series([9.0 * scale, 10.0 * scale, 11.0 * scale], index=[date(1994, 12, 30), date(1995, 1, 3), date(1995, 1, 4)])

    def test_success_records_pre_1995_history_and_overlap(self):
        exit_code, _, results = self.run_script(self.good_download)
        self.assertEqual(exit_code, 0)
        self.assertEqual(results["candidates"], 2)
        self.assertTrue((self.root / "yahoo_1994_backfill" / "GOOD.CSV").exists())
        good = next(item for item in results["results"] if item["ticker"] == "GOOD")
        self.assertEqual(good["earlier_1994_rows"], 1)
        self.assertEqual(good["overlap_returns"], 1)
        self.assertEqual(good["return_diff_over_0_5pp"], 0)

    def test_failure_is_reported_and_returns_nonzero(self):
        def download(ticker, start):
            if ticker == "BAD":
                raise URLError("unavailable")
            return self.good_download(ticker, start)

        exit_code, output, results = self.run_script(download)
        self.assertEqual(exit_code, 1)
        self.assertIn("Failed BAD", output)
        self.assertEqual([item["status"] for item in results["results"]], ["error", "downloaded"])

    def test_rate_limit_stops_without_reporting_success(self):
        def download(ticker, start):
            raise HTTPError("https://example.test", 429, "rate limited", {}, None)

        exit_code, output, results = self.run_script(download)
        self.assertEqual(exit_code, 1)
        self.assertIn("Rate limited", output)
        self.assertEqual(results["candidates"], 2)
        self.assertEqual(len(results["results"]), 1)


if __name__ == "__main__":
    unittest.main()
