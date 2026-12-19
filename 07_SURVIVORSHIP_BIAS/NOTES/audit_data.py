import argparse
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from french_data import read_french


parser = argparse.ArgumentParser(description="Audit the S&P 500 snapshot and supplemental data.")
parser.add_argument("inputs", type=Path, help="Directory containing snapshot, supplement, and french inputs")
ROOT = parser.parse_args().inputs.resolve()
SNAPSHOT = ROOT / "snapshot"
SUPPLEMENT = ROOT / "supplement"
START = pd.Timestamp("1996-01-01")
END = pd.Timestamp("2024-12-31")


members = pd.read_parquet(SNAPSHOT / "members.parquet")
intervals = pd.read_parquet(SNAPSHOT / "membership_intervals.parquet")
snapshot_date = members.date.max()
roster = set(members.loc[members.date.eq(snapshot_date), "ticker"])
latest_before_price = members.loc[members.date.le("2026-10-30"), "date"].max()
roster_before_price = set(members.loc[members.date.eq(latest_before_price), "ticker"])
interval_roster = set(intervals.loc[(intervals.start <= snapshot_date) & (intervals.end.isna() | (snapshot_date < intervals.end)), "ticker"])

membership_mismatches = []
for date, group in members.groupby("date", sort=True):
    actual = set(group.ticker)
    expected = set(intervals.loc[(intervals.start <= date) & (intervals.end.isna() | (date < intervals.end)), "ticker"])
    if actual != expected or len(actual) != len(group):
        membership_mismatches.append({"date": str(date.date()), "snapshot_only": sorted(actual - expected)[:5], "interval_only": sorted(expected - actual)[:5], "duplicate_count": len(group) - len(actual)})

raw = pq.read_table(SNAPSHOT / "prices.parquet", columns=["date", "ticker", "adj_close", "close", "source"])
prices = raw.to_pandas(types_mapper=pd.ArrowDtype)
del raw
prices["ticker"] = prices.ticker.astype("category")
prices["source"] = prices.source.astype("category")
prices["date"] = pd.to_datetime(prices.date)
prices = prices.sort_values(["ticker", "date"], ignore_index=True)
duplicate_prices = int(prices.duplicated(["ticker", "date"]).sum())
bad_adjusted = int((prices.adj_close.isna() | (prices.adj_close <= 0)).sum())
bad_close = int((prices.close.isna() | (prices.close <= 0)).sum())
nonfinite_adjusted = int((~np.isfinite(prices.adj_close.to_numpy(dtype=float, na_value=np.nan))).sum())
weekends = int((prices.date.dt.dayofweek >= 5).sum())
price_min, price_max = prices.date.min(), prices.date.max()
source_counts = {str(k): int(v) for k, v in prices.source.value_counts().items()}

spy = prices.loc[prices.ticker.eq("SPY"), ["date", "adj_close"]].copy()
prior_dates = prices.loc[prices.ticker.isin(["AAPL", "IBM", "XOM"]) & prices.date.between("1994-01-01", "1994-12-31"), "date"].drop_duplicates().sort_values()
calendar = pd.DatetimeIndex(prior_dates).append(pd.DatetimeIndex(spy.loc[spy.date.between("1995-01-01", END), "date"]))
analysis_calendar = calendar[(calendar >= START) & (calendar <= END)]
if not calendar.is_unique or not calendar.is_monotonic_increasing:
    raise ValueError("SPY price calendar contains duplicates or is not sorted")

eval_prices = prices.loc[prices.date.between("1994-01-01", END), ["date", "ticker", "adj_close", "source"]].copy()
price_by_ticker = {str(ticker): group for ticker, group in eval_prices.groupby("ticker", observed=True, sort=False)}
returns = eval_prices.groupby("ticker", observed=True).adj_close.pct_change(fill_method=None)
outlier_mask = returns.abs() > 0.25
outliers = eval_prices.loc[outlier_mask, ["date", "ticker", "source"]].copy()
outliers["period_return"] = returns.loc[outlier_mask].to_numpy()
outliers.to_csv(ROOT / "return_outliers_over_25pct.csv", index=False)
gaps = []
missing_member_days = []
member_days = 0
for row in intervals.itertuples(index=False):
    end = row.end if pd.notna(row.end) else END + pd.Timedelta(days=1)
    expected = analysis_calendar[(analysis_calendar >= row.start) & (analysis_calendar < end)]
    if len(expected) == 0:
        continue
    member_days += len(expected)
    stock = price_by_ticker.get(str(row.ticker))
    observed = pd.DatetimeIndex([]) if stock is None else pd.DatetimeIndex(stock.date)
    missing = expected.difference(observed)
    if len(missing):
        gaps.append({"ticker": str(row.ticker), "missing_days": len(missing), "examples": [str(x.date()) for x in missing[:5]]})
        missing_member_days.extend({"ticker": str(row.ticker), "date": str(day.date())} for day in missing)
