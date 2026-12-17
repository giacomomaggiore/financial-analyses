# Paired Sharpe comparisons

## Question and sample

Does replacing part of a portfolio with a simulated trend sleeve improve its Sharpe ratio? Compare each of six quarterly rebalanced 60% equity / 20% bond / 20% trend portfolios with:

- **60/40:** 60% equity and 40% bonds. This replaces 20 percentage points of bonds with trend.
- **100% equities:** an equity-only benchmark, with a different risk profile.
- **Cash control:** 60% equity, 20% bonds and 20% cash, rebalanced on the same schedule. This replaces cash, rather than bonds, with trend.

All comparisons use the same 266 monthly observations, February 2002 through March 2024, in USD. The risk-free proxy is the matching monthly return on lagged Fed funds; equities and bonds are total-return indexes, not investable funds. Trend is a futures simulation with collateral interest and modeled trading and roll costs; see the [project brief](../06_readme.md) for limitations. The strategy and benchmark are compared over the same dates, with the same cash series subtracted from each.

## Method

For each strategy and benchmark, calculate the monthly mean excess return divided by its sample standard deviation, and multiply by $\sqrt{12}$. The reported **difference** is the portfolio Sharpe minus the benchmark Sharpe. A positive value means the portfolio had the higher observed Sharpe; it does not imply a higher CAGR or show which trend signal is best. The $\sqrt{12}$ convention does not generally equal the Sharpe of annual returns when months are serially correlated.

Use a **paired circular block bootstrap**: draw consecutive blocks of months with replacement, wrapping around the sample end, and use the same selected months for all six portfolios and all three benchmarks. Each resample has 266 observations. This preserves the pairing and dependence between portfolio returns and retains time dependence within blocks, but cuts dependence at block boundaries. The notebook uses 10,000 resamples with seed 20261215, six-month blocks and HAC lag five. Earlier three- and twelve-month sensitivity results are historical checks, not part of the current notebook output.

For each of the 18 differences, estimate its standard error from the difference between the two Sharpe influence functions. Use Bartlett heteroskedasticity- and autocorrelation-consistent (HAC) weights through lag $L-1$ for block length $L$, and recalculate this standard error in every resample. The bootstrap statistic is the resampled difference minus the original difference, divided by its resampled standard error. Inverting its 2.5% and 97.5% quantiles gives a two-sided 95% **individual studentized interval**. These intervals are not simultaneous and do not adjust for choosing a winner.

For the superiority claim, test $H_0: S_{portfolio}-S_{benchmark}\leq 0$ against $H_1: S_{portfolio}-S_{benchmark}>0$. Jointly resample the centered studentized statistics and apply a Romano–Wolf-style stepdown maximum-$t$ procedure to all **18** claims as one family. The resulting adjusted $p$-values are one-sided; reject an individual null at the 5% familywise level only if its adjusted $p\leq0.05$. They are not probabilities that the null is true, nor probabilities of future success. An individual two-sided interval can exclude zero while its multiplicity-adjusted test does not reject.

Inference is approximate and relies on sufficiently stable time-series behavior and the bootstrap and HAC choices. The listed family accounts only for these 18 comparisons, not previous parameter searches, discarded models, the hindsight-selected market basket or selection of the sample. It does not establish that one signal is better than the other signals. The bootstrap conditions on the simulated returns; it cannot correct errors in data, execution or cost assumptions. Sources: [Ledoit and Wolf on robust Sharpe-ratio testing](https://ideas.repec.org/a/eee/empfin/v15y2008i5p850-859.html); [Romano and Wolf on stepdown multiple testing](https://ideas.repec.org/a/ecm/emetrp/v73y2005i4p1237-1282.html); [Lo on Sharpe annualization](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios).

## Reproduced snapshot: 2026-12-15

The input fingerprint was `36bdd8ee898cdb8d402f10c1f02f3d8e5224f1ced577070c7ed8321101f89b5d`. The notebook now displays only the six 60/40 comparisons for six-month blocks, but still computes all 18 comparisons for the adjustment. The historical momentum results were:

| Momentum comparison | Annualized Sharpe difference | Individual 95% interval | Adjusted one-sided $p$ |
|---|---:|---:|---:|
| vs 60/40 | +0.1646 | [0.0203, 0.3317] | 0.0940 |
| vs 100% equities | +0.1951 | [0.0278, 0.3969] | 0.0940 |
| vs cash control | +0.1718 | [0.0310, 0.3324] | 0.0716 |

Momentum had the highest observed portfolio Sharpe. Although its individual intervals exclude zero, **none of the 18 comparisons rejects at the 5% familywise level**. That conclusion also holds for the three- and twelve-month sensitivity settings. This is not proof of equality, or evidence that live performance will match the simulation. Saved results are dated evidence, not a replacement for rerunning the notebook against the intended inputs.
