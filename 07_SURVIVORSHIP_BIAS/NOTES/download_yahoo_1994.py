import argparse
from datetime import datetime
from pathlib import Path
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote

import pandas as pd
from helpers.data import download_yahoo_prices, write_prices


parser = argparse.ArgumentParser(description="Download candidate 1994 Yahoo histories for the frozen roster.")
parser.add_argument("inputs", type=Path, help="Directory containing the snapshot inputs")
ROOT = parser.parse_args().inputs.resolve()
SNAPSHOT = ROOT / "snapshot"
OUT = ROOT / "yahoo_1994_backfill"
OUT.mkdir(exist_ok=True)
members = pd.read_parquet(SNAPSHOT / "members.parquet")
roster = set(members.loc[members.date.eq(members.date.max()), "ticker"])
prices = pd.read_parquet(
    SNAPSHOT / "prices.parquet",
    columns=["date", "ticker", "adj_close"],
    filters=[("date", "<", pd.Timestamp("1997-01-01"))],
)
prices = prices.loc[prices.ticker.isin(roster)]
first = prices.groupby("ticker").date.min()
candidates = sorted(first.loc[first.between("1995-01-01", "1995-12-31")].index)
results = []
for position, ticker in enumerate(candidates, 1):
    result = {"ticker": ticker, "snapshot_first_date": str(first.loc[ticker].date())}
    try:
        series = download_yahoo_prices(ticker, datetime(1994, 1, 1))
        series.index = pd.to_datetime(series.index)
        early = series.loc["1994-01-01":"1994-12-31"]
        snapshot = prices.loc[prices.ticker.eq(ticker)].set_index("date").adj_close.sort_index()
        aligned = pd.concat([series.rename("yahoo"), snapshot.rename("snapshot")], axis=1, sort=True).dropna().sort_index()
        paired = aligned.pct_change().dropna()
        diffs = (paired.yahoo - paired.snapshot).abs()
        result.update({
            "status": "downloaded", "yahoo_first_date": str(series.index.min().date()),
            "yahoo_last_date": str(series.index.max().date()), "earlier_1994_rows": len(early),
            "overlap_prices": len(aligned), "overlap_returns": len(paired),
            "return_diff_over_0_5pp": int((diffs > 0.005).sum()),
            "return_diff_max": float(diffs.max()) if len(diffs) else None,
        })
        write_prices(series, quote(ticker, safe="") + ".CSV", data_dir=OUT)
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, OSError) as exc:
        result.update({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
        print(f"Failed {ticker}: {result['error']}", flush=True)
        if isinstance(exc, HTTPError) and exc.code == 429:
            print(f"Rate limited at {ticker}; stopping rather than retrying aggressively.", flush=True)
            results.append(result)
            break
    results.append(result)
    if position % 20 == 0:
        print(f"Checked {position}/{len(candidates)} tickers", flush=True)
    time.sleep(0.2)

(ROOT / "yahoo_backfill_results.json").write_text(json.dumps({"candidates": len(candidates), "results": results}, indent=2) + "\n")
failures = sum(result["status"] == "error" for result in results)
print(f"Completed {len(results)}/{len(candidates)} candidates; failures: {failures}", flush=True)
if failures or len(results) != len(candidates):
    raise SystemExit(1)
