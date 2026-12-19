"""Normalize captured S&P 500 and French inputs without replacing shared data."""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.parse import quote

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from french_data import read_french


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
FACTOR_FILES = (
    ("F-F_Research_Data_Factors_daily_CSV.zip", 8, ("MARKET_EXCESS", "SMB", "HML", "RF")),
    ("F-F_Research_Data_5_Factors_2x3_CSV.zip", 6, ("MARKET_EXCESS", "SMB", "HML", "RMW", "CMA", "RF")),
    ("F-F_Momentum_Factor_CSV.zip", 6, ("MOMENTUM",)),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_captured_inputs(inputs: Path, manifest_path: Path) -> None:
    manifest = json.loads(manifest_path.read_text())
    for entry in manifest["files"]:
        path = inputs / entry["path_relative_to_session_inputs"]
        if not path.is_file() or path.stat().st_size != entry["size_bytes"] or sha256(path) != entry["sha256"]:
            raise ValueError(f"Captured input does not match the manifest: {path}")


def write_price_csv(path: Path, dates, prices) -> None:
    dates = pd.DatetimeIndex(dates)
    values = np.asarray(prices, dtype=float)
    if len(dates) == 0 or len(dates) != len(values):
        raise ValueError(f"Empty or mismatched price series: {path}")
    if dates.isna().any() or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError(f"Dates must be complete, unique, and ascending: {path}")
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError(f"Prices must be finite and positive: {path}")
    frame = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "adjusted_price": values})
    frame.to_csv(path, index=False, float_format="%.17g", lineterminator="\n")
    saved = pd.read_csv(path, float_precision="round_trip")
    if list(saved.columns) != ["date", "adjusted_price"] or not saved.date.equals(frame.date) or not np.array_equal(saved.adjusted_price.to_numpy(), values):
        raise ValueError(f"Price CSV did not round-trip exactly: {path}")


def return_index(returns: pd.Series, monthly: bool) -> pd.Series:
    dates = pd.DatetimeIndex(returns.index)
    if dates.isna().any() or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError("Factor dates must be complete, unique, and ascending.")
    values = returns.to_numpy(dtype=float)
    if not len(values) or not np.isfinite(values).all() or (values <= -1).any():
        raise ValueError("Factor returns must be finite and greater than -100%.")
    if monthly:
        dates = dates.to_period("M").to_timestamp("M")
        base = (dates[0].to_period("M") - 1).to_timestamp("M")
    else:
        base = dates[0] - pd.Timedelta(days=1)
    levels = 100.0 * np.cumprod(1.0 + values)
    result = pd.Series(np.r_[100.0, levels], index=pd.DatetimeIndex([base]).append(dates))
    if not np.isfinite(result.to_numpy()).all() or (result <= 0).any():
        raise ValueError("Compounded factor index has invalid levels.")
    if not np.allclose(result.iloc[1:].to_numpy() / result.iloc[:-1].to_numpy() - 1, values, rtol=0, atol=1e-12):
        raise ValueError("Factor index does not recover the original returns.")
    return result


def validate_price_file(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, float_precision="round_trip")
    if list(frame.columns) != ["date", "adjusted_price"]:
        raise ValueError(f"Unexpected price columns: {path}")
    dates = pd.to_datetime(frame.date, format="%Y-%m-%d", errors="raise")
    if frame.empty or dates.isna().any() or dates.duplicated().any() or not dates.is_monotonic_increasing:
        raise ValueError(f"Invalid price dates: {path}")
    values = frame.adjusted_price.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError(f"Invalid adjusted prices: {path}")
    return frame


def record(path: Path, target: str, provider: str, identifier: str, count: int, note: str) -> dict:
    return {"file": target, "provider": provider, "source_identifier": identifier,
            "rows": count, "sha256": sha256(path), "currency": "Unverified; confirm for each security" if provider != "Fama/French" else "USD",
            "limitation": note}


