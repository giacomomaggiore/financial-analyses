"""Diagnose potential data-quality exposure; this is not a portfolio backtest."""

import hashlib
import json
import math
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
DATA = ROOT / "data" / "07_survivorship_bias"
OUTPUT = PROJECT / "OUTPUT"
START = pd.Timestamp("1996-01-01")
END = pd.Timestamp("2024-12-31")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def select_ranked(scores: pd.Series, strategy: str) -> pd.DataFrame:
    if scores.empty or scores.isna().any() or not np.isfinite(scores.to_numpy()).all() or not scores.index.is_unique:
        raise ValueError("Signals must be nonempty, finite, and have unique labels.")
    if strategy not in ("momentum", "reversal"):
        raise ValueError(f"Unknown strategy: {strategy}")
    table = scores.rename("signal").rename_axis("ticker").reset_index()
    table = table.sort_values(["signal", "ticker"], ascending=[strategy == "reversal", True]).reset_index(drop=True)
    table["rank"] = np.arange(1, len(table) + 1)
    table["selected"] = table["rank"] <= math.ceil(len(table) * 0.2)
    return table.set_index("ticker")


def equal_weight_period(prices: pd.DataFrame, entry: pd.Timestamp, start: pd.Timestamp, end: pd.Timestamp) -> float:
    selected = prices.loc[[entry, start, end]]
    if selected.isna().any().any() or not np.isfinite(selected.to_numpy()).all() or (selected <= 0).any().any():
        raise ValueError("Scenario prices must be complete, finite, and positive.")
    entry_prices = prices.loc[entry]
    start_wealth = (prices.loc[start] / entry_prices).mean()
    end_wealth = (prices.loc[end] / entry_prices).mean()
    return float(end_wealth / start_wealth - 1)


