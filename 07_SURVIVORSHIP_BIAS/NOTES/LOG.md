# Project log

## 2026-12-19

- Recorded the agreed two-universe, fixed-rule study design in the project brief, including data checks, portfolio assumptions, and statistical comparisons.
- Chose a fixed-rule comparison to isolate the roster effect rather than selecting a strategy on the current roster.
- Validation: documentation only; no backtest or data validation performed. Dataset availability and coverage, the cash series, and detailed execution and inference conventions remain to be verified or specified.

## 2026-12-19 — Design clarification

- Expanded the project brief after reviewing and confirming the universe, signal, execution, cash, factor, and inference decisions. Replaced the earlier SPY-alpha specification with the agreed six-factor regression and retained SPY as a descriptive benchmark.
- Inspected the November release asset list: prices and membership are listed, but the halt and exit-gap files referenced by the source are not. The release contents, coverage, and any supplemental evidence have not been validated locally.
- Validation: documentation-only consistency review; no backtest, data reconciliation, or statistical calculations performed. Exact roster date, source coverage, and material exit and halt evidence remain unresolved.

## 2026-12-19 — Data acquisition and readiness audit

- Downloaded the five pinned November release assets, Fama/French daily RF, monthly five-factor and momentum files, separately versioned live halt and exit evidence, tagged identity/corporate-action metadata, and 157 candidate Yahoo histories. Recorded sources, timestamps, and hashes in the input manifest. The user chose audit-only storage; original files remain in session storage and shared data and metadata were not modified.
- Audited membership, prices, factor dates, SPY overlap, early signal coverage, selected corporate actions, halt and exit evidence, identifier crosswalk coverage, and return outliers. Saved the reproducible audit scripts, machine-readable evidence, and [DATA_AUDIT.md](DATA_AUDIT.md).
- Validation: reran the complete audit with byte-identical output; all 186 input sizes and hashes matched the saved manifest; both scripts compiled; three downloader tests passed, including explicit failure and rate-limit handling. Pinned asset hashes matched the release metadata. The terminal emitted a pandas/numexpr version warning.
- Finding: the project is **not ready**. There are 131 missing member-day prices across 73 labels, unreconciled halt/exit and identity cases, and incomplete frozen-roster pre-1995 history. Candidate backfills were overlap-checked but not spliced or independently certified. Durable input storage, comprehensive action reconciliation, calendar validation, and approved Parquet dependency management remain unresolved.

## 2026-12-19 — Shared non-price inputs

- At the user's request, copied 11 non-price membership, trading-event, and identifier inputs into the new `data/07_survivorship_bias/` namespace. Preserved the distinction between the pinned snapshot and separately downloaded live supplements.
- Validation: all 11 file sizes and SHA-256 hashes matched the existing input manifest. No existing shared files or metadata were modified.
- The original multi-column prices and factor inputs remain in session storage; their durable placement is unresolved under the shared two-column price-data contract.

## 2026-12-19 — Normalized shared inputs

- With the user's approval, normalized all 1,895 snapshot adjusted-close series, copied 157 separate Yahoo candidate histories, and created 11 synthetic Fama/French factor/RF return indices under `data/07_survivorship_bias/`. Retained source-change and corporate-action event tables; no Yahoo candidates were spliced into the snapshot.
- Appended metadata only for the 11 official synthetic indices, which have no fund-level fee. Existing shared metadata rows and price files were preserved. Unverified issuer identities and currencies remain explicitly unregistered and unresolved.
- Validation: 2,063 normalized series and both auxiliary files matched their saved hashes and row counts; all 11 factor return sequences round-tripped within $3.34 \times 10^{-16}$; eight selected snapshot series matched exactly. Five project tests and 67 shared-consumer tests passed. The refactored factor reader reproduced the full audit output byte for byte.
- The original multi-column Parquet and factor archives remain in session storage; normalized CSVs do not preserve all source fields. The 131 missing member-days and other findings remain unresolved. No backtest was run.

## 2026-12-19 — Potential result impact

- Investigated the potential influence of missing prices, halt marks, 1994 history, identifier ambiguity, and extreme-return flags on the predeclared monthly selections. Saved [DATA_IMPACT.md](DATA_IMPACT.md), the reproducible diagnostic script, and five project-local evidence files.
- Found 77 distinct missing stock-days overlapping at least one hypothetical selection window, and a conditional historical-reversal selection of SBNY before its 2023 halt. An unverified 1994-backfill sensitivity changes the initial frozen-momentum selection and first complete February return; a MOS predecessor-identity sensitivity illustrates why overlap agreement alone is insufficient.
- Validation: all five diagnostic outputs reproduced byte-for-byte; an independent raw-Parquet calculation confirmed initial and February scenarios, MOS sensitivity, SBNY ranking, and three missing-price overlaps; eight project tests passed. No complete portfolio backtest, Sharpe, factor alpha, or statistical significance was calculated.
- Remaining findings: selected names are not confirmed holdings; provisional halt data is not exhaustive; acquisition proceeds, identities, 1994 candidates, and relevant extreme returns remain unverified. The project remains not ready for a final comparison.
