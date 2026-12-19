# S&P 500 survivorship bias

## Status

Research design agreed on 19 December 2026. Inputs were downloaded, audited, and normalized into [data/07_survivorship_bias/](../data/07_survivorship_bias/) on the same date; **the project is not yet ready for the agreed backtest**. See [DATA_AUDIT.md](NOTES/DATA_AUDIT.md) for input quality and [DATA_IMPACT.md](NOTES/DATA_IMPACT.md) for provisional selection-overlap and sensitivity diagnostics. No complete portfolio backtest or full-sample performance results have been produced.

## Investment question

How much do historical strategy results change when the eligible universe is the S&P 500's frozen November 2026 roster rather than its historical, point-in-time constituents?

Apply the same predeclared strategy and trading rules to both universes. For every comparison, calculate the signed gap as **frozen 2026 roster minus historical roster**. A positive gap means the frozen roster produced the larger statistic; a negative or inconclusive gap is also a valid result.

The frozen roster deliberately uses future information. Its effect combines the omission of former members with the early inclusion of future members; this two-universe design does not separately identify those effects. Differences in historical price availability and portfolio concentration can also affect the comparison and must be shown.

Do not tune a strategy to manufacture alpha or claim that the historical-universe rerun is an independent out-of-sample test. Selecting a winner on the frozen roster and rerunning it over the same dates would mix strategy selection with the roster effect. Statistical significance, PSR, and DSR do not remove membership look-ahead or establish a tradable edge.

## Scope and inputs

