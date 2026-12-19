# Project Log

## 2026-12-19

- Recorded the agreed European-call comparison: daily Black–Scholes delta, deep hedging, and linear signature hedging, with controlled simulation followed by held-out SPY replay.
- Inspected the prior notebooks and confirmed that the local SPY input contains adjusted closes, not option quotes. The replay is therefore scoped to a synthetic call.
- Removed the optional transaction-cost sensitivity; both experiments will exclude transaction costs.
- Documentation only; no notebook was run. The exact contract parameters and historical split remain to be specified before evaluation.

### Heston-only revision

- Replaced the previous simulation and delta benchmark with Heston throughout the project brief, as requested. Both experiments remain frictionless.
- Distinguished model delta from a minimum-variance hedge and documented the need for causal variance estimates and explicit risk-neutral pricing assumptions in the SPY replay.
- Documentation only; no notebook was run. The information set, Heston parameters, contract terms, and historical split remain open.

### Variance tests and methods guide

- Recorded the agreed comparison of true variance, estimated variance on the same simulated paths, and estimated variance in held-out historical replay. The replay will use hedges trained on simulations calibrated before the holdout.
- Added a concise guide to the finance, learning methods, premium sensitivity, replay, and interpretation so the experimental choices and their limitations are explicit.
- Documentation only; no notebook was run. Contract terms, sample dates, calibration, risk-neutral pricing assumptions, and the causal variance estimator remain open.

### Monte Carlo pricing and delta

- Recorded risk-neutral Monte Carlo as the agreed approach for Heston premiums and delta, and added pricing, delta, variance-estimation, and learning formulas to the methods guide.
- Distinguished shared premium error, delta-estimation error, and Heston discretization from daily rebalancing. The variance estimator, numerical scheme, delta estimator, and pricing parameters remain open.
- Documentation only; no notebook was run and no numerical results were produced.

### Contract and sample decisions

- Recorded the 21-session at-the-money call, the 1993-2019 calibration and 2020-2026 holdout dates, the 21-return rolling variance estimate, and normalized-error RMSE.
- Documented the assumed risk-neutral variance parameters, the agreed initial Monte Carlo pilot, and PyTorch approval. These choices make the comparison reproducible without treating model premiums as option quotes.
- Documentation only; no notebook was run or dependency installed. Physical calibration, cash rate and time convention, data provenance, discretization, and final numerical budget remain open.

### Pilot design decisions

- Recorded moment-matching calibration with fixed physical $\kappa=2$ per year, lag-21 targets, and minimal fit and stability checks; documented the risk of weak identification.
- Specified zero cash rate, 252-session years, full-truncation Euler variance, log-price updates, pathwise Monte Carlo delta with a finite-difference check, and variance initialization and premium rules.
- Recorded the different learned-rule inputs, simulation-only model selection, historical window schedule, downside and turnover definitions, and removal of risk-neutral sensitivity testing.
- Documentation only; no notebook was run. Inspected the local SPY snapshot and counted 80 complete historical windows with 14 unused return intervals. Data provenance and distribution treatment, remaining calibration and training details, and final numerical budgets remain unresolved. No data or dependencies were changed.

### Exploratory notebook implementation

- Implemented and executed the educational Heston, neural and linear-signature hedging notebook, including causal rolling variance, independent simulated samples, frozen historical replay, paired errors, turnover and pricing/delta diagnostics. Explanatory Markdown gives the financial intuition, equations and limitations.
- Input: existing `data/SPY.CSV`, 8,475 prices from 1993-01-29 to 2026-09-30, SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Its provider and distribution treatment remain unverified; it is an adjusted-price proxy, not quoted option data. No shared data or dependencies were changed.
- Pilot: 2,048 training, 512 validation and 256 simulated test paths; three calibration starts; signature depths 1 and 2; neural widths 16 and 32; 512 training-pricing and 8,000 evaluation-pricing paths; 4,000 delta paths; four risk-neutral substeps per day. An initial 1,000-versus-8,000-path and daily-versus-quarter-day diagnostic informed the exploratory budgets. The notebook contains exact seeds, bounds and weighting.
- Validation: notebook executed top-to-bottom; self-financing, scaling, straight-line signature, causality, historical variance warm-up and pathwise-versus-finite-difference delta checks passed. The replay yielded 80 windows and 14 unused return intervals. Python 3.13, NumPy 2.4.6, pandas 3.0.3, SciPy 1.15.3 and PyTorch 2.12.0 were available; pandas emitted an existing numexpr-version warning.
- Unresolved: calibration starting points give different parameters, the selected neural checkpoint reached the 300-step limit, pricing and time-discretization checks do not establish convergence, and risk-neutral sensitivity was not tested. Historical outcomes had been inspected during design; comparisons are descriptive and exploratory, not a pristine blind test. The first full refined execution took about 99 seconds after calibration on this machine.

### Line-by-line notebook explanations

- Added explanatory comments to every code line and a purpose and logic overview before each function, without changing the analysis.
- Validated that each code cell's Python syntax tree, saved outputs, and metadata were unchanged. The notebook was not rerun; existing outputs remain dated evidence and the limitations above remain unresolved.