pd.DataFrame(missing_member_days, columns=["ticker", "date"]).to_csv(ROOT / "missing_member_price_days.csv", index=False)

prices_monthly = eval_prices.loc[eval_prices.date.isin(calendar.to_series().groupby(calendar.to_period("M")).max().values)].copy()
price_lookup = set(zip(prices_monthly.ticker.astype(str), prices_monthly.date))
known_no_trade = pd.read_csv(SUPPLEMENT / "no_trade_days.csv", parse_dates=["date"])
known_no_trade = known_no_trade.loc[known_no_trade.date.between("1994-01-01", END)]
known_no_trade_pairs = set(zip(known_no_trade.ticker, known_no_trade.date))
endpoints = calendar.to_series().groupby(calendar.to_period("M")).max()
formations = endpoints.loc["1995-12":"2024-11"]
coverage = []
for period, formation in formations.items():
    historical = set(intervals.loc[(intervals.start <= formation) & (intervals.end.isna() | (formation < intervals.end)), "ticker"])
    for name, pool in [("historical", historical), ("frozen", roster)]:
        for strategy, first_period, last_period in [("momentum", period - 12, period - 1), ("reversal", period - 1, period)]:
            if first_period not in endpoints.index or last_period not in endpoints.index:
                raise ValueError(f"Insufficient calendar lookback for {period}")
            a, b = endpoints.loc[first_period], endpoints.loc[last_period]
            valid = [ticker for ticker in pool if (ticker, a) in price_lookup and (ticker, b) in price_lookup]
            flagged = [ticker for ticker in valid if (ticker, a) in known_no_trade_pairs or (ticker, b) in known_no_trade_pairs]
            coverage.append({"month": str(period), "universe": name, "strategy": strategy, "roster_count": len(pool), "endpoint_coverage": len(valid), "live_no_trade_endpoint_flags": len(flagged)})
coverage = pd.DataFrame(coverage)
coverage.to_csv(ROOT / "signal_endpoint_coverage.csv", index=False)

supp = pd.read_csv(SUPPLEMENT / "no_trade_days.csv", parse_dates=["date"])
supp_eval = supp.loc[supp.date.between(START, END)].copy()
price_keys = eval_prices.set_index(["ticker", "date"])[["adj_close", "source"]]
supp_keys = pd.MultiIndex.from_frame(supp_eval[["ticker", "date"]])
supp_lookup = price_keys.reindex(supp_keys)
supp_present = supp_lookup.adj_close.notna()
supp_source = supp_lookup.source.astype(str).value_counts().to_dict()
supp_eval["snapshot_price_present"] = supp_present.to_numpy()
supp_eval["snapshot_source"] = supp_lookup.source.astype("string").to_numpy()
supp_eval.to_csv(ROOT / "no_trade_reconciliation.csv", index=False)
snapshot_carried = set(zip(eval_prices.loc[eval_prices.source.eq("carried-patch") & eval_prices.date.between(START, END), "ticker"].astype(str), eval_prices.loc[eval_prices.source.eq("carried-patch") & eval_prices.date.between(START, END), "date"]))
live_no_trade = set(zip(supp_eval.ticker, supp_eval.date))

exit_gaps = pd.read_csv(SUPPLEMENT / "exit_gaps.csv", parse_dates=["removed", "last_member_day", "last_trade", "next_trade"])
exit_gaps = exit_gaps.loc[exit_gaps.removed.between(START, END)]
exit_checks = []
for row in exit_gaps.itertuples(index=False):
    stock = price_by_ticker.get(row.ticker)
    subset = stock.loc[stock.date.between(row.last_trade, row.next_trade), ["date", "adj_close", "source"]] if stock is not None else pd.DataFrame()
    exit_checks.append({"ticker": row.ticker, "last_trade": str(row.last_trade.date()), "next_trade": str(row.next_trade.date()), "documented_change": row.change, "price_rows": [{"date": str(x.date.date()), "adjusted_close": float(x.adj_close), "source": str(x.source)} for x in subset.itertuples(index=False)]})

