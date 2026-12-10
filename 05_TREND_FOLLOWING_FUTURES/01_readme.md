# 05 — Diversified futures trend following

**Goal and method.** Simulate one EMA-filtered breakout rule across 15 candidate futures markets with staggered eligibility, risk sizing, costs, and cash collateral. The [notebook](01_main.ipynb) compares it with MSCI World Net Return USD and SG Trend, and includes sensitivity and attribution.

**Findings.** The updated [audit](NOTES/trend_following_futures_audit.md) records 9.39% simulated CAGR versus 7.20% for the equity index on the risk-ready daily comparison. The saved common-month comparison with SG Trend reports 0.72 correlation, with higher modeled volatility. Provider marks, gap exits, and modeled costs limit any implementation claim.

**Data and output.** The notebook uses pinned Panama-adjusted futures and related series from shared `data/trend_following_futures/`, plus shared managed-futures monthly returns. See [source research](NOTES/trend_following_futures.md) for the catalog and provenance. From the repository root:

```bash
python -m helpers.download_trend_following_data --validate-only
# If the futures catalog is missing:
python -m helpers.download_trend_following_data
```

The SG Trend panel uses `data/MANAGED_FUTURES_MONTHLY.CSV` from `python -m helpers.download_managed_futures_data`. Plots are inline; existing exports are in [OUTPUT/images/](OUTPUT/images/). [NOTES/](NOTES/) contains the strategy guide and article draft. The guide's `/images/notes/` URLs target website assets, not this repository.

**Agent handoff.** Treat adjusted levels as point series, not total-return indexes. Do not splice Yahoo continuations or feed futures into the positive-only ETF loader. Verify quote units, same-close timing, roll and collateral treatment, and gap exit assumptions before changing results. Record meaningful changes in [LOG.md](NOTES/LOG.md).
