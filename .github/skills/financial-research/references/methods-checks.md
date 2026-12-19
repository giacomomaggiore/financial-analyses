# Methods Checks

Use this as a diagnostic menu, not as a requirement to run every test. Start with the failure modes most likely to change the conclusion. A sensitivity check should state what changed, what was held fixed, and how the result affects the decision.

## Data and sample construction

- **Lookahead and leakage:** Verify when inputs were available, not just the date they describe. Check revisions, release lags, index membership, joins, and preprocessing fitted across train and test. Confirm trades occur after the signal is observable.
- **Survivorship and selection:** Use the historical eligible universe and account for delistings or closures. Check whether period, assets, exclusions, or benchmarks were chosen because of observed performance. Check whether missingness or complete-case filtering changes the population under study.
- **Provenance and comparability:** Verify provider definitions, coverage, date alignment, frequency, units, currency, and whether series are investable, price-return, total-return, proxy, or synthetic. Inspect discontinuities, revisions, and missing observations instead of silently filling them.

## Math, inference, and robustness

- **Calculation integrity:** Follow units and signs through the pipeline. Check compounding versus arithmetic averaging, simple versus log returns, lag and alignment conventions, denominator choices, annualization, and edge cases. Independently recompute a small representative slice when possible.
- **Multiple testing and selective reporting:** Count tried signals, windows, models, and outcomes where known. Test whether the conclusion survives an appropriate multiplicity adjustment or untouched evaluation. List unknown search history as a limitation; rerunning discovery on a test set does not restore independence. Where inputs depend on selectively reported results, distinguish that risk from selection within the current analysis.
- **Backtest overfitting:** Ask whether results persist in a time-ordered holdout or walk-forward evaluation. Keep tuning separate from evaluation, and prevent overlapping labels or shared preprocessing from leaking information across splits. Check against a simple baseline with comparable exposure and constraints.
- **Uncertainty and dependence:** Report effect sizes and plausible uncertainty, not just significance. Check serial dependence, overlapping windows, cross-sectional dependence, and whether the sample supports the precision claimed. Choose uncertainty estimates and annualization conventions that reflect the dependence and sampling design.
- **Alternative explanations and stability:** Check relevant confounders, reverse causality, regime shifts, influential observations, and sensitivity to defensible assumptions. For descriptive studies, avoid causal language. For causal studies, identify the assumptions under which the comparison identifies an effect and probe credible violations.

## Financial interpretation

- **Investable implementation:** Check weights, exposures, gross leverage, rebalancing timing, turnover, financing and collateral assumptions, and benchmark comparability. Use point differences and contract economics for Panama-adjusted futures, not percentage returns on adjusted levels. Confirm FX is applied at the return frequency and that fees and distributions are not double-counted.
- **Economic relevance and reporting:** Separate statistical evidence from practical value. Check whether plausible costs, implementation constraints, or alternate benchmarks would erase the advantage. Verify chart and table labels, sample dates, risk-free series, and incomplete-period treatment against the calculations. Label modeled and excluded costs explicitly.

## Methods sources

- [Bailey et al., *The Probability of Backtest Overfitting*](https://doi.org/10.21314/JCF.2016.322) — selection of strategies on historical performance and limits of ordinary holdouts.
- [Harvey, Liu, and Zhu, *... and the Cross-Section of Expected Returns*](https://www.nber.org/papers/w20592) — multiple testing in factor research; its estimated significance hurdle is not a universal cutoff.
- [Lo, *The Statistics of Sharpe Ratios*](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios) — sampling uncertainty and serial correlation in Sharpe ratio estimates.
- [Andrews and Kasy, *Identification of and Correction for Publication Bias*](https://www.aeaweb.org/articles?id=10.1257/aer.20180310) — how selection into publication can distort effect estimates and inference.
