# Potential impact of data gaps — 2026-12-19

## Scope and limits

These are **diagnostics and conditional scenarios, not the completed backtest**. They investigate whether the previously identified data problems could affect the agreed S&P 500 strategies. They do not establish actual holdings, overall performance, Sharpe, alpha, p-values, or the sign of the full-sample survivorship gap.

The calculation uses the pinned November 2026 snapshot, the 2026-11-03 frozen roster, adjusted-close levels assumed to be in USD, and the proposed 1996–2024 evaluation period. Currency and identity remain subject to verification. It reconstructs monthly selections for the fixed 12–1 momentum and prior-month reversal rules in both universes, using the top quintile, equal target weights, and next-session-close timing. The source ticker label is a **provisional** tie-breaker until stable security identities are verified.

It excludes signal endpoints flagged by the snapshot's `carried-patch` source, the separately downloaded live no-trade file, or the known EHC/SBNY/SIVB halt windows recorded in the prior audit. Those supplements are from a different vintage and are not a complete or independently validated trading calendar. SPY dates are the trading-calendar proxy; 1994 dates use the union of AAPL, IBM, and XOM observations. No actual order, cash, merger, transaction-cost, or complete portfolio simulation has been run.

## 1. Missing member-day prices

Across 348 formation months, **77 of the 131 distinct missing stock-days** overlap at least one selected ticker's scheduled holding window. They correspond to **44 source ticker labels** and 47 distinct ticker/formation/strategy cases:

| Historical universe | Selected ticker/formation cases | Missing stock-day/selection overlaps |
| --- | ---: | ---: |
| Momentum | 35 | 60 |
| Reversal | 12 | 23 |

The 83 overlaps are not 83 independent missing prices: a missing date can occur in multiple strategies or on a rebalance boundary. For 44 of the 47 cases, the selected ticker has an entry-date price not flagged by the provisional evidence. The other three cases have no usable scheduled entry price, so the attempted purchase may instead have been blocked. No frozen-roster selection overlaps these particular 131 stock-days.

The selected portfolios contain 99–101 names in these cases, implying a target allocation of approximately **0.99%–1.01% per stock at entry**. Price movement, acquisitions, delayed orders, cash availability, and earlier holdings can change the actual exposure. These overlaps do **not** prove that the portfolio owned the ticker, that a loss occurred, or that every missing observation affects the final result. They do show that dismissing all 131 as irrelevant would be unsupported.

The complete event list is [impact_missing_selections.csv](../OUTPUT/impact_missing_selections.csv).

## 2. A specific halt: Signature Bank

For the historical-universe reversal signal formed on **2023-02-28**, SBNY ranks **43rd of 503 eligible names**, within the selected 101. It is not in the frozen 2026 roster. The momentum signal did not select it. The same diagnostic did not select SIVB or EHC immediately before their respective halts.

Using the captured snapshot and provisional live exit evidence:

| Observation | SBNY price |
| --- | ---: |
| Hypothetical equal-weight entry at 2023-03-01 close | $112.61 |
| Last trade before the halt, 2023-03-10 | $70.00 |
| Next quoted trade, 2023-03-28 | $0.13 |

**Conditional scenario:** if the portfolio entered at the indicated close with exactly $1/101$ of initial capital and retained the shares through the next quoted trade, the stock's change from entry to that quote contributes approximately **−0.989 percentage points of initial portfolio capital**. Relative to incorrectly leaving its position marked at $70, the subsequent drop to $0.13 contributes approximately **−0.614 percentage points**.

These are single-position contributions, not the total portfolio return: other stocks can offset or amplify them. The $0.13 quote is used as a mark, **not** an assumed sale on March 28; the agreed rule ordinarily waits for the scheduled rebalance. The source, trading venue, fill, and final recovery remain to be verified. A missing no-trade flag does not prove the intervening stale $70 bars were tradable.

Full selection and scenario details, including EHC and SIVB, are in [impact_halt_case_selections.csv](../OUTPUT/impact_halt_case_selections.csv).

## 3. Missing 1994 prices: first momentum selection

The frozen-roster momentum signal formed on 1995-12-29 needs price endpoints from 1994-12-30 and 1995-11-30. The snapshot alone supplies both endpoints for 149 stocks. In a **post-hoc sensitivity**, 136 separately downloaded Yahoo candidates with those endpoints and no overlap-return discrepancy above 0.5 percentage points are provisionally admitted. Their identities and 1994 prices are not independently verified; the 2026 Yahoo and snapshot histories may share a source. No candidate is promoted or spliced into the project dataset.

| Frozen-roster momentum diagnostic | Snapshot only | With 136 unverified candidates |
| --- | ---: | ---: |
| Signal-qualified stocks | 149 | 285 |
| Selected stocks | 30 | 57 |
| Selected in both portfolios | 20 | 20 |
| Conditional return, 1996-01-02 close to 1996-02-01 close | **+4.113%** | **+1.316%** |
| Conditional return, first complete February 1996 calendar month | **+1.909%** | **+2.607%** |