def main() -> None:
    original_manifest = json.loads((PROJECT / "NOTES" / "input_manifest.json").read_text())
    original = {item["path_relative_to_session_inputs"]: item for item in original_manifest["files"]}
    originals_to_check = {
        "snapshot/members.parquet": DATA / "snapshot" / "members.parquet",
        "snapshot/membership_intervals.parquet": DATA / "snapshot" / "membership_intervals.parquet",
        "supplement/no_trade_days.csv": DATA / "supplement" / "no_trade_days.csv",
        "source_metadata/crsp_permnos.csv": DATA / "identifiers" / "crsp_permnos.csv",
        "source_metadata/pre1996_permnos.csv": DATA / "identifiers" / "pre1996_permnos.csv",
    }
    for key, path in originals_to_check.items():
        if sha256(path) != original[key]["sha256"]:
            raise ValueError(f"Original input checksum mismatch: {path}")
    normalized_manifest = json.loads((PROJECT / "NOTES" / "normalized_data_manifest.json").read_text())
    manifest = {item["file"]: item for item in normalized_manifest["records"]}
    auxiliary = {item["file"]: item["sha256"] for item in normalized_manifest["auxiliary_files"]}
    for filename in ("source_lineage.csv", "corporate_action_events.csv"):
        key = f"07_survivorship_bias/{filename}"
        if sha256(DATA / filename) != auxiliary[key]:
            raise ValueError(f"Normalized auxiliary checksum mismatch: {filename}")

    intervals = pd.read_parquet(DATA / "snapshot" / "membership_intervals.parquet")
    members = pd.read_parquet(DATA / "snapshot" / "members.parquet")
    frozen_date = members.date.max()
    frozen = set(members.loc[members.date.eq(frozen_date), "ticker"])
    missing = pd.read_csv(OUTPUT / "missing_member_price_days.csv", parse_dates=["date"])
    no_trade = pd.read_csv(DATA / "supplement" / "no_trade_days.csv", parse_dates=["date"])
    no_trade_by_ticker = {name: set(group.date) for name, group in no_trade.groupby("ticker")}
    exit_events = json.loads((OUTPUT / "data_audit_results.json").read_text())["supplement_exit_gap_checks"]
    events = {item["ticker"]: (pd.Timestamp(item["last_trade"]), pd.Timestamp(item["next_trade"])) for item in exit_events}
    lineage = pd.read_csv(DATA / "source_lineage.csv", parse_dates=["date"])
    lineage_by_ticker = {name: group.sort_values("date") for name, group in lineage.groupby("ticker")}

    def price_source(ticker: str, dates: pd.DatetimeIndex) -> np.ndarray:
        history = lineage_by_ticker.get(ticker)
        if history is None:
            raise ValueError(f"No source lineage for {ticker}")
        indices = np.searchsorted(history.date.to_numpy(dtype="datetime64[ns]"), dates.to_numpy(dtype="datetime64[ns]"), side="right") - 1
        if (indices < 0).any():
            raise ValueError(f"Missing source lineage on observed dates for {ticker}")
        return history.source.to_numpy()[indices]

    def blocked(ticker: str, dates: pd.DatetimeIndex) -> np.ndarray:
        flags = (price_source(ticker, dates) == "carried-patch") | dates.isin(no_trade_by_ticker.get(ticker, set()))
        if ticker in events:
            last_trade, next_trade = events[ticker]
            flags = flags | ((dates > last_trade) & (dates < next_trade))
        return np.asarray(flags)

    def read_snapshot(ticker: str) -> pd.Series:
        filename = quote(ticker, safe="-_.") + ".CSV"
        key = f"07_survivorship_bias/snapshot_prices/{filename}"
        path = DATA / "snapshot_prices" / filename
        if key not in manifest or sha256(path) != manifest[key]["sha256"]:
            raise ValueError(f"Snapshot price checksum mismatch: {ticker}")
        frame = pd.read_csv(path, parse_dates=["date"], float_precision="round_trip")
        if list(frame.columns) != ["date", "adjusted_price"] or frame.date.duplicated().any() or not frame.date.is_monotonic_increasing:
            raise ValueError(f"Invalid snapshot price dates: {ticker}")
        return frame.set_index("date").adjusted_price

    spy = read_snapshot("SPY")
    earlier = pd.DatetimeIndex([])
    for ticker in ("AAPL", "IBM", "XOM"):
        series = read_snapshot(ticker)
        earlier = earlier.union(series.loc["1994-01-01":"1994-12-31"].index)
    calendar = earlier.union(spy.loc["1995-01-01":"2025-01-31"].index).sort_values()
    endpoints = calendar.to_series().groupby(calendar.to_period("M")).max()
    formations = endpoints.loc["1995-12":"2024-11"]
    endpoint_dates = pd.DatetimeIndex(endpoints.loc["1994-12":"2024-11"])
    early_dates = calendar[(calendar >= "1996-01-02") & (calendar <= "1996-02-29")]
    affected_tickers = set(missing.ticker) | set(events)
    monthly_values = {}
    monthly_valid = {}
    event_bars = {}
    early_bars = {}
    early_valid = {}
    labels = sorted(item["source_identifier"] for item in normalized_manifest["records"] if item["provider"] == "S&P 500 snapshot 2026-11")
    for ticker in labels:
        series = read_snapshot(ticker)
        endpoint_series = series.reindex(endpoint_dates)
        present = endpoint_series.notna()
        dates_present = pd.DatetimeIndex(endpoint_series.index[present])
        valid = pd.Series(False, index=endpoint_dates)
        if len(dates_present):
            valid.loc[dates_present] = ~blocked(ticker, dates_present)
        monthly_values[ticker] = endpoint_series
        monthly_valid[ticker] = valid
        if ticker in affected_tickers:
            event_bars[ticker] = series
        if ticker in frozen:
            early_bars[ticker] = series.reindex(early_dates)
            valid_early = pd.Series(False, index=early_dates)
            early_present = pd.DatetimeIndex(early_bars[ticker].dropna().index)
            if len(early_present):
                valid_early.loc[early_present] = ~blocked(ticker, early_present)
            early_valid[ticker] = valid_early

    prices = pd.DataFrame(monthly_values)
    valid = pd.DataFrame(monthly_valid)
    early_prices = pd.DataFrame(early_bars)
    early_ok = pd.DataFrame(early_valid)
    selected_rows = []
    case_rows = []
    for period, formation in formations.items():
        idx = calendar.searchsorted(formation, side="right")
        entry = calendar[idx]
        following_formation = endpoints.loc[period + 1]
        next_entry = calendar[calendar.searchsorted(following_formation, side="right")]
        historical = set(intervals.loc[(intervals.start <= formation) & (intervals.end.isna() | (formation < intervals.end)), "ticker"])
        for universe, pool in (("historical", historical), ("frozen", frozen)):
            for strategy, first_period, last_period in (("momentum", period - 12, period - 1), ("reversal", period - 1, period)):
                first, last = endpoints.loc[first_period], endpoints.loc[last_period]
                candidates = sorted(pool & set(prices.columns))
                candidates = [ticker for ticker in candidates if valid.at[first, ticker] and valid.at[last, ticker]]
                scores = prices.loc[last, candidates] / prices.loc[first, candidates] - 1
                ranked = select_ranked(scores, strategy)
                chosen = ranked.loc[ranked.selected]
                for ticker in chosen.index:
                    selected_rows.append({"formation": formation, "entry": entry, "next_entry": next_entry, "universe": universe,
                                          "strategy": strategy, "ticker": ticker, "signal": float(ranked.at[ticker, "signal"]),
                                          "rank": int(ranked.at[ticker, "rank"]), "pool_size": len(ranked), "selected_count": len(chosen)})
                for ticker, (last_trade, next_trade) in events.items():
                    if formation != endpoints.loc[last_trade.to_period("M") - 1]:
                        continue
                    row = {"ticker": ticker, "formation": formation, "entry": entry, "universe": universe, "strategy": strategy,
                           "in_roster": ticker in pool, "eligible": ticker in ranked.index, "selected": False,
                           "pool_size": len(ranked), "selected_count": len(chosen), "last_trade": last_trade, "next_trade": next_trade}
                    if ticker in ranked.index:
                        row.update({"signal": float(ranked.at[ticker, "signal"]), "rank": int(ranked.at[ticker, "rank"]),
                                    "selected": bool(ranked.at[ticker, "selected"])})
                    if row["selected"]:
                        series = event_bars[ticker]
                        needed = pd.DatetimeIndex([entry, last_trade, next_trade])
                        vals = series.reindex(needed)
                        if vals.isna().any() or blocked(ticker, needed).any():
                            row["scenario_status"] = "unavailable: price missing or flagged non-tradable"
                        else:
                            row.update({"scenario_status": "conditional", "entry_price": float(vals.loc[entry]),
                                        "last_trade_price": float(vals.loc[last_trade]), "next_trade_price": float(vals.loc[next_trade]),
                                        "security_gap_return": float(vals.loc[next_trade] / vals.loc[last_trade] - 1),
                                        "initial_weight": 1 / len(chosen),
                                        "wealth_change_vs_unchanged_last_mark": float((vals.loc[next_trade] - vals.loc[last_trade]) / vals.loc[entry] / len(chosen)),
                                        "wealth_change_vs_entry": float((vals.loc[next_trade] / vals.loc[entry] - 1) / len(chosen))})
                    case_rows.append(row)

    selections = pd.DataFrame(selected_rows)
    cases = pd.DataFrame(case_rows)
    selection_index = selections.set_index(["ticker", "formation"]).sort_index()
    hits = []
    for row in missing.itertuples(index=False):
        if row.date < START or row.date > END:
            continue
        for formation in formations:
            entry = calendar[calendar.searchsorted(formation, side="right")]
            period = formation.to_period("M")
            next_formation = endpoints.loc[period + 1]
            next_entry = calendar[calendar.searchsorted(next_formation, side="right")]
            if not entry <= row.date <= min(next_entry, END):
                continue
            if (row.ticker, formation) not in selection_index.index:
                continue
            candidates = selection_index.loc[[(row.ticker, formation)]].reset_index()
            for candidate in candidates.itertuples(index=False):
                bar = event_bars.get(row.ticker)
                has_entry = bar is not None and entry in bar.index and not blocked(row.ticker, pd.DatetimeIndex([entry]))[0]
                hits.append({"ticker": row.ticker, "missing_date": row.date, "formation": formation, "entry": entry,
                             "next_entry": next_entry, "universe": candidate.universe, "strategy": candidate.strategy,
                             "selected_count": candidate.selected_count, "entry_price_present_unflagged": bool(has_entry),
                             "timing": "scheduled_entry" if row.date == entry else "after_entry"})
    missing_hits = pd.DataFrame(hits, columns=["ticker", "missing_date", "formation", "entry", "next_entry", "universe", "strategy", "selected_count", "entry_price_present_unflagged", "timing"])

    crosswalk = pd.concat([pd.read_csv(DATA / "identifiers" / "crsp_permnos.csv"), pd.read_csv(DATA / "identifiers" / "pre1996_permnos.csv")])
    mapped = set(crosswalk.label.dropna())
    selections["in_available_crsp_crosswalk"] = selections.ticker.isin(mapped)
    mapping = selections.groupby(["universe", "strategy"]).agg(selected_name_months=("ticker", "size"),
                                                                 without_available_crosswalk=("in_available_crsp_crosswalk", lambda x: int((~x).sum()))).reset_index()
    mapping["fraction_without_available_crosswalk"] = mapping.without_available_crosswalk / mapping.selected_name_months

    outliers = pd.read_csv(OUTPUT / "return_outliers_over_25pct.csv", parse_dates=["date"])
    relevant = selections.merge(outliers, on="ticker", how="inner")
    relevant = relevant[(relevant.date > relevant.entry) & (relevant.date <= relevant.next_entry) & (relevant.date <= END)].copy()
    actions = pd.read_csv(DATA / "corporate_action_events.csv", parse_dates=["date"])
    relevant["source_dividend_or_split_on_date"] = pd.MultiIndex.from_frame(relevant[["ticker", "date"]]).isin(
        pd.MultiIndex.from_frame(actions[["ticker", "date"]])
    )

    initial = endpoints.loc[pd.Period("1995-12", freq="M")]
    first = endpoints.loc[pd.Period("1994-12", freq="M")]
    last = endpoints.loc[pd.Period("1995-11", freq="M")]
    base_names = sorted(ticker for ticker in frozen if ticker in prices.columns and valid.at[first, ticker] and valid.at[last, ticker])
    base_scores = prices.loc[last, base_names] / prices.loc[first, base_names] - 1
    base_selected = select_ranked(base_scores, "momentum")
    backfill_results = json.loads((OUTPUT / "yahoo_backfill_results.json").read_text())["results"]
    expanded_scores = base_scores.copy()
    accepted_candidates = []
    for item in backfill_results:
        ticker = item["ticker"]
        if ticker not in frozen or ticker in expanded_scores.index or ticker not in prices.columns or not valid.at[last, ticker]:
            continue
        if item["status"] != "downloaded" or item["overlap_returns"] < 20 or item["return_diff_over_0_5pp"] != 0:
            continue
        filename = quote(ticker, safe="-_.") + ".CSV"
        key = f"07_survivorship_bias/yahoo_1994_candidates/{filename}"
        path = DATA / "yahoo_1994_candidates" / filename
        if key not in manifest or sha256(path) != manifest[key]["sha256"]:
            raise ValueError(f"Yahoo candidate checksum mismatch: {ticker}")
        candidate = pd.read_csv(path, parse_dates=["date"]).set_index("date").adjusted_price
        if first in candidate.index and last in candidate.index and first not in no_trade_by_ticker.get(ticker, set()):
            expanded_scores.loc[ticker] = candidate.loc[last] / candidate.loc[first] - 1
            accepted_candidates.append(ticker)
    expanded = select_ranked(expanded_scores, "momentum")
    base_picks = set(base_selected.index[base_selected.selected])
    alternative_picks = set(expanded.index[expanded.selected])
    if "MOS" not in alternative_picks:
        raise ValueError("Mosaic is not selected; the requested identity sensitivity must be reassessed.")
    no_mosaic = select_ranked(expanded_scores.drop("MOS"), "momentum")
    no_mosaic_picks = set(no_mosaic.index[no_mosaic.selected])
    entry = pd.Timestamp("1996-01-02")
    month_end = pd.Timestamp("1996-01-31")
    exit_date = pd.Timestamp("1996-02-01")
    if initial != pd.Timestamp("1995-12-29") or entry not in calendar or exit_date not in calendar:
        raise ValueError("Unexpected early-period trading calendar.")
    required = sorted(base_picks | alternative_picks | no_mosaic_picks)
    old_period = early_dates[early_dates <= exit_date]
    bad_early = [ticker for ticker in required if ticker not in early_ok or not early_ok.loc[old_period, ticker].all()]
    early_sensitivity = {"formation_date": str(initial.date()), "entry_date": str(entry.date()), "month_end": str(month_end.date()), "exit_date": str(exit_date.date()),
                         "base_eligible": len(base_scores), "candidate_additions": len(accepted_candidates), "alternative_eligible": len(expanded_scores),
                         "base_selected_count": len(base_picks), "alternative_selected_count": len(alternative_picks), "selected_in_both": len(base_picks & alternative_picks),
                         "removed_from_selection": sorted(base_picks - alternative_picks), "added_to_selection": sorted(alternative_picks - base_picks),
                         "candidates_used": sorted(accepted_candidates), "early_price_or_known_tradeability_failures": bad_early}
    if not bad_early:
        base_frame = early_prices[sorted(base_picks)]
        other_frame = early_prices[sorted(alternative_picks)]
        base_period = equal_weight_period(base_frame, entry, entry, exit_date)
        other_period = equal_weight_period(other_frame, entry, entry, exit_date)
        base_feb_first = equal_weight_period(base_frame, entry, month_end, exit_date)
        other_feb_first = equal_weight_period(other_frame, entry, month_end, exit_date)
        no_mosaic_frame = early_prices[sorted(no_mosaic_picks)]
        no_mosaic_period = equal_weight_period(no_mosaic_frame, entry, entry, exit_date)
        no_mosaic_feb_first = equal_weight_period(no_mosaic_frame, entry, month_end, exit_date)
        early_sensitivity.update({"base_holding_period_return": base_period, "alternative_holding_period_return": other_period,
                                  "holding_period_return_difference": other_period - base_period,
                                  "base_jan31_to_feb1_return": base_feb_first, "alternative_jan31_to_feb1_return": other_feb_first,
                                  "jan31_to_feb1_return_difference": other_feb_first - base_feb_first,
                                  "excluding_mosaic_selected_count": len(no_mosaic_picks),
                                  "excluding_mosaic_replacements": sorted(no_mosaic_picks - alternative_picks),
                                  "excluding_mosaic_holding_period_return": no_mosaic_period,
                                  "excluding_mosaic_holding_period_return_difference": no_mosaic_period - other_period,
                                  "excluding_mosaic_jan31_to_feb1_return": no_mosaic_feb_first,
                                  "excluding_mosaic_jan31_to_feb1_return_difference": no_mosaic_feb_first - other_feb_first})
        feb_selection = selections.loc[selections.formation.eq(month_end) & selections.universe.eq("frozen") & selections.strategy.eq("momentum")]
        feb_picks = sorted(feb_selection.ticker)
        feb_end = pd.Timestamp("1996-02-29")
        feb_dates = early_dates[early_dates >= exit_date]
        bad_feb = [ticker for ticker in feb_picks if ticker not in early_ok or not early_ok.loc[feb_dates, ticker].all()]
        early_sensitivity.update({"feb_rebalance_selected_count": len(feb_picks), "feb_price_or_known_tradeability_failures": bad_feb})
        if not bad_feb:
            feb_remainder = equal_weight_period(early_prices[feb_picks], exit_date, exit_date, feb_end)
            feb_base = (1 + base_feb_first) * (1 + feb_remainder) - 1
            feb_alternative = (1 + other_feb_first) * (1 + feb_remainder) - 1
            months = len(pd.period_range("1996-02", "2024-12", freq="M"))
            early_sensitivity.update({"feb1_to_feb29_common_return": feb_remainder,
                                      "base_february_return": feb_base, "alternative_february_return": feb_alternative,
                                      "february_return_difference": feb_alternative - feb_base,
                                      "illustrative_full_sample_months": months,
                                      "illustrative_annualized_mean_difference_if_other_months_unchanged": 12 * (feb_alternative - feb_base) / months})

    outlier_summary = relevant.groupby(["universe", "strategy"]).agg(
        flagged_selected_observations=("ticker", "size"),
        source_dividend_or_split_on_date=("source_dividend_or_split_on_date", "sum"),
    ).reset_index()
    derived_inputs = ["data_audit_results.json", "missing_member_price_days.csv", "return_outliers_over_25pct.csv", "yahoo_backfill_results.json"]
    summary = {"snapshot": "snapshot-2026-11", "roster_date": str(frozen_date.date()), "formation_months": len(formations),
               "derived_input_sha256": {name: sha256(OUTPUT / name) for name in derived_inputs},
               "selection_rows": len(selections), "missing_selection_rows": len(missing_hits),
               "missing_selected_distinct_events": len(missing_hits.drop_duplicates(["ticker", "formation", "universe", "strategy"])),
               "missing_by_strategy": missing_hits.groupby(["universe", "strategy"]).size().rename("missing_member_day_selection_overlaps").reset_index().to_dict("records"),
               "identity_mapping": mapping.to_dict("records"), "outliers_selected": outlier_summary.to_dict("records"),
               "early_sensitivity": early_sensitivity,
               "method": "Ex-ante monthly selected names; no order, cash, merger, cost or full portfolio simulation. Live no-trade and exit evidence is provisional. Source labels are used as provisional deterministic tie-breakers."}
    missing_hits.to_csv(OUTPUT / "impact_missing_selections.csv", index=False)
    cases.to_csv(OUTPUT / "impact_halt_case_selections.csv", index=False)
    mapping.to_csv(OUTPUT / "impact_identity_mapping.csv", index=False)
    relevant.to_csv(OUTPUT / "impact_selected_return_flags.csv", index=False)
    (OUTPUT / "impact_diagnostics.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
