# Financial and Investment Analysis

## Purpose

This repository is a shared workspace for independent financial and investment analyses. Notebook projects share one Python environment, market-data directory, and set of helpers. No portfolio, benchmark, currency, asset class, or investment thesis is assumed globally.

## Repository Structure

- Give each analysis a root folder named `NN_PROJECT_NAME`. The number identifies the project, not the notebook. Use `01_main.ipynb` for the entry notebook and `01_readme.md` for the project brief and agent handoff. A prose-only project does not need a notebook.
- Save project deliverables in its `OUTPUT/` (figures in `OUTPUT/images/`). Keep drafts, methodology, findings, and other supporting notes in `NOTES/`. Keep raw market data in shared `data/`, reusable Python in shared `helpers/`, and papers in [SOURCE/](SOURCE/README.md).
- Use the root `requirements.txt` and the same Python/Jupyter environment for all projects. Run from the repository root or the project folder. Run shared downloaders from the repository root. Do not duplicate shared inputs or create per-project environments.
- Read the target project's `01_readme.md`, `NOTES/LOG.md`, and relevant source before making changes. Never require running another project's notebook or reading its generated output as an input. Cross-project links may document prior work; share data and generic helpers instead of coupling the runs.
- Append a dated entry to `NOTES/LOG.md` after every meaningful work session or human commit affecting that project. Include what changed, why, validation, and unresolved findings. Skip trivial edits; create `NOTES/` when needed. Update the project brief when inputs, results, or reproduction steps change.

Create project-local output directories before writing results. Do not overwrite another project's data products or notes. If a shared change is needed, identify affected projects, confirm the scope with Giacomo, and validate the affected consumers.

## Agent workflow

- Never commit, amend, or push changes. Leave edits in the working tree; Giacomo handles Git publication.
- Challenge Giacomo's assumptions and your own throughout the work. Look for errors, conflicting evidence, hidden assumptions, selection and look-ahead bias, and plausible alternative explanations. Say what evidence would invalidate the conclusion.
- Do not guess material requirements or research assumptions. Verify what can be checked locally, distinguish evidence from interpretation, and ask Giacomo targeted questions before acting on ambiguity about scope, data, costs, benchmarks, or publication. Report unresolved issues explicitly.
- Treat saved notebook outputs as dated evidence, not proof of the current configuration. Record the input snapshot and checks, and distinguish a reproduced result from one merely preserved or inspected.

## Data Contract

- Store every price, index, FX, rate, or economic time series in `data/` as a CSV with exactly `date` and `adjusted_price` columns.
- Use an unambiguous file name, typically `<TICKER>.CSV` or `<SERIES_NAME>.CSV`.
- `date` must be unique, ascending, and ISO-8601; `adjusted_price` must be positive.
- Exception: the raw futures research catalog under `data/trend_following_futures/` uses its own provenance and validation rules. Panama-adjusted levels may be zero or negative: use point differences with the correct multiplier and currency, not percentage or log returns, and do not use the positive-only ETF loader.
- Treat `adjusted_price` as a total-return level only when the source confirms that distributions are included. Otherwise, state that it is price return.
- Maintain `data/metadata.csv` with exactly `ticker`, `asset_name`, `ter`, and `currency`. TER is an annual decimal; use `0` only where no fund-level fee applies.
- For every new or replaced series, record the provider, source identifier, download date, currency, total-return treatment, and known limitations in that project's notes or linked manifest.
- Prefer directly investable total-return history. Clearly label all indexes, proxies, synthetic reconstructions, and backfilled series.

## Analysis Rules

- State the investment question, universe, date range, reference currency, sampling frequency, and rebalancing rule before reporting results.
- Align returns by date and calculate correlations from aligned periodic returns.
- Convert each periodic return with the matching FX return series when reporting another currency; never convert only terminal wealth.
- For portfolio work, show capital allocations, any embedded or derivative exposures, gross exposure, financing assumptions, and benchmark definitions.
- For proxies, document inputs, methodology, fee treatment, start date, and limitations. Futures reconstructions must address collateral and roll return unless already included in the selected series.
- Exclude taxes, bid-ask spreads, commissions, and financing or margin costs unless the analysis explicitly models them.
- Present assumptions and data limitations beside the relevant tables and charts.

## Standard Reporting

When relevant, report cumulative return, CAGR, annualized volatility, maximum drawdown, Sharpe ratio, Sortino ratio, Calmar ratio, worst calendar year, and rolling-return distributions. Define the risk-free series, annualization convention, and any incomplete-period exclusions.

Use clear tables and charts. Every result must identify its date range, currency, return type, and whether it uses investable data, an index, a proxy, or a synthetic reconstruction.

## Shared Helpers

- `helpers/data.py` validates the shared CSV and metadata contracts, aligns prices, converts prices with FX, and downloads Yahoo Finance adjusted closes.
- `helpers/correlations.py` calculates periodic returns, common samples, and correlation matrices.
- `helpers/proxies.py` provides transparent fee, excess-return, proxy-index, and rebalanced-return calculations.
- `helpers/backtest.py` remains for compatibility with existing notebooks; new analyses should use the focused shared modules above.

Keep helpers generic and data-source agnostic. Put analysis-specific parameters, instrument lists, transformations, plots, and interpretations in the owning notebook rather than adding named portfolio logic to `helpers/`.

## Code Principles

- Prefer simple, linear algorithms and clear data structures over performance-oriented complexity.
- Keep modules focused on data loading, return construction, portfolio calculation, or reporting.
- Validate inputs and fail explicitly rather than silently guessing financial assumptions.
- Add short English comments only for material design choices or non-obvious financial assumptions.

## Writing and the website

- Keep research prose concise and direct. Preserve the author's language, voice, and math notation when editing existing drafts; distinguish assumptions, evidence, and interpretation.
- The sibling repository `../giacomo-maggiore-com` contains the Next.js website. Read its `AGENTS.md`, `CLAUDE.md`, and `docs/agent/testing.md` before working there. The blog uses `wiki/public/blog/<slug>.en.mdx` and `<slug>.it.mdx`; translations share `/blog/<slug>`. Check the site's language and publication rules in `app/blog/utils.ts` and `lib/wiki/frontmatter.ts`.
- Match neighboring posts' frontmatter (`title`, `publishedAt`, `summary`, optional `image`, and draft status as appropriate). Website blog images live in `public/images/blog/` and are referenced as `/images/blog/...`. Examples: `20-pareto-superiority-model-portfolio` and `21-economy-ai-ubi`.
- Draft and verify claims in this repository first. Do not edit the sibling repository, copy assets into it, run its indexer, or publish without explicit authorization. For an approved site review, prefer `pnpm dev` and targeted checks from the website's testing guide; `pnpm build` runs the indexer.