For the initial holding window, the alternative is **2.796 percentage points lower**; 37 names enter the selected set and 10 leave it. Both scenarios assume equal weights at the January 2 close, dividend-adjusted USD prices, no trading costs, and execution at observed closes. All selected stocks have price rows on the window's proxy trading dates without the known provisional no-trade flags; that does not prove executability.

The January partial month is excluded from the agreed monthly inference, but the first-day exposure persists until the February 1 close. The February result above assumes both scenarios then rebalance fully at that close to the **same 58-name** January-formation portfolio and hold it through February 29. The alternative February return is **0.697 percentage points higher**. If all other 346 monthly returns in the 347-month February 1996–December 2024 sample were identical, that single difference would change the annualized arithmetic mean by approximately **+2.41 basis points per year**. This is a bookkeeping illustration, not an estimated full-sample effect on CAGR, Sharpe, alpha, or significance. The initial partial-month wealth difference can still affect cumulative wealth calculated from the January 2 inception date.

The complete scenario, selected-name changes, and assumptions are in [impact_diagnostics.json](../OUTPUT/impact_diagnostics.json).

## 4. Identity ambiguity can change selection

One of the 37 newly selected candidate labels is `MOS`. The source presents 1994–1995 Yahoo history under this label, yet an [SEC filing](https://www.sec.gov/Archives/edgar/data/1285785/000119312504180752/d8k.htm) records the 2004 Mosaic/IMC merger and contribution transaction. IMC shareholders received Mosaic shares one-for-one. A predecessor series could therefore be economically relevant, but the overlap check does **not** establish which security the 1994 Yahoo history represents or whether the intended historical-universe rule permits that predecessor.

As an illustrative, post-hoc sensitivity—not a decision to exclude it—removing only `MOS` from the 285 candidate scores and replacing it with the next-ranked label (`MO`) changes the January 2–February 1 return from **+1.316% to +1.502%**, an increase of **0.186 percentage points**. The selection still contains 57 names. This isolates one identity decision; it does not quantify the effect of all possible identifier issues.

Across the entire diagnostic, 76%–92% of selected ticker-month observations, depending on universe and signal, are not present in the two downloaded CRSP crosswalk files. Those files are incomplete and may not be intended to cover all live names: **absence is not evidence that the corresponding identities are wrong**. It does mean that those two files alone cannot certify the identity of every selected position. Counts are in [impact_identity_mapping.csv](../OUTPUT/impact_identity_mapping.csv).

## 5. Extreme returns and corporate actions

The screen for moves exceeding 25% between consecutive **available** prices intersects selected windows 725 times for historical reversal, 447 for frozen reversal, 105 for historical momentum, and 136 for frozen momentum. These are observations, not unique stocks or confirmed errors, and the two universes can overlap. Some returns can bridge missing dates or occur when a selected order could not have been filled.

The source's non-default dividend/split event table has same-day entries for only 7 of the 725 historical-reversal flags and 3 of the 447 frozen-reversal flags. This table does not capture every merger, spinoff, halt, or terminal recovery. A missing event flag therefore does **not** prove a price error, and removing extreme returns merely because they are extreme would bias the study. Review the actual selected holdings and events; [impact_selected_return_flags.csv](../OUTPUT/impact_selected_return_flags.csv) is a triage list, not an exclusion list.

## What would change the conclusion?

- If the 44 selected-label cases were not actually held, or their cash/share consideration is correctly reconstructed, their missing prices might have little or no impact. Conversely, delayed execution or terminal losses can create effects not captured by this selection screen.
- If the 1994 candidate histories fail identity, corporate-action, or independent-price checks, the alternative early scenario is not an acceptable backfill. A verified predecessor mapping may instead justify some histories, including potentially IMC/Mosaic.
- If the SBNY entry or next quote cannot be executed or valued as assumed, the conditional contribution changes. The example remains evidence that stale marks can materially misstate a selected losing position, not a completed execution analysis.
- Only the fully specified order, corporate-action, and portfolio simulation can quantify the effect on cumulative wealth, drawdown, annualized Sharpe, factor alpha, or statistical significance. Missing-price handling must remain explicit rather than silently assuming flat returns.

## Reproduction and validation

Run from the repository root, with pandas and a Parquet reader available:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 07_SURVIVORSHIP_BIAS/NOTES/investigate_data_impact.py
```

The script verifies the captured hashes for membership, selected source prices, source lineage, provisional no-trade evidence, and available crosswalks. It records checksums for its derived audit inputs in [impact_diagnostics.json](../OUTPUT/impact_diagnostics.json). The diagnostic and four CSV outputs reproduced byte-for-byte on rerun. An independent calculation using the captured raw Parquet confirmed the initial and February selections/returns, the MOS sensitivity, the SBNY ranking, and three representative missing-price overlaps. Eight project tests passed. The terminal emitted the existing pandas/numexpr version warning.
