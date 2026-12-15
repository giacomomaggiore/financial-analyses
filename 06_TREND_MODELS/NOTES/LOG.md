# Work log

## 2026-12-15 — Compare paired portfolio Sharpes

Replaced the pooled PSR/DSR cell with paired studentized circular-block-bootstrap Sharpe comparisons of all six 60/20/20 variants against 60/40, 100% equities and a rebalanced 60/20/20 equity/bond/cash control. Added individual two-sided 95% intervals and one-sided Romano–Wolf-style stepdown adjusted p-values across all 18 comparisons, with six-month primary and three-/twelve-month sensitivity blocks, 10,000 resamples per setting and seed 20261215. Documented assumptions and interpretation in [paired_sharpe.md](paired_sharpe.md). Reproduced 266 months, February 2002–March 2024, with input fingerprint `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d`; saved the new output only. Momentum vs 60/40: annualized Sharpe difference +0.1646, individual interval [0.0203, 0.3317], adjusted p 0.0940. No comparison rejects at 5% familywise in any displayed block setting. Four focused tests passed for the paired statistic, HAC estimate, stepdown algorithm and invalid inputs; notebook schema and syntax passed. The full trend test file ran 56 tests with one unrelated existing attribution-display error: the test expects a `long / total (%)` column absent from the current reporting cell. The adjustment excludes prior unrecorded trials and hindsight universe selection; in-sample simulated returns do not establish live performance.

## 2026-12-14 — Add probabilistic and deflated Sharpe ratios

Filled the two cells before Correlations with the methodology and results for six standalone strategies, six 60/20/20 variants, 60/40, and 100% equities. PSR uses a zero excess Sharpe hurdle; DSR uses a common pooled 14-trial hurdle of 0.1438 in monthly Sharpe units. Recomputed 266 USD monthly observations (February 2002–March 2024, input fingerprint `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d`), checked all rows against SciPy and the existing annualized Sharpe calculation, and verified rejection of short, gapped, and zero-volatility samples. Saved only the new table. The hurdle assumes independent trials and does not account for unreported research trials or the hindsight-selected universe; neither statistic adjusts for serial dependence.

## 2026-12-13 — Combine rolling correlation charts

Combined the six rolling equity correlations into one chart with distinct colors and a legend; the correlation calculations and heatmap are unchanged. Validated the chart with synthetic monthly returns; no market-data backtest was rerun. Rerun the correlation cell to refresh its plots.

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

## 2026-12-12 — Implement trend and portfolio comparisons

Implemented six common-date futures simulations, weekly next-close execution, Fed collateral, configurable futures trading/roll costs, 100% equities, quarterly 60/40 and six 60/20/20 portfolios, monthly metrics, and one-, three- and five-year rolling charts and tables. The trend sleeve scales standalone returns; it is not a separately sized whole-contract account. Used the approved ten-market basket and project 05 futures conventions, official MSCI World net USD, Curvo WGBI USD-unhedged and lagged FRED Fed funds. Sources and transformations are linked from the brief.

Executed all current notebook code cells against the local files on 2026-12-12: common returns February 2002–March 2024, risk-ready from 2002-01-14. The SHA-256 of sorted `filename SHA-256` lines for the 23 selected input files was `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d`; the notebook prints the same fingerprint on each run. Outputs were displayed during validation but not saved in the notebook. All 44 futures and trend-model tests passed, including next-close P&L, costs and quarterly rebalancing. Found 13 months with different futures and equity month-end marks and daily gross futures notional peaks around 45–60 times standalone NAV. The latter has no modeled margin or financing constraint and substantially limits practical interpretation; liquidity, independent market calendars, asynchronous marks and roll executions remain unverified. No leverage cap was introduced without approval.

## 2026-12-12 — Inspect peak gross exposure

Re-ran the current simulations with a temporary diagnostic recording positions at each strategy's maximum gross-notional-to-NAV ratio. Directional change peaked at 60.47 times NAV on 2021-01-27, including 50.29 times from ZT alone. At that fixed ratio, the 0.20%-of-gross annual roll-cost assumption would equal approximately 12.1% of NAV per year; exposure and NAV vary, so this is not the actual annual cost. Gross notional is not the same as risk or borrowed capital, but the absent margin and financing constraints make the simulated peak unsuitable as evidence of feasible execution. No notebook parameters or results were changed.

## 2026-12-12 — Diagnose peak exposure and costs

