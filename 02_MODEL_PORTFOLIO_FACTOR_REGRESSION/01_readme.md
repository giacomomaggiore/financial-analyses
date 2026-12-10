# 02 — Model portfolio factor regression

**Goal and method.** Explain realized monthly USD return exposures of the model portfolio, VT/BNDW 60/40, and VT. The [notebook](01_main.ipynb) fits an ETF-based economic model and Fama–French five factors plus momentum, with three-lag HAC standard errors.

**Findings.** The saved June 2019–September 2026 run reports 88 observations and model-portfolio $R^2$ of 0.960 in the economic regression and 0.863 in the Fama–French regression. Near-perfect ETF fits for the benchmarks are expected by construction, not independent validations. Coefficients are co-movements, not causal effects.

**Data and output.** The portfolio is reconstructed from shared price/proxy CSVs using [backtest helpers](../helpers/backtest.py); no run of project 01 is needed. The factor cell downloads the Ken French ZIP files at runtime. Tables display inline; put any exported results in [OUTPUT/](OUTPUT/).

**Agent handoff.** Preserve the common monthly sample, cash/excess-return conventions, and HAC setup. Check for benchmark regressors that mechanically reproduce the target before interpreting fit. Record meaningful changes in [LOG.md](NOTES/LOG.md).