- **Period:** 1996–2024, inclusive, subject to verified data coverage. The source describes this as its better cross-checked historical window; that is a source claim, not this project's independent finding.
- **Currency and returns:** USD, dividend-adjusted total returns, after verifying the source's adjustment methodology. Do not assume an unverified adjusted-price series includes distributions.
- **Sampling and rebalancing:** daily prices and portfolio valuation; month-end signals, monthly rebalancing, and monthly observations for statistical inference.
- **Source:** [November 2026 snapshot](https://github.com/Johnbrick123/sp500-data/releases/tag/snapshot-2026-11) of [Johnbrick123/sp500-data](https://github.com/Johnbrick123/sp500-data/tree/snapshot-2026-11). Pin the `snapshot-2026-11` release assets as well as the code revision; the repository's live `data` release is refreshed and is not an equivalent immutable input.
- **Roster date:** the latest membership snapshot is 2026-11-03, with 503 labels. Use that same roster throughout the backtest, including for periods before its members joined the index, provided they existed and have usable prices. The source's membership accuracy still needs independent verification.
- **Signal history:** obtain earlier prices needed for signal formation, including before 1996, without presenting that history as evaluation returns. A stock's pre-membership prices may be used for its signal.
- **Cash and factors:** use the [Fama/French daily risk-free series](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library/f-f_factors.html), the [monthly five factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library/f-f_5_factors_2x3.html), and the separate [monthly momentum factor](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library/det_mom_factor.html). Record source versions, download dates, coverage, units, and known revisions. The library's risk-free source changes in June 2024; disclose this.
- **Descriptive benchmark:** SPY dividend-adjusted total return in USD over the same comparison dates. SPY is not substituted for the Fama/French market factor in the alpha regression.

### Data provenance and release limitations

The inspected `snapshot-2026-11` release lists `prices.parquet`, `members.parquet`, `membership_intervals.parquet`, `recycled_tickers.csv`, and `verification_report.txt`. It does **not** list the source's `no_trade_days.csv` or `exit_gaps.csv`. Their absence from this release is known; whether separately sourced evidence can be reconciled to the snapshot remains unverified.

Keep the pinned snapshot. Supplement it only with separately versioned halt, exit, and corporate-action evidence that can be reconciled to the pinned prices and membership. Record each supplement's source, retrieval date, version or hash, coverage, and reconciliation. A current live file is not automatically a November 2026 snapshot.

Before accepting a result:

1. Verify release assets, checksums, coverage, membership effective dates, and the frozen-roster date. Record the resolved code revision, download dates, asset hashes, and input snapshot.
2. Verify stable security identities, ticker changes and recycling, mergers, share classes, and continuity between membership and price records. Do not join unrelated companies because they reused a ticker.
3. Check dividend and split adjustments, return outliers, missing prices, halts, suspensions, exits, delistings, and acquisition consideration against available evidence.
4. Check SPY and factor coverage and align all return observations by date. Record the source, currency, return treatment, and limitations of every input.
5. Report reconciliation failures and material unresolved observations beside affected results. Never silently fill an unknown terminal return with zero or claim a clean comparison when material exits remain unresolved.

Store shared inputs under the repository's `data/` contract and document any necessary raw-source handling before importing. Put project-specific methodology, manifests, and findings in `NOTES/`; outputs belong in `OUTPUT/` and figures in `OUTPUT/images/`. Do not depend on another project's notebook or generated output.

## Universes and signals

At each formation-month close, construct two eligible universes:

1. **Frozen roster:** securities on the November 2026 roster, including before their historical index entry, when a valid signal can be formed.
2. **Historical roster:** securities that were S&P 500 members at that formation close, using point-in-time effective membership.

Membership determines selection eligibility, not whether pre-membership prices may be used. Do not use a membership change effective only on the following execution day to determine the formation-date roster. A removed member can remain held until the next scheduled rebalance; therefore point-in-time eligibility does not mean every position is an index member on every holding day.

For each universe, independently rank the stocks with valid signals:

| Strategy | Signal at formation | Preferred stocks |
| --- | --- | --- |
| Momentum | 12–1 total return: from 12 months before formation to one month before formation | Highest return |
| Mean reversion | Total return over the most recent month | Lowest return |

Use trustworthy, tradable prices at both relevant signal endpoints. Investigate internal missing observations, halts, and corporate actions rather than automatically rejecting an otherwise valid endpoint-to-endpoint return. Exclude a stock for that signal if its required history, endpoints, or return cannot be trusted; do not shorten the lookback or silently forward-fill signal prices. Apply the same rule to both universes.

Select the top 20% of each signal-qualified pool, rounding the number of securities up. Break exact signal ties deterministically using a stable security identifier. Equal-weight the selected securities at each rebalance. Report roster size, signal-qualified pool size, selected holdings, and exclusions through time, separately by universe and signal. Small and concentrated portfolios remain in the study; do not impose a 50-stock minimum.

For each signal and universe, also calculate a descriptive monthly equal-weight baseline of **all stocks in that signal-qualified pool**. These baselines isolate the effect of selecting the quintile from the broader eligible pool; they are not additional universes or candidates to optimize.

If either universe has no trustworthy, rankable stock for a strategy in a month, investigate. Do not invent a return or silently drop the month. If unresolved, label the complete-period comparison incomplete.

## Portfolio construction and execution

1. Calculate signals and membership at formation-month close. Execute the resulting rebalance at the **next trading session's close**, not at the close used for the signal. A closing-price fill is an idealization and must be disclosed.
2. Rebalance monthly. Apply the same timing, portfolio construction, missing-data, and execution rules to both universes and their corresponding baselines.
3. If a historical holding leaves the index between rebalances, retain it until the next scheduled rebalance while it remains tradable. Do not force an immediate sale solely because of index removal.
4. Do not execute at a carried or otherwise non-tradable price. Leave blocked orders pending until the next tradable session; retain unsold holdings, hold unspent funds in cash, and do not fund purchases with unavailable sale proceeds. Do not replace a blocked selection with the next-ranked stock. Report delayed trades.
5. Cancel any orders still unfilled at the next scheduled rebalance and form replacement orders from the new signal and actual holdings. Preserve the no-leverage constraint.
6. While a held security is halted, carry its last available price only as a **provisional valuation**, never as an executable price or proof of zero economic return. Record any eventual realizable exit loss. If an exit value is unresolved, flag affected results as incomplete.
7. For an acquisition, book verified consideration and timing. Hold cash consideration as cash and successor shares until the next scheduled rebalance, subject to actual tradability. Do not assume the last quoted price captures the transaction.

Use long-only, unlevered portfolios with no borrowing. Temporarily uninvested cash earns the daily Fama/French risk-free return. Report gross-of-trading-cost results and turnover. Taxes, bid-ask spreads, commissions, and financing or margin costs are excluded. The ordinary unlevered Sharpe is the headline Sharpe, not a separate additional statistic.

Begin each wealth series at its first actual execution. For monthly statistics and factor regressions, start with the first **subsequent complete calendar month shared by both universes**; exclude the initial partial month from monthly inference and report the actual wealth and inference dates. Align the two universes, their baselines, SPY, cash, and factors over the relevant common dates. Do not silently discard other incomplete or missing months.

## Cash, returns, and factor alignment

Compound the daily Fama/French risk-free returns within each calendar month. Use this compounded daily series for portfolio cash accrual and as the monthly risk-free return for all excess-return statistics and regressions. Verify daily coverage and units before compounding; do not treat a quoted rate as a daily return without confirming its convention.

The published monthly market factor is calculated using the library's published monthly risk-free series, which can differ from compounded daily returns. Put the factor on the chosen cash basis:

$$
(MKT-RF)_{\text{chosen}} = (MKT-RF)_{\text{published}} + RF_{\text{published monthly}} - RF_{\text{compounded daily}}.
$$

Use consistent decimal units and dates. Record and quantify the difference between the two monthly risk-free series. Do not substitute SPY for the broad-market factor. Document the factor-file snapshot and any subsequent source revisions.

## Performance and statistical comparison

Show both universes side by side for each strategy, their corresponding equal-weight baselines, and SPY where applicable. Identify the date range, currency, return type, and source for every table and chart.

### Performance

Report cumulative return, CAGR, annualized volatility, maximum drawdown, worst calendar year, turnover, and annualized Sharpe ratio. Define annualization, turnover, and incomplete-calendar-year treatment alongside the results. Calculate monthly excess returns against the compounded daily risk-free series; annualize the conventional monthly Sharpe by multiplying by $\sqrt{12}$, with its assumptions disclosed. Show capital allocation, cash, and gross exposure; portfolios are unlevered and transaction costs are excluded.

Report probabilistic Sharpe ratio (PSR) for each strategy and universe against a zero excess-return Sharpe reference. Compute it consistently with the monthly observation frequency and disclose the sample length, skewness, kurtosis, and implementation conventions. Conventional PSR is a model-based approximation and is not a correction for serial dependence or membership look-ahead.

Only report a deflated Sharpe ratio (DSR) when making a claim about the best of the trials examined. Record all strategies, parameter choices, universes, and other trials relevant to that selection; explain the treatment of dependent trials and the assumptions behind the effective trial count. DSR does not make an in-sample winner independent or eliminate survivorship bias.

### Factor alpha

Use monthly Fama/French five-factor returns plus the momentum factor. Regress portfolio excess returns on the cash-adjusted market factor, SMB, HML, RMW, CMA, and momentum. This is six-factor alpha against a broad-market factor, not SPY alpha or proof of skill.

- Report the intercept, factor exposures, two-sided t-statistic and p-value, and observation count for each strategy and universe.
- Use Newey–West standard errors with six lags. Report monthly alpha and arithmetic annualized alpha as 12 times the monthly intercept; disclose the inference and lag assumptions.
- Test the **paired alpha gap directly** by regressing the monthly frozen-minus-historical portfolio return difference on the same factors, with the same inference settings. Different significance levels for the individual alphas do not establish a significant difference between them.
- Show the two strategy-specific alpha-gap tests and their individual p-values. Apply a Holm adjustment across those two tests when making a joint claim that either strategy has an alpha gap.

### Sharpe gap

Compute the frozen-minus-historical Sharpe gap for each strategy on aligned monthly returns. Use a paired circular block bootstrap: resample six-month blocks of both portfolios' monthly excess returns together, with 10,000 resamples, a fixed random seed, and a 95% confidence interval. Document the seed and interval construction before running; a percentile interval with seed 42 is the implementation default. Preserve pairing and report the sample dates and block-length assumption. Do not select a more favorable block length after seeing the result.

## Deliverables and validation

- `07_main.ipynb`: a reproducible, project-local analysis using the shared environment and generic helpers where appropriate.
- `OUTPUT/`: tables and figures showing both universes, their signal-qualified baselines, SPY, coverage, holdings concentration, turnover, return and risk measures, alpha, and the paired gaps. Put figures in `OUTPUT/images/`.
- `NOTES/`: the input manifest, data-quality and reconciliation findings, methodology, assumptions, unresolved cases, and dated work log. Update this brief with actual inputs, reproduction steps, and results when available.

Validate membership alignment, signal endpoints and timing, ranking and tie handling, next-session execution, cash funding, delayed orders, acquisitions, terminal losses, factor alignment, and statistical calculations with focused checks. Inspect small cases by hand, compare against independently computed examples where feasible, and document failures or unavailable evidence. Check the paired gap and its inference directly rather than inferring it from two separate portfolio p-values.

## Next steps

1. Resolve durable, contract-compatible preservation of the original multi-column source archives. The normalized shared inputs and their limitations are documented in [DATA_AUDIT.md](NOTES/DATA_AUDIT.md); the captured source hashes and normalized hashes are in [input_manifest.json](NOTES/input_manifest.json) and [normalized_data_manifest.json](NOTES/normalized_data_manifest.json).
2. Reconcile missing member-day prices, dated halt and exit evidence, corporate actions, and security identities. Establish whether a reliable historical comparison is possible before accepting performance results.
3. Verify and reconcile candidate pre-1995 histories, factor and cash inputs, the trading calendar, and the first common complete inference month.
4. Only after the data blockers are resolved, implement the agreed rules and targeted validation. Record any material unresolved assumptions or data gaps before interpreting results.