Replayed the same input snapshot and captured the 2021-01-26 directional-change order and 2021-01-27 fill. The 63-common-session ZT point-volatility estimate was 0.01620 points per day, or 0.233% annualized relative to the active quote, versus a 0.811% median in 2010–2019. The one-year equity target was 28.73%; ten active inverse-volatility positions were scaled to signed-basket risk without a gross or per-market cap. Estimated signed-basket risk of 2.612 standardized daily units versus 3.162 under independent equal-risk markets further increased the scale. The order was 192 ZT contracts; substituting a 10% target at the same close and NAV produced 67, a sizing-only comparison rather than a new backtest. Doubling the point value halved the order to 96 contracts, preserving notional at this observation, so a simple duplicated multiplier is not the cause.

On 2021-01-27, ZT reversed from 147 short to 192 long. The assumed 5 bp one-way cost charged $37,454 for ZT and $38,867 across all markets; other P&L was −$17,942, roll drag $216 and cash +$2. NAV fell from $900,709 to $843,687 before reporting the 60.47× gross ratio. The approximate $110 ZT cost per contract is a modeling assumption, not verified execution friction. The sum of daily trading-cost/prior-NAV ratios was 49.88% in 2020 and 53.02% in 2021, of which ZT represented 37.73 and 44.32 percentage points; these sums are not compounded annual returns. In the same 63 common changes, Yahoo ZT price-move standard deviation was 0.01767 versus 0.01620 for the adjusted provider, with 0.934 correlation. The chains need not be identical and this does not validate executable prices or the cost model. No backtest settings or results changed; transaction and roll-cost calibration, volatility-floor/cap choices and margin policy remain open.
## 2026-12-12 — Test risk-share definitions and sizing limits

On the 2021-01-26 directional-change order, the 192 ZT contracts represented 47.10 times decision NAV. With the 63 close-to-close USD point moves and rounded target contracts, ZT accounted for 14.61% of signed Euler portfolio volatility (ES: 24.80%, CL: -9.18%), 10.76% of summed standalone volatilities, or 41.36% of portfolio volatility **without** covariance credit in its numerator. These are different limits. A 20% Euler rule does not directly flag this ZT position; a standalone risk limit relative to the target can bind but does not guarantee a gross-notional bound.

Temporary paired replay of the same 266-month USD sample and original costs: cap the annual equity target at 12%, then clip each whole-contract order to 2 times decision NAV of gross notional, then shrink the basket to at most 5 times gross, truncating toward zero without levering back up. No 20% risk-share cap was included. Across all six models, peak observed close gross moved from 45.46–60.47 times to 5.21–5.29 times (next-close fills and NAV changes); monthly maximum drawdowns ranged from -29.19% to -22.26% for momentum, EMA, Donchian and regression, -57.20% for Kalman and -71.58% for directional change. Bundled in-sample diagnostic, not attribution, proof of margin sufficiency, or a selected optimum. No baseline parameters changed.

