# Work log

## 2026-12-10 — Implement signal and sizing functions

Added shared parameters, six close-time signal functions, input validation, and covariance-aware inverse-volatility sizing for one market or an aligned basket. The agreed baseline rejects gaps over seven calendar days and rounds whole contracts toward zero; targets and signals are not executions. The Kalman and directional-change baselines use 63 prior point changes; the OLS threshold and Kalman variance ratios are illustrative. Compared the Kalman filter with an independent statsmodels filter and added focused tests for warm-up, causality, state, risk scaling, rounding, and invalid input. On the pinned ten-market snapshot through 2024-03-28, a common-close smoke test with a fixed 10% target found all six functions risk-ready from 2002-08-13; no trades or performance results were saved. Exchange calendars, asynchronous-mark effects, common eligibility, the basket choice, and the target/execution/cost assumptions remain open. Data loading and backtesting are not implemented.

## 2026-12-10 — Streamline notebook Markdown

Reorganized the research design, signal explanations, and data overview into concise bullets. Removed references to earlier implementation choices while preserving current assumptions, unresolved decisions, signal equations, data provenance, and limitations. The notebook code and results were not changed; validated the JSON, signal equations, data table, and volatility-target tests. No new research results.

## 2026-12-10 — Explain universe and FX treatment

Added the trading/P&L currency and selection rationale to the notebook's data table and clarified that all ten proposed contracts, including 6J and 6B, already have USD point P&L. Checked project 05's contract specifications and the local USD-per-EUR, USD-per-GBP, and USD-per-JPY spot files; no spot FX conversion is needed for the proposed futures basket. The basket remains provisional; liquidity, FX needs for other instruments, and benchmark coverage remain to be verified. No implementation changed.

## 2026-12-10 — Document the provisional contracts

Filled the notebook's data overview with the ten provisional markets, provider IDs, first local adjusted-series observations, quote units, and USD point values from project 05. Distinguished series inception from contract launch and documented ES backfill and provider-selected CL and ZS chains. Validated the table against the local manifest and project 05 contract specifications and parsed the notebook JSON. Contract selection and liquidity review remain open; no code changed.

## 2026-12-10 — Revise universe requirement

Changed the brief and notebook from reusing all 15 candidate markets to selecting ten commonly traded futures from project 05 with at least 20 years of evaluation after warm-up. Proposed `ES`, `ZT`, `ZN`, `6J`, `6B`, `CL`, `NG`, `GC`, `HG`, and `ZS`; approval and a liquidity criterion remain open. Ran project 05's data audit and inspected candidate gaps: these ten share eligible marks with the equity index from 2001-07-31 to the snapshot end, 2024-03-28, and have no greater-than-seven-calendar-day gaps in 2004-03-26 to 2024-03-28. `6E` and `LE` have such gaps during that period. These checks do not establish executable marks, complete session coverage, signal readiness, or liquidity. No implementation changed.

## 2026-12-10 — Audit data and sizing readiness

Documented reuse of project 05's local 15-market inputs, USD point values, and volatility sizing calculation in the brief and notebook Markdown. Ran project 05's existing input audit against the local files (futures through 2024-03-28) and passed 29 existing futures tests. No implementation changed. The target convention, common evaluation window, signal parameters, and execution details remain open.

## 2026-12-10 — Explain rolling regression

Expanded the rolling-regression definition with its fitted line, residuals, slope, standard error, threshold, and limitations. This clarifies the proposed signal without changing behavior. Validation: notebook JSON and cell structure checked. The standard-error method and threshold remain unspecified before implementation; the comparative backtest remains unimplemented.

## 2026-12-10 — Explain Kalman trend terms

Expanded the Kalman trend section with plain-language definitions and intuition for each equation term, including the filtered slope, signal sign, and noise variances. This makes the model's assumptions and sign-only output clearer; no model behavior or results changed. Validation: notebook JSON parsed successfully. No unresolved findings.

## 2026-12-10 — Project layout migration

Moved the research notebook and updated its benchmark design reference and existing test path. Volatility-target tests still pass. The comparative backtest remains unimplemented; no performance results were added.

## 2026-12-10 — Explain notebook code

Added function docstrings and line-by-line comments to explain the calculations, signal intuition, and input checks. Verified code syntax, annotation coverage, unchanged executable AST apart from docstrings, and 16 focused tests. Notebook schema validation was unavailable because `nbformat` is not installed; no analysis was rerun and no results changed.

## 2026-12-11 — Explain position sizing

Explained inverse-volatility sizing, equal standalone risk, correlations, and the implementation differences from project 05 in the position-sizing Markdown cell. No calculations or results changed; validated notebook JSON and the edited cell.
