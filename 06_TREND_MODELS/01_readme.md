# 06 — Comparing trend signals

**Goal and method.** Compare time-series momentum, EMA crossover, Donchian breakout, rolling regression, Kalman trend, and volatility-adjusted directional change on the same futures basket, with the same sizing, execution, and costs. See the [research design and signal definitions](01_main.ipynb).

**Status and findings.** The notebook defines the six signals in prose and implements the volatility-target function. The full multi-signal backtest and benchmark comparisons are not implemented; there are no performance findings or exported results yet.

**Data and output.** The design names a pinned `pysystemtrade` dataset, a proposed fixed basket, and external equity, bond, and managed-futures benchmarks. Validate coverage and quote units against the shared `data/` before locking the universe. The proposed managed-futures benchmark references project 03's splice design, not its notebook output. Future exports belong in [OUTPUT/](OUTPUT/).

**Agent handoff.** Confirm the universe, evaluation window, benchmark inputs, and execution/cost assumptions with Giacomo before implementing the full run. Compare signals on common risk-ready dates with next-eligible execution and point P&L. Check that a fixed target needs no equity history, equity-matched sizing excludes the rebalance day, and missing sessions are not imputed. Existing cases are in [test_trend_following_data.py](../tests/test_trend_following_data.py). Record meaningful changes in [LOG.md](NOTES/LOG.md).