def normalize(inputs: Path, data: Path, manifest: Path) -> None:
    inputs = inputs.resolve()
    data = data.resolve()
    verify_captured_inputs(inputs, PROJECT / "NOTES" / "input_manifest.json")
    destination = data / "07_survivorship_bias"
    if not destination.is_dir():
        raise ValueError(f"Missing destination namespace: {destination}")
    targets = [destination / name for name in ("snapshot_prices", "yahoo_1994_candidates", "french_indices", "source_lineage.csv", "corporate_action_events.csv")]
    if any(path.exists() for path in targets) or manifest.exists():
        raise FileExistsError("A normalized destination already exists; refusing to overwrite data or manifest.")
    metadata_path = data / "metadata.csv"
    original_metadata = metadata_path.read_bytes()
    metadata = pd.read_csv(io.BytesIO(original_metadata))
    if list(metadata.columns) != ["ticker", "asset_name", "ter", "currency"] or metadata.ticker.duplicated().any():
        raise ValueError("Shared metadata does not satisfy the expected schema.")
    if not metadata.ticker.eq("SPY").any():
        raise ValueError("SPY must be present in shared metadata before importing its snapshot.")

    records = []
    additions = []
    with tempfile.TemporaryDirectory(prefix="normalization-", dir=inputs) as temporary:
        stage = Path(temporary)
        for name in ("snapshot_prices", "yahoo_1994_candidates", "french_indices"):
            (stage / name).mkdir()

        source = pq.read_table(inputs / "snapshot" / "prices.parquet", columns=["date", "ticker", "adj_close", "source", "dividends", "stock_splits"])
        prices = source.to_pandas()
        del source
        if prices[["date", "ticker", "adj_close", "source", "dividends", "stock_splits"]].isna().any().any():
            raise ValueError("Snapshot contains missing required fields.")
        prices["date"] = pd.to_datetime(prices.date)
        prices = prices.sort_values(["ticker", "date"], ignore_index=True)
        if prices.duplicated(["ticker", "date"]).any():
            raise ValueError("Snapshot contains duplicate ticker/date rows.")
        filenames = [quote(str(label), safe="-_.") + ".CSV" for label in prices.ticker.unique()]
        if len({name.casefold() for name in filenames}) != len(filenames):
            raise ValueError("Snapshot identifiers collide as filenames.")
        for ticker, frame in prices.groupby("ticker", sort=False):
            filename = quote(str(ticker), safe="-_.") + ".CSV"
            path = stage / "snapshot_prices" / filename
            write_price_csv(path, frame.date, frame.adj_close)
            records.append(record(path, f"07_survivorship_bias/snapshot_prices/{filename}", "S&P 500 snapshot 2026-11", str(ticker), len(frame),
                                  "Provider-reported split/dividend-adjusted close; issuer identity, currency, and execution status remain unverified."))

        source_changed = prices.source.ne(prices.groupby("ticker", sort=False).source.shift())
        lineage = prices.loc[source_changed, ["ticker", "date", "source"]].copy()
        lineage["date"] = lineage.date.dt.strftime("%Y-%m-%d")
        lineage.to_csv(stage / "source_lineage.csv", index=False, lineterminator="\n")
        actions = prices.loc[(prices.dividends != 0) | ~prices.stock_splits.isin([0, 1]), ["ticker", "date", "source", "dividends", "stock_splits"]].copy()
        actions["date"] = actions.date.dt.strftime("%Y-%m-%d")
        actions.to_csv(stage / "corporate_action_events.csv", index=False, float_format="%.17g", lineterminator="\n")
        del prices

        for candidate in sorted((inputs / "yahoo_1994_backfill").glob("*.CSV")):
            frame = validate_price_file(candidate)
            path = stage / "yahoo_1994_candidates" / candidate.name
            shutil.copyfile(candidate, path)
            if sha256(path) != sha256(candidate):
                raise ValueError(f"Candidate copy failed checksum: {candidate}")
            records.append(record(path, f"07_survivorship_bias/yahoo_1994_candidates/{candidate.name}", "Yahoo Finance", candidate.stem, len(frame),
                                  "Live adjusted-close candidate; not identity-verified, spliced, or approved for backtesting."))

        for filename, digits, names in FACTOR_FILES:
            factors = read_french(inputs / "french" / filename, digits)
            if len(factors.columns) != len(names):
                raise ValueError(f"Unexpected factor column count: {filename}")
            frequency = "DAILY" if digits == 8 else "MONTHLY"
            for column, name in enumerate(names, 1):
                ticker = f"S07_FF_{frequency}_{name}"
                if ticker in set(metadata.ticker):
                    raise ValueError(f"Metadata ticker already exists: {ticker}")
                index = return_index(factors[column], monthly=digits == 6)
                path = stage / "french_indices" / f"{ticker}.CSV"
                write_price_csv(path, index.index, index.to_numpy())
                records.append(record(path, f"07_survivorship_bias/french_indices/{ticker}.CSV", "Fama/French", f"{filename}:{name}", len(index),
                                      "Synthetic cumulative factor or RF return index, base 100; not an investable fund. Recover returns with consecutive level ratios."))
                additions.append({"ticker": ticker, "asset_name": f"Fama/French US {frequency.lower()} {name} synthetic return index (not a fund)", "ter": 0, "currency": "USD"})

        if len(additions) != 11 or len(records) != prices_count(inputs) + len(list((inputs / "yahoo_1994_backfill").glob("*.CSV"))) + 11:
            raise ValueError("Normalized series count does not match the inputs.")
        if metadata_path.read_bytes() != original_metadata:
            raise RuntimeError("Shared metadata changed during normalization; refusing to overwrite it.")

        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        for item in additions:
            writer.writerow([item["ticker"], item["asset_name"], item["ter"], item["currency"]])
        combined = original_metadata + (b"" if original_metadata.endswith(b"\n") else b"\n") + buffer.getvalue().encode("utf-8")
        output_manifest = {
            "source_manifest": "07_SURVIVORSHIP_BIAS/NOTES/input_manifest.json",
            "snapshot": "snapshot-2026-11", "records": records,
            "auxiliary_files": [
                {"file": f"07_survivorship_bias/{name}", "sha256": sha256(stage / name)}
                for name in ("source_lineage.csv", "corporate_action_events.csv")
            ],
            "metadata_policy": "Only official Fama/French synthetic indices were added. Existing SPY metadata is retained. Snapshot and candidate issuer identities and fees remain unverified.",
            "lineage": "source_lineage.csv records source changes on observed dates, not executability or source for missing dates.",
            "corporate_actions": "corporate_action_events.csv retains nonzero dividends and split fields other than 0 or 1; verify provider conventions.",
            "omitted": "Original Parquet OHLCV and source factor archives remain in session storage; normalized prices are not a lossless copy of them.",
        }
        staged_manifest = stage / "normalized_data_manifest.json"
        staged_manifest.write_text(json.dumps(output_manifest, indent=2) + "\n")
        (stage / "metadata.csv").write_bytes(combined)

        for name in ("snapshot_prices", "yahoo_1994_candidates", "french_indices"):
            target = destination / name
            target.mkdir()
            for file in (stage / name).iterdir():
                os.link(file, target / file.name)
        for name in ("source_lineage.csv", "corporate_action_events.csv"):
            os.link(stage / name, destination / name)
        os.link(staged_manifest, manifest)
        if metadata_path.read_bytes() != original_metadata:
            raise RuntimeError("Shared metadata changed before publication; new metadata was not written.")
        temporary_metadata = data / f".metadata-s07-{os.getpid()}.tmp"
        with temporary_metadata.open("xb") as file:
            file.write(combined)
        os.replace(temporary_metadata, metadata_path)
    print(f"Wrote {len(records)} normalized series and added {len(additions)} synthetic factor metadata records.")


def prices_count(inputs: Path) -> int:
    table = pq.read_table(inputs / "snapshot" / "prices.parquet", columns=["ticker"])
    return len(pd.unique(table.column("ticker").to_pandas()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Captured input directory verified against input_manifest.json")
    parser.add_argument("--data", type=Path, default=ROOT / "data", help="Shared data directory")
    parser.add_argument("--manifest", type=Path, default=PROJECT / "NOTES" / "normalized_data_manifest.json")
    args = parser.parse_args()
    normalize(args.inputs, args.data, args.manifest)