Public comparisons: [Man AHL's speed study](https://www.man.com/insights/need-for-speed-trend-following) equalizes asset-class risk in a 50-market research portfolio; [AQR Managed Futures](https://funds.aqr.com/funds/alternatives/aqr-managed-futures-strategy-fund) describes a broader universe and reports class volatilities normalized by their sum; [DUNN WMA](https://dunncapital.com/) describes a portfolio VaR target recalibrated daily. These disclosures do not supply comparable live single-market limits. Before adoption, isolate the constraints, model Treasury DV01, stress losses and margin liquidity, calibrate turnover costs per contract, and validate on untouched data.

## 2026-12-12 — Compare sizing and cap algorithms on the peak order

Compared continuous target sizing followed by whole-contract truncation at the 2021-01-26 directional-change decision. Held the same ten signals, common-close data, active prices, point values, and $900,708.98 pre-fill trend NAV fixed. Gross multiples are at decision marks; risk is estimated from the historical P&L of those fixed, rounded contracts, not subsequently realized strategy volatility. The 63- and 252-observation ZT per-contract standard deviations were $32.40 and $129.95 per day. This is a one-order sensitivity, not a new full-sample run.

| Policy | ZT contracts | ZT gross/NAV | Basket gross/NAV | 63-day annualized risk | 252-day annualized risk |
|---|---:|---:|---:|---:|---:|
| Original | 192 | 47.10x | 56.68x | 26.51% | 57.96% |
| 12% target ceiling only | 80 | 19.63x | 23.30x | 9.51% | 24.18% |
| Original target; clip each market at 2x, then scale total to 5x | 3 | 0.74x | 4.28x | 10.06% | 11.95% |
| 12% ceiling; clip each at 2x, then scale total to 5x | 6 | 1.47x | 4.19x | 6.44% | 9.71% |
| 12% ceiling; uniform scaling to satisfy both limits | 8 | 1.96x | 1.96x | 0.46% | 1.83% |
| 12% ceiling; max of fast/slow per-market and basket risk, no notional cap | 20 | 4.91x | 7.42x | 7.39% | 9.85% |

Read [Moskowitz, Ooi and Pedersen](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum), [Hurst, Ooi and Pedersen](https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing), [Harvey et al.](https://www.man.com/insights/the-impact-of-volatility-targeting), [Richard and Roncalli](https://arxiv.org/abs/1902.05710), and [Boyd et al.](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) alongside the public manager disclosures above. [SEC Rule 18f-4](https://www.law.cornell.edu/cfr/text/17/270.18f-4) and the [FSB margin-liquidity recommendations](https://www.fsb.org/2024/12/liquidity-preparedness-for-margin-and-collateral-calls-final-report/) illustrate VaR, duration-normalized notional and collateral-liquidity controls; neither establishes a 2x/5x rule for this strategy. The next comparison should isolate sizing and limit algorithms, then check feasible whole-contract allocations, daily breaches, turnover and margin stresses. No notebook settings or saved outputs changed.

## 2026-12-12 — Explain portfolio risk contributions

Added notebook notes distinguishing standalone volatility, covariance-based contributions, and per-market versus basket gross limits, with a three-position example and the previously reproduced ZT diagnostic. Clarified that covariance-risk and notional caps are not implemented. Verified the numerical example, notebook JSON and unchanged code cells; no backtest or result changed. Estimates and the feasibility of any limits remain subject to the earlier caveats.

## 2026-12-12 — Define sizing volatility

Added formulas for signed per-contract P&L, standalone volatility and basket volatility alongside the existing covariance contribution and risk-share formulas. Defined daily USD units, annualization and the fixed-position estimation window; no code or backtest results changed.

## 2026-12-12 — Implement six-class risk budgeting

Replaced equal market standalone-risk sizing with inverse-volatility sizing within six classes and equal covariance risk contributions across active classes before constraints. Flat markets are excluded; if a class is entirely flat, its share is redistributed equally to active classes. Decision-time targets use existing trailing equity volatility, round toward zero, clip each market to 2 times trend NAV, and scale gross to 5 times NAV; a final risk check never scales upward. Giacomo chose market clipping over uniform scaling when limits bind, accepting unequal class risk shares. Daily checks queue risk reductions for the next common close, while full signal rebalancing remains weekly. The notebook now reports exposure breaches and post-cap class-risk deviations; added the conversation's source list before the introduction and replaced outdated sizing commentary. Project 06 alone was changed.

Executed the notebook cells against the previously recorded `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d` input snapshot: 266 common monthly returns, February 2002–March 2024, risk-ready from 2002-01-14. The inline outputs were not saved. A replay showed peak closing gross of 5.22–5.30 times NAV and single-market peaks of 2.07–2.13 times NAV; the next-close policy cannot prevent temporary breaches. Caps and rounding caused maximum individual class-share deviations from target of 31.7–56.2 percentage points across the six signals. These are in-sample diagnostics, not validated implementation results. All 45 futures and trend-model tests passed, including equal signed class contributions, flat-class redistribution, limits and delayed breach reduction. Exchange-session coverage, contract-level transaction costs, intraday exposure, leverage costs, margin liquidity and true execution remain unverified.

## 2026-12-12 — Explain implementation and expand chart benchmarks

Added two notebook Markdown cells describing data validation, signal and risk sizing, flat and invalid-input cases, decision and fill timing, costs, daily limit checks, portfolio construction and trading limitations. Added 60/40 to the standalone trend growth chart and each corresponding rolling-return chart; the portfolio charts already showed both benchmarks. Verified all eight chart legends using synthetic monthly returns and checked the existing portfolio implementation tests and notebook JSON. The saved reporting-cell output was already interrupted and was preserved; rerun the notebook to refresh it. No market-data replay or new performance results were produced.

## 2026-12-13 — Add strategy correlations

Added an eight-series monthly USD Pearson-correlation heatmap and six 12-month rolling correlations of each standalone trend strategy with equities. Correlations use a complete consecutive common-month sample; zero-variance windows remain undefined. Executed all notebook code against input fingerprint `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d`: February 2002–March 2024, 266 returns, an 8-by-8 matrix and six rolling series. Previous saved notebook outputs were preserved; the new plots require running the new cell. All 47 futures tests passed, including synthetic checks of perfect positive/negative correlations, missing months and undefined constant-series correlations. Thirteen month-end valuation dates differ between equities and futures, limiting correlation interpretation.

## 2026-12-13 — Remove one portfolio chart

Removed only the five-year portfolio rolling-return chart; retained the five-year strategy chart and all rolling tables. A focused synthetic chart test passed. No backtest was rerun or performance results changed; rerun the reporting cell to refresh its saved output.

## 2026-12-13 — Fix rolling-window parameter

Changed the configured five-year rolling window from an integer to a one-element tuple so the reporting loop can iterate over it. Validated the configured window and rolling calculation with synthetic monthly returns and a focused chart regression test; no market-data backtest was rerun. Saved reporting output still contains the earlier error and must be refreshed by rerunning the parameter and reporting cells.

## 2026-12-13 — Review signal performance and equity diversification

Replayed all notebook code from the repository root on the pinned `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d` snapshot (266 USD monthly returns, February 2002–March 2024). Compared daily standalone drawdowns, rolling and downside equity relationships, selected stress episodes, two equal-length subsamples, and a 60/20/20 equities/bonds/cash control with the same quarterly resets. Momentum led full-sample CAGR; Donchian had the smallest standalone daily drawdown. Every trend blend reduced full-sample monthly maximum drawdown versus 60/40, but none beat 60/40 in February–March 2020. The signal-family effect remains confounded with effective speed and mediated by exposure and trading costs; matched-speed, cost attribution and out-of-sample tests remain open. No notebook code or outputs were changed during this review.

## 2026-12-13 — Add attribution and trading diagnostics

Recorded per-strategy long and short futures P&L, cash interest, trading and roll costs, sign-transition entries, market-level fills, traded notional and daily contract totals. Reported cumulative contributions reconciled to NAV, annualized turnover and daily position medians over the common monthly comparison sample; the definitions and limitations are beside the tables. Added the requested dynamic final performance and diversification summary. Re-executed the full notebook on the `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d` snapshot and saved only the two new outputs; earlier outputs were preserved. The final table reproduces the previously reported rounded results. All 50 project 06 tests passed, including reversal, resizing, anchor-period, attribution and summary checks. An additional unrelated project 05 test, `test_summary_episode_average_includes_unrecovered_drawdown`, failed (-0.15 versus -0.25); it was not changed. Simulated roll drag is not an observed roll transaction; contract totals combine instruments with different sizes.

## 2026-12-13 — Add long and short shares of net return

Added long and short cumulative contributions divided by signed total return to the attribution table. Negative totals reverse the signs; zero totals are undefined. Re-executed the notebook on the pinned `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d` snapshot, verified the existing displayed contributions, and refreshed only the attribution output. Focused tests cover positive, negative and zero totals. No market-data assumptions changed.

## 2026-12-13 — Align project filenames

Renamed the notebook and guide to match project 06 and updated links and test paths, preserving existing edits. Verified notebook JSON and project links. The trend test suite passed using an existing Jinja installation; the shared environment lacks Jinja. The analysis was not rerun.

## 2026-12-13 — Explain implementation cell

Added line-by-line comments and function rationales to the data-loading, simulation and reporting implementation cell. Verified all 263 code lines have explanations, the executable AST is unchanged, the notebook schema and code compile, and all 51 trend-following tests pass. Existing outputs were preserved; no market-data backtest was rerun.

## 2026-12-13 — Declare styling dependency

Added Jinja2 to the shared requirements after reproducing the final table's missing-dependency error with the traceback's Python 3.12 interpreter. Verified formatted Styler HTML using Jinja2 3.1.6 in an isolated session directory; the shared environment was not modified. Install the updated dependency into the notebook kernel and rerun to refresh the saved error output. The analysis was not rerun. Pip also reported pre-existing Streamlit dependency conflicts in the interpreter environment.

## 2026-12-14 — Style notebook tables

Applied the final summary's pandas Styler display to the exposure, risk-share, monthly statistics, rolling-return, attribution and trading tables, preserving their existing numeric precision and displaying missing values as an em dash. Verified rendered formatting and counts with synthetic inputs; 51 of 52 trend tests passed. The signed-attribution-share test failed before and after this change because the current notebook no longer creates those columns. The analysis was not rerun; existing saved outputs must be refreshed by rerunning the notebook.
