# Data acquisition and readiness audit — 2026-12-19

## Conclusion

**Not ready for the agreed backtest.** Normalized price and factor inputs are now in shared data, but historical price gaps, trading and exit evidence, security identity, and early frozen-roster histories are not fully reconciled. The original multi-column price and factor archives remain in session storage. No performance results have been calculated.

This is an audit of the inputs, not an independent certification of every price, dividend, membership event, or corporate action. A zero count for a structural check does not establish that prices are correct or executable.

## Inputs and provenance

All 186 downloaded files, including individual candidate Yahoo histories, are inventoried with source identifiers, file sizes, SHA-256 hashes, and file timestamps in [input_manifest.json](input_manifest.json). The files themselves are in the current session workspace:

```text
~/.copilot/session-state/e9116f63-8d30-4818-922f-0679a46bf1d8/files/survivorship-inputs/
```

This session location is not a durable repository input. On 2026-12-19, the four non-price snapshot files, three live membership/trading-event supplements, and four identifier crosswalks were copied unchanged into [data/07_survivorship_bias/](../../data/07_survivorship_bias/); all 11 copies matched the input manifest's sizes and hashes. They retain their original snapshot or live-vintage labels.

The user then approved normalization. The snapshot's adjusted closes, separate Yahoo candidates, and synthetic Fama/French return indices are now in that shared-data namespace. The repository's two-column price-data contract cannot preserve the original multi-column Parquet, OHLCV fields, or factor archives as-is; those originals remain only in session storage. Do not treat the normalized files as a lossless replacement for the source archives.

### Normalized shared inputs

| Location | Contents and limitations |
| --- | --- |
| [snapshot_prices/](../../data/07_survivorship_bias/snapshot_prices/) | 1,895 separate snapshot adjusted-close CSVs, one per source label, with 12,294,730 observations. Source identities, currencies, and execution eligibility remain unverified. Existing shared price files, including `SPY.CSV`, were not replaced. |
| [yahoo_1994_candidates/](../../data/07_survivorship_bias/yahoo_1994_candidates/) | 157 candidate histories copied separately and unchanged. They are not spliced into snapshot histories or approved for backtesting. |
| [french_indices/](../../data/07_survivorship_bias/french_indices/) | 11 synthetic indices constructed from all daily factor columns, the monthly five-factor columns, and monthly momentum. They are not investable funds. |
| [source_lineage.csv](../../data/07_survivorship_bias/source_lineage.csv) | 19,039 source-change records for observed snapshot prices. Forward matching applies only to observed price dates; a source label does not establish that a quote was executable. |
| [corporate_action_events.csv](../../data/07_survivorship_bias/corporate_action_events.csv) | 153,097 provider rows with nonzero dividends or split fields other than 0 or 1. These are source event fields, not independently verified actions; provider coding still requires reconciliation. |

Every normalized price/index file has exactly `date,adjusted_price`, unique ascending ISO dates, and positive finite levels. The [normalized manifest](normalized_data_manifest.json) records individual source identifiers, file hashes, and limitations. It lists **2,063 series**: 1,895 snapshot prices, 157 Yahoo candidates, and 11 Fama/French synthetic indices.

The factor archives report percentage returns. Each normalized factor index starts at 100 on a synthetic base date preceding its first observation and compounds decimal returns. Monthly source observations are labeled at calendar month-end. Recover a factor or daily RF return as the ratio of consecutive index levels minus one; do not treat the synthetic base row as an observed return. The daily RF index, not the published monthly RF index, is the agreed basis for cash and excess returns.

Only the 11 identified Fama/French synthetic indices were added to shared metadata, with zero fund-level fees because they are not funds. The existing SPY metadata was retained. Snapshot and Yahoo labels without verified instrument metadata were not registered as verified; the normalized prices remain research candidates, not certified identities or approved backtest inputs.