daily = read_french(ROOT / "french" / "F-F_Research_Data_Factors_daily_CSV.zip", 8)
factors = read_french(ROOT / "french" / "F-F_Research_Data_5_Factors_2x3_CSV.zip", 6)
momentum = read_french(ROOT / "french" / "F-F_Momentum_Factor_CSV.zip", 6)
months = pd.date_range("1996-01-01", "2024-12-01", freq="MS")
missing_daily = analysis_calendar.difference(daily.index)
extra_daily = daily.loc[START:END].index.difference(analysis_calendar)
missing_factor_months = months.difference(factors.index)
missing_momentum_months = months.difference(momentum.index)
daily_eval = daily.loc[(daily.index >= START) & (daily.index <= END)]
monthly_daily_rf = (1 + daily_eval[4]).groupby(daily_eval.index.to_period("M")).prod() - 1
published_rf = factors.loc[START:END, 6].copy()
published_rf.index = published_rf.index.to_period("M")
rf_diff = monthly_daily_rf - published_rf

out = {
    "price_rows": len(prices), "price_tickers": int(prices.ticker.nunique()), "price_range": [str(price_min.date()), str(price_max.date())],
    "duplicate_price_rows": duplicate_prices, "invalid_adjusted_prices": bad_adjusted, "nonfinite_adjusted_prices": nonfinite_adjusted, "invalid_closes": bad_close, "weekend_price_rows": weekends, "source_counts": source_counts, "return_outliers_over_25pct_1994_2024": len(outliers),
    "membership_snapshot_count": int(members.date.nunique()), "membership_rows": len(members), "interval_rows": len(intervals), "snapshot_date": str(snapshot_date.date()), "roster_count": len(roster),
    "latest_snapshot_before_price_date": str(latest_before_price.date()), "roster_added_since_prior": sorted(roster - roster_before_price), "roster_removed_since_prior": sorted(roster_before_price - roster), "snapshot_vs_interval_roster_diff": {"snapshot_only": sorted(roster - interval_roster), "interval_only": sorted(interval_roster - roster)},
    "membership_snapshot_interval_mismatch_count": len(membership_mismatches), "membership_mismatch_examples": membership_mismatches[:10],
    "analysis_spy_days": len(analysis_calendar), "spy_range": [str(spy.date.min().date()), str(spy.date.max().date())], "analysis_member_days": member_days, "missing_member_price_days": int(sum(x["missing_days"] for x in gaps)), "missing_member_price_securities": len(gaps), "missing_member_price_examples": gaps[:20],
    "formation_months": len(formations), "coverage_summary": {
        f"{universe}/{strategy}": {f"{column}_{stat}": int(getattr(group[column], stat)()) for column in ["roster_count", "endpoint_coverage", "live_no_trade_endpoint_flags"] for stat in ["min", "max"]}
        for (universe, strategy), group in coverage.groupby(["universe", "strategy"])
    },
    "zero_coverage_months": coverage.loc[coverage.endpoint_coverage.eq(0)].to_dict("records"),
    "supplement_no_trade_eval_rows": len(supp_eval), "supplement_no_trade_prices_present": int(supp_present.sum()), "supplement_no_trade_prices_absent": int((~supp_present).sum()), "supplement_no_trade_snapshot_source_counts": supp_source, "snapshot_carried_rows_eval": len(snapshot_carried), "snapshot_carried_missing_from_live_no_trade": len(snapshot_carried - live_no_trade), "supplement_exit_gap_checks": exit_checks,
    "factor_daily_range": [str(daily.index.min().date()), str(daily.index.max().date())], "factor_monthly_range": [str(factors.index.min().date()), str(factors.index.max().date())], "momentum_range": [str(momentum.index.min().date()), str(momentum.index.max().date())],
    "missing_spy_calendar_rf_days": len(missing_daily), "extra_rf_calendar_days": len(extra_daily), "extra_rf_calendar_examples": [str(x.date()) for x in extra_daily[:10]], "missing_rf_examples": [str(x.date()) for x in missing_daily[:10]], "missing_ff5_months": [str(x.date()) for x in missing_factor_months], "missing_momentum_months": [str(x.date()) for x in missing_momentum_months],
    "rf_monthly_difference_abs_max": float(rf_diff.abs().max()), "rf_monthly_difference_max_month": str(rf_diff.abs().idxmax()), "rf_monthly_difference_mean": float(rf_diff.mean()),
}
(ROOT / "audit-results.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
