# 03 — Global 90/60 and managed futures

**Goal and method.** Compare two-thirds NTSG-inspired 90/60 core plus one-third managed futures against 60/40 and developed-market equities. The [notebook](01_main.ipynb) has quarterly rebalancing, trading costs, USD and unhedged EUR panels, drawdowns, rolling statistics, and a paired block bootstrap.

**Findings.** In the saved January 1990–August 2026 USD run, the model returned 7.51% CAGR at 10.35% volatility versus 6.63% and 9.94% for 60/40. The 12-month-block interval for the CAGR advantage includes zero. Those are historical trade-offs, not Pareto dominance. The long history includes proxies; it was not historically investable as a set of ETFs.

**Data and output.** Edit the parameters cell and Run All. The default uses BTOP50 before SG CTA and observed DBMF when available. The 2000/SG CTA and 1985/AQR starts are optional, as is the 2/20 gross-up (off by default). Review [the assumption audit](NOTES/realistic_backtest.md) and [source research](NOTES/pareto_superiority_90_60.md) before refreshing shared `data/` from the repository root:

```bash
python -m helpers.download_managed_futures_data
python -m helpers.download_implementation_data
```

Tables are inline. [OUTPUT/](OUTPUT/) holds chart exports and a dated, separate [daily approximation](OUTPUT/research_2026-11-09/), with its original research inputs and manifests. It is not an input to the monthly notebook.

**Agent handoff.** Keep source validation and CTA high-water marks independent of the comparison start date. Audit financing, currency exposure, proxy-to-actual transitions, and cost double-counting. Use the executable configuration as the source of truth, not the [published article](https://giacomomaggiore.com/blog/20-pareto-superiority-model-portfolio) or historical charts. Record meaningful changes in [LOG.md](NOTES/LOG.md).