| Input | Source and vintage | Status |
| --- | --- | --- |
| Prices, membership snapshots and intervals, recycled tickers, provider verification report | [GitHub `snapshot-2026-11` release](https://github.com/Johnbrick123/sp500-data/releases/tag/snapshot-2026-11), published 2026-11-03; tag commit `6738888cc01c5f78aba3a5fe24e85d8446ea0b19` | All five release assets downloaded. Their SHA-256 hashes match the GitHub release metadata. |
| Halt days, exit gaps, ticker renames, Wikipedia changes | [GitHub live `data` release](https://github.com/Johnbrick123/sp500-data/releases/tag/data), downloaded 2026-12-19 | Separately captured and hashed; these files were **not** supplied in the November release. They are not automatically snapshot-consistent. |
| Security mappings, spinoffs, corporate-action overrides, splice and patch metadata, source methodology | Repository files at the pinned tag commit | Downloaded and hashed. They have not been exhaustively reconciled to the prices or each other. |
| Daily Fama/French factors including RF; monthly five factors; monthly momentum | [Kenneth French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), downloaded 2026-12-19 | Source files identify the 202610 CRSP database. Returns are reported in percent and must be divided by 100 for decimal calculations. The daily RF is described as a daily T-bill return. |
| Candidate pre-1995 survivor prices | Yahoo Finance adjusted-close chart endpoint, downloaded 2026-12-19 | 157 separate histories captured and hashed for reconciliation; not spliced into the snapshot or approved as historical identities. |

The dataset provider describes `adj_close` as adjusted for splits and dividends. USD is expected for the S&P 500 stocks, SPY, and US Fama/French inputs, but security-by-security identity, currency, and corporate-action treatment are not independently verified. The Fama/French RF source changes in June 2024, as described in the downloaded factor files.

## Checks and findings

| Requirement | Result | Interpretation |
| --- | --- | --- |
| Price structure | 12,294,730 rows, 1,895 labels; 1968-01-02 to 2026-10-30. No duplicate `(ticker, date)` rows, weekend rows, non-positive or non-finite adjusted closes, or missing/non-positive closes found. | Structural checks pass; they do not prove correct security identities or returns. |
| Membership | 1,523,200 membership rows on 3,041 snapshot dates; 1,801 intervals. The snapshot and `[start, end)` intervals agree as sets on every snapshot date. No duplicate or overlapping intervals or inverted end dates were found. | Internal consistency passes; independent verification of historical announcements and identity remains open. |
| Frozen roster | Latest membership snapshot is **2026-11-03**, with 503 labels. The latest earlier membership snapshot is 2026-10-06 and has the same set. Price data end 2026-10-30. | Use 2026-11-03 as the recorded roster snapshot date; matching later prices are not required to identify this roster, but source membership accuracy remains to be verified. |
| Historical member price coverage | Across 3,660,932 expected member-days in 1996–2024, using the snapshot SPY dates as the trading calendar, **131 member-days across 73 labels have no matching price**. All 131 occur after that label's final snapshot price. | Fail for unconditional complete member-day pricing. Many may relate to acquisitions or exits, but each requires evidence; do not assume a flat return or that all are data errors. See [missing member-price days](../OUTPUT/missing_member_price_days.csv). |
| Signal endpoints | 348 formation months from 1995-12 through 2024-11. No universe/strategy combination had zero matched endpoint prices. At 1995-12 formation, frozen momentum has **149/503**, frozen reversal 303/503, historical momentum 493/500, and historical reversal 498/500. | These are price-presence counts, not fully verified tradable signals. Concentration and pre-membership coverage matter, especially for the first momentum formation. See [endpoint coverage](../OUTPUT/signal_endpoint_coverage.csv). |
| Early survivor history | 157 frozen-roster labels first appear in the snapshot during 1995; 140 start exactly on 1995-01-03. The tagged [source downloader](https://github.com/Johnbrick123/sp500-data/blob/snapshot-2026-11/fetch_prices.py) uses a 1995-01-01 start for its live-name fetch. | The common start date is consistent with source truncation, but does not prove that all 157 securities existed or traded before 1995. The first formation affects initial holdings even though the initial partial month is excluded from monthly inference. |
| Candidate 1994 backfill | Yahoo returned all 157 requested histories; 138 have at least one 1994 observation. For those 138, the minimum 1995–1996 overlap is 227 returns; none differs from the snapshot by more than 0.5 percentage points on a matched return. Maximum observed difference is approximately 0.099 percentage points. | Promising overlap check only. It does not independently verify identities, earlier prices, corporate actions, or distribution treatment; no candidate has been spliced or promoted to shared inputs. See [backfill results](../OUTPUT/yahoo_backfill_results.json). |
| Potential first momentum coverage | Of the 138 histories with 1994 data, 136 have a 1994-12-30 observation and a snapshot observation on 1995-11-30. If all are independently accepted, frozen momentum endpoint coverage at 1995-12 could rise from 149 to **285/503**. | Conditional arithmetic, not a reconciled or tradability-validated result. The remaining 218 are not automatically errors; some securities did not yet exist or lack a comparable history. |
| Trading halts | The live no-trade file contains 49 dated entries in 1996–2024: 33 have a matching snapshot price and 16 do not. Of the 33 matches, 29 carry snapshot source `carried-patch`, two `yahoo`, and two `tiingo`. All 29 snapshot `carried-patch` rows in the evaluation period appear in the live file. | The 16 absent observations and other source-labeled stale bars need reconciliation. The sidecar is from another vintage and must not be used as a complete executable-price oracle. See [no-trade reconciliation](../OUTPUT/no_trade_reconciliation.csv). |
| Exit losses | The live exit-gap file identifies EHC in 2003 and SBNY and SIVB in 2023 within the analysis period. Their snapshot prices include the later quoted losses. For example, it identifies SIVB's last trade as 2023-03-09 and next trade as 2023-03-28, while intervening snapshot rows carry the old price; SIVB is not listed in the downloaded no-trade sidecar. | A matching price row or a missing sidecar flag does **not** prove an executable fill. Reconcile complete halt intervals, eventual recovery/consideration, and actual portfolio execution. |
| Extreme returns | Screening consecutive **available** prices from 1994–2024 flagged 3,688 returns with absolute magnitude above 25%, across 764 labels. This includes observations outside index membership and observations spanning missing trading dates. | Flags are not established errors; bankruptcies, corporate actions, post-exit prices, bad identifiers, and gaps can all produce extremes. Review relevant cases before accepting results. See [return flags](../OUTPUT/return_outliers_over_25pct.csv). |
| Security identity | 1,194 distinct interval labels are active at some point in 1996–2024. The two downloaded CRSP mapping files together contain 418 of these labels. | Coverage of these specific files is not proof the other 776 identities are wrong or lack another mapping. Their absence nevertheless prevents treating these two crosswalks as a complete verified identity system. |
| SPY and factor calendar | The snapshot contains 7,300 SPY trading dates in 1996–2024, all matched by daily Fama/French dates; no extra daily factor dates were found in that window. All 348 calendar months have five-factor and momentum entries. | Calendar coverage passes under SPY as the trading-calendar proxy. Independent exchange-calendar verification remains open. |
| Risk-free alignment | Compounding daily RF produces all 348 monthly values. The largest absolute difference from published monthly RF is approximately **11.02 basis points**, in 2004-08. | Use the agreed compounded daily series and adjust the published market-excess factor accordingly. The difference is material enough to report, not assume away. |
| SPY cross-check | The snapshot and existing shared SPY have 7,300 common 1996–2024 prices. Across 7,299 aligned returns, the largest absolute difference is approximately 2.52 basis points; no differences exceed 10 basis points. | Useful consistency check only: the series may share Yahoo lineage and are not demonstrably independent. Existing shared SPY was not changed. |
| Corporate-action spot checks | The source rows show AAPL's 2014-06-09 split factor 7, NVDA's 2024-06-10 factor 10, TSLA's 2020-08-31 factor 5, and MSFT's 2004-11-15 dividend 3.08. | Checks agree with the provider's examples, but are not an independent comprehensive corporate-action audit. |

The provider's own verification report is included in the pinned release. Its `PASS` labels and example-day coverage are the provider's findings, not a substitute for the full member-day check or independent validation above.

For example, `AET-201811` has a final snapshot price on 2018-11-28, while its membership interval ends on 2018-12-03, exclusive. The two missing member-days are 2018-11-29 and 2018-11-30. This does not establish that the source price is wrong or that a portfolio actually held AET. It means the study needs evidence about any acquisition, delisting, cash proceeds, or successor shares before it can value a holding over those dates.

## Remaining blockers

1. Resolve durable, contract-compatible preservation of the original multi-column snapshot, factor archives, and remaining raw exit/corporate-action evidence. The normalized shared files omit original OHLCV and cannot alone reproduce every source audit.
2. Reconcile the 131 missing member-days, especially actual transaction consideration, timing, successor shares, and terminal proceeds. Verify that a position can be valued and ultimately closed, not merely that a last quote exists.
3. Reconcile the live halt and exit files against the frozen snapshot, including entire non-tradable intervals and the source rows labeled `yahoo` or `tiingo`. Resolve absent dates and stale prices not explicitly flagged in the halt file.
4. Validate stable security identities and ticker changes, including the 2026 roster's historical identities, the source's suffix labels, mergers, spinoffs, share classes, and post-membership histories. Obtain reliable identifiers where the available crosswalks do not suffice.
5. Verify and document the 1994 Yahoo candidates, their source conventions, identities, corporate actions, overlap agreement, and a defensible splice procedure before using them. Explain missing histories and quantify the remaining eligibility differences.
6. Review relevant extreme returns and source patches against independent evidence. Confirm dividend/total-return and currency treatment, and validate a trading calendar independently of SPY.
7. Verify the agreed next-session execution and cash/market-factor transformations using independently calculated examples. The audit does not implement or validate the portfolio backtest, alpha, PSR, DSR, or bootstrap.
8. Establish the required Parquet reader in the shared environment through an approved dependency change if needed. `pyarrow` was available for this audit but is not declared in the root requirements; the selected VS Code interpreter has not been verified.

## Audit reproduction and limitations

The audit was run with terminal Python 3.13, pandas 3.0.3, and pyarrow 24.0.0. The terminal emitted a pre-existing pandas/numexpr version warning; the audit completed. The selected editor interpreter was not checked.

With the manifest's original files arranged under `snapshot/`, `supplement/`, and `french/`, from the repository root:

```bash
python3 07_SURVIVORSHIP_BIAS/NOTES/audit_data.py /path/to/survivorship-inputs
```

This writes the audit JSON and reconciliation CSVs into the supplied input directory. The saved project copies are in [OUTPUT/](../OUTPUT/). It uses SPY dates as the evaluation calendar; for the 1994 signal lookback it uses the union of AAPL, IBM, and XOM price dates because the snapshot SPY series starts in 1995. These are calendar proxies, not an independent exchange calendar. Endpoint coverage uses the live no-trade file only for separate flags, not as verified snapshot eligibility.

To re-download the candidate Yahoo histories into that input directory using the existing shared downloader:

```bash
PYTHONPATH=. python3 07_SURVIVORSHIP_BIAS/NOTES/download_yahoo_1994.py /path/to/survivorship-inputs
```

Yahoo is a live source: a later download can differ. Do not overwrite the recorded evidence or assume a later run reproduces the original hashes. The full audit was rerun on the captured session inputs and produced byte-identical output; all 186 input hashes and sizes matched the saved manifest.

Normalization is implemented in [normalize_inputs.py](normalize_inputs.py). It refuses to replace existing normalized destinations or an existing manifest; use a separate empty data namespace and metadata table for reproduction. Every normalized series was round-trip checked during creation. Afterward, all 2,063 normalized hashes and row counts and both auxiliary hashes were rechecked; all 11 factor return sequences were recovered with maximum absolute error $3.34 \times 10^{-16}$. Eight selected price histories matched the source snapshot exactly. Five project tests and 67 tests for shared-metadata consumers passed. Existing shared price files and metadata rows were preserved; 11 synthetic factor rows were appended to shared metadata.
