# Six ways to follow a trend

Some weeks ago, I argued that trend following looks simple in practice: go long on assets that performed well and short those that performed poorly. But there is no single definition of a trend, and the results depend on the model, assumptions, and parameters.

In earlier backtests, I tested a simple trend-following strategy using exponential moving averages and price breakouts, loosely inspired by Andreas Clenow's *Following the Trend: Diversified Managed Futures Trading*. The results were sensitive to lookbacks, cost estimates, and rebalancing frequency. Luckily, trend following is not that boring: you can apply the same intuition with quite different mathematical tools.

This time, I test six signals on the same ten futures markets, first as standalone strategies and then as a 20% sleeve replacing half the bonds in a 60/40 portfolio. A 100% developed-equity index is a second reference point. The question is not just whether a signal earns a good standalone Sharpe ratio, but what it adds to a portfolio.

The [notebook](06_main.ipynb) uses 266 monthly USD returns from February 2002 through March 2024. Equities are the MSCI World USD net total-return index; bonds are the FTSE WGBI Developed Markets USD-unhedged total-return index. Both are non-investable indexes. Trend returns are simulated on a hindsight-selected futures basket whose liquidity was not independently verified. Equity and futures valuation dates differ at 13 marks, affecting 25 monthly return intervals. See the [project brief](06_readme.md) for inputs and limitations.

---

The six signals express the same intuition, but their rules differ. Let $P_t$ be the Panama-adjusted close and $s_t\in\{-1,0,+1\}$ mean short, flat, or long. Signals update on common observation dates; weekly targets fill at the next common close. Sizing uses inverse USD point-P&L volatility within each active asset class and targets equal covariance-based risk contributions across active classes, using 63 trailing common-date moves. The annual risk target is trailing one-calendar-year equity volatility, excluding the decision day. Whole-contract rounding and decision-time limits of 2 times NAV per market and 5 times NAV gross can change the estimated risk shares, which may also differ from realized risk. Later marks or fills can breach those limits: standalone gross notional peaked at 5.22–5.30 times NAV across the six strategies.

Each standalone simulation starts with USD 10 million, earns Fed funds interest on NAV, and pays 5 basis points one way on traded notional plus 0.20% annual roll drag on gross futures notional. These are cost proxies, not observed execution costs; margin and financing spreads are not modeled. The 60/20/20 portfolios scale standalone trend returns rather than trading a separate set of contracts. The 20% sleeve is a capital allocation, not a 20% risk allocation. At a reset, its portfolio's gross market notional is approximately $0.8+0.2G$, where $G$ is the standalone futures gross-notional-to-NAV ratio. This excludes collateral and does not net overlapping exposures; it is not a measure of risk. The diversified portfolios reset at February, May, August, and November month-ends without additional rebalancing costs.

### Time-series momentum

We trade in the direction of the net price move over the past 252 sessions. This is a price difference, not a percentage return on an adjusted futures series.

$$
s_t=\operatorname{sgn}(P_t-P_{t-252}).
$$

### EMA crossover

We go long when the fast exponential moving average is above the slow one and short when it is below. The spans are 32 and 128 sessions. Both averages start at the first close, and signals wait for the slow span's warm-up.

$$
E_t^{(n)}=\alpha_nP_t+(1-\alpha_n)E_{t-1}^{(n)},\qquad
\alpha_n=\frac{2}{n+1},\qquad
s_t=\operatorname{sgn}(E_t^{(32)}-E_t^{(128)}).
$$

### Donchian breakout

The rule is simple: enter on a break of the previous 100-session channel and exit on a break of the opposite 50-session channel. Neither channel includes the current close. We start flat, and entries take precedence, so the signal can reverse directly.

$$
H_{n,t}=\max_{1\le j\le n}P_{t-j},\qquad L_{n,t}=\min_{1\le j\le n}P_{t-j}.
$$

$$
s_t=\begin{cases}
+1 & P_t>H_{100,t},\\
-1 & P_t<L_{100,t},\\
0 & (s_{t-1}=+1\ \text{and}\ P_t<L_{50,t})\ \text{or}\\
  & (s_{t-1}=-1\ \text{and}\ P_t>H_{50,t}),\\
s_{t-1} & \text{otherwise}.
\end{cases}
$$

### Rolling regression

We fit a line to the last 126 closes and trade in the direction of the slope only if the absolute $t$-statistic exceeds 2. A longer lookback generally reacts more slowly, and a higher threshold filters more signals. The statistic is a trend-strength filter, not a significance test on price levels.

$$
P_{t-125+j}=a_t+b_tj+\varepsilon_j,\qquad j=0,\ldots,125.
$$

$$
T_t=\frac{\hat b_t}{\widehat{\operatorname{SE}}(\hat b_t)},\qquad
s_t=\operatorname{sgn}(T_t)\,\mathbf{1}\{|T_t|>2\}.
$$

### Kalman filter

We estimate a changing, unobserved level $\ell_t$ and slope $b_t$. The model treats the close as a noisy observation of the level and trades only the sign of the filtered slope, without looking at future closes.

$$
P_t=\ell_t+\epsilon_t,\qquad
\ell_t=\ell_{t-1}+b_{t-1}+\eta_t,\qquad b_t=b_{t-1}+\zeta_t.
$$

$$
s_t=\operatorname{sgn}\!\left(\mathbb{E}[b_t\mid P_1,\ldots,P_t]\right).
$$

*Funny enough, if you've studied engineering, computer science, or macroeconomic forecasting, you've probably already run into a Kalman filter.*

### Volatility-adjusted directional change

We stay with the trend until price reverses far enough from the most favorable close since the current direction began. Unlike Donchian, that extreme does not expire after a fixed window. The reversal threshold is twice the standard deviation of the prior 63 daily **point changes**, not percentage returns. Higher measured volatility therefore requires a larger reversal, all else equal.

$$
\Delta P_u=P_u-P_{u-1},\qquad h_t=2\,\operatorname{SD}(\Delta P_{t-63},\ldots,\Delta P_{t-1}).
$$

With $H_{t-1}$ the running high while long and $L_{t-1}$ the running low while short, the active-state rule is:

$$
s_t=\begin{cases}
-1 & s_{t-1}=+1\ \text{and}\ H_{t-1}-P_t\ge h_t,\\
+1 & s_{t-1}=-1\ \text{and}\ P_t-L_{t-1}\ge h_t,\\
s_{t-1} & \text{otherwise}.
\end{cases}
$$

The model starts flat at the first eligible close with a positive threshold, enters after a move of at least $h_t$ from that anchor, and resets its extreme on entry or reversal. It would be interesting to vary each signal's parameters and test other markets, but that's another story.

---

## Standalone strategies

For illustration, here's the growth of USD 1 in each standalone strategy. Despite trading on the same intuition, the results are quite different: momentum led with a 9.78% CAGR, Kalman returned 0.97% annualized, and directional change came last at −4.57%.

![Growth of USD 1 in the six standalone trend strategies, 100% equities, and 60/40](OUTPUT/images/standalone-growth.png)

Performance is based on monthly USD returns; worst calendar year excludes partial years, and drawdowns are sampled monthly. Sharpe and Sortino use aligned lagged Fed funds returns, and the information ratio uses 100% equities as its benchmark.

| Signal | Cumulative return | Worst year | CAGR | Ann. volatility | Max drawdown | Sharpe | Sortino | Information ratio | Calmar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 691.12% | −18.51% | 9.78% | 16.06% | −36.41% | 0.5663 | 0.9426 | 0.0785 | 0.2686 |
| EMA | 350.95% | −20.12% | 7.03% | 15.89% | −34.76% | 0.4091 | 0.6802 | −0.0331 | 0.2023 |
| Donchian | 431.78% | −9.14% | 7.83% | 16.80% | −26.35% | 0.4395 | 0.7455 | 0.0048 | 0.2971 |
| Regression | 603.93% | −14.32% | 9.20% | 15.75% | −37.09% | 0.5398 | 0.8919 | 0.0536 | 0.2481 |
| Kalman | 23.82% | −25.80% | 0.97% | 14.48% | −63.25% | 0.0309 | 0.0464 | −0.3156 | 0.0153 |
| Directional change | −64.56% | −26.25% | −4.57% | 13.42% | −78.80% | −0.3972 | −0.5088 | −0.6046 | −0.0580 |

## What changes in a 60/20/20 portfolio?

Now consider six 60/20/20 implementations, each using a different trend signal.

![Growth of USD 1 in the six 60/20/20 portfolios, 100% equities, and 60/40](OUTPUT/images/portfolio-growth.png)

The same monthly USD conventions apply; the information ratio is unavailable for the equity benchmark itself.

| Portfolio | Cumulative return | Worst year | CAGR | Ann. volatility | Max drawdown | Sharpe | Sortino | Information ratio | Calmar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100% equities | 436.50% | −40.71% | 7.87% | 15.57% | −54.03% | 0.4673 | 0.6713 | — | 0.1457 |
| 60/40 | 288.80% | −21.98% | 6.32% | 10.28% | −34.13% | 0.4978 | 0.7329 | −0.3416 | 0.1851 |
| 60/20/20 momentum | 450.52% | −16.12% | 8.00% | 10.08% | −27.98% | 0.6624 | 1.0148 | −0.0827 | 0.2858 |
| 60/20/20 EMA | 393.48% | −17.00% | 7.47% | 9.87% | −27.99% | 0.6238 | 0.9502 | −0.1523 | 0.2668 |
| 60/20/20 Donchian | 407.63% | −15.66% | 7.60% | 9.96% | −27.50% | 0.6311 | 0.9768 | −0.1318 | 0.2765 |
| 60/20/20 regression | 432.66% | −17.96% | 7.84% | 10.00% | −28.86% | 0.6513 | 0.9942 | −0.1051 | 0.2716 |
| 60/20/20 Kalman | 271.22% | −18.14% | 6.10% | 10.02% | −27.49% | 0.4872 | 0.7445 | −0.3419 | 0.2218 |
| 60/20/20 directional change | 189.63% | −14.84% | 4.91% | 10.00% | −29.29% | 0.3759 | 0.5546 | −0.5136 | 0.1678 |

Momentum, EMA, Donchian, and regression had higher Sharpe and Sortino ratios than both benchmarks. All six sleeves had shallower monthly drawdowns and better worst calendar years than 60/40, but Kalman and directional change lowered the CAGR relative to 60/40.

What if we replaced those bonds with cash instead? A quarterly rebalanced 60% equity, 20% bond, and 20% cash control earned a 5.99% CAGR, a 0.491 Sharpe, and a −34.49% monthly maximum drawdown. The momentum portfolio earned 8.00%, 0.662, and −27.98%, respectively. Its Sharpe advantage over the cash control was 0.1718, with an adjusted one-sided $p$-value of 0.0716. Cash helps distinguish adding trend from simply removing bonds, but it is not a risk-matched comparison, and the Sharpe improvement is not conclusive at the 5% familywise level.

The observed Sharpe improvements are not conclusive. The [paired bootstrap](NOTES/paired_sharpe.md) resamples six-month blocks of aligned excess returns with replacement, using the same blocks for all strategies and benchmarks. Each of the 10,000 resamples is the same length as the original sample. The intervals are individual two-sided 95% intervals; the one-sided adjusted $p$-values cover all 18 comparisons, including 12 not shown. Momentum had the smallest adjusted $p$-value among the six displayed comparisons (0.0940). None of the 18 rejected at the 5% familywise level.

| 60/20/20 signal vs. 60/40 | Annualized Sharpe difference | Individual 95% interval | Adjusted one-sided $p$ |
|---|---:|---:|---:|
| Momentum | +0.1646 | [0.0203, 0.3317] | 0.0940 |
| EMA | +0.1260 | [−0.0252, 0.3054] | 0.2011 |
| Donchian | +0.1333 | [−0.0224, 0.3240] | 0.2011 |
| Regression | +0.1535 | [−0.0009, 0.3313] | 0.1456 |
| Kalman | −0.0107 | [−0.1614, 0.1545] | 0.7895 |
| Directional change | −0.1220 | [−0.2684, 0.0406] | 0.9544 |

## Diversification

The reason to replace some bonds with trend need not be higher absolute returns or a claim about alpha. It can be diversification. In this sample, the six standalone strategies had monthly Pearson correlations with equities of about −0.12 to −0.03. The matrix compares trend with equities and the **60/40 portfolio**, not with bonds on their own.

![Pearson correlations of monthly USD returns for standalone trend, equities and 60/40](OUTPUT/images/monthly-correlation-matrix.png)

Low full-sample correlations don't mean the relationship is stable. The trailing 12-month equity correlations move above and below zero, and the signals do not always move together. The event markers provide context, not evidence of causation.

![Trailing 12-month correlations of standalone trend returns with developed equities](OUTPUT/images/rolling-equity-correlation.png)

Another way to look at diversification is to subtract the 60/40 calendar-year return from each 60/20/20 return. Each return compounds its own monthly observations before subtraction. The bars show percentage-point differences for the 21 complete years from 2003 through 2023, not cumulative outperformance. The gap can widen in stressed years, but not every signal helps in the same years. In particular, Kalman and directional change had weaker full-sample returns than 60/40 despite some positive annual gaps. The marked events do not explain the bars.

![Annual 60/20/20 returns minus 60/40 returns for 2003–2023, in percentage points](OUTPUT/images/annual-return-differences.png)

## Trading activity and return attribution

How do these different signals translate into trading? The table reports simulated standalone fills. A market position change includes a resize; a reversal counts as one change and an entry on the new side, but trades both legs for turnover, which is expressed as annual multiples of NAV. Contract counts are not comparable measures of exposure across markets.

| Signal | Long entries | Short entries | Market position changes | Annual turnover / NAV | Median long contracts | Median short contracts |
|---|---:|---:|---:|---:|---:|---:|
| Momentum | 275 | 274 | 15,696 | 43.02 | 891 | 725 |
| EMA | 227 | 225 | 14,798 | 39.33 | 606 | 442 |
| Donchian | 246 | 207 | 10,164 | 39.82 | 511 | 339 |
| Regression | 201 | 192 | 13,245 | 36.86 | 689 | 478 |
| Kalman | 1,234 | 1,232 | 13,683 | 134.10 | 278 | 234 |
| Directional change | 2,018 | 2,017 | 12,466 | 193.17 | 136 | 110 |

Kalman and directional change had annual turnover of about 134 and 193 times NAV, respectively, versus 37–43 for the other signals. They also had the weakest standalone returns. That doesn't establish that turnover alone caused the gap: gross long and short P&L also varied, and trading costs are modeled rather than observed.

Long and short contributions are futures P&L grouped by the position held. Cash is interest on total trend NAV, not a separate allocation when the signal is flat. All contributions below are percentages of January 2002 month-end NAV, the starting point for the reported returns, and add to the net cumulative return before rounding. The last two columns divide by the signed net return, so they need not add to 100% and can exceed it or have the opposite sign.

| Signal | Long | Short | Cash | Trading cost | Roll cost | Total | Long / net return | Short / net return |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 672.23% | 165.09% | 131.19% | −197.09% | −80.31% | 691.12% | 97.27% | 23.89% |
| EMA | 453.58% | −22.80% | 88.49% | −116.45% | −51.88% | 350.95% | 129.24% | −6.50% |
| Donchian | 397.62% | 105.29% | 93.27% | −119.82% | −44.58% | 431.78% | 92.09% | 24.39% |
| Regression | 583.53% | 105.78% | 112.14% | −136.90% | −60.62% | 603.93% | 96.62% | 17.52% |
| Kalman | 317.42% | −103.87% | 43.96% | −207.31% | −26.39% | 23.82% | 1,332.75% | −436.11% |
| Directional change | 172.19% | −95.91% | 24.37% | −151.66% | −13.55% | −64.56% | −266.70% | 148.56% |

### Why do the signals behave differently?

Each model decides differently when a move is large or persistent enough to enter, exit, or reverse a position. Momentum sums 252 point changes, so a small reversal often isn't enough to change its direction. EMA gives different weights to recent and older moves; Donchian waits for channel breaks and can exit to flat; regression can also stay flat when its trend-strength filter is not met. Flat signals can reduce exposure, although resizing still creates turnover.

Kalman estimates a changing slope, but this implementation trades its sign without a neutral band: even a small change around zero can switch a position from long to short or back. Directional change reverses after a retreat of twice the recent daily point-change volatility from the running extreme. The volatility scaling makes the threshold larger when recent moves are more volatile, but an ordinary pullback can still trigger a reversal. Faster reactions may catch genuine turns earlier, but they can also lead to more trading and costs when prices move back and forth.

Here, Kalman and directional change had many more long and short entries and much higher turnover than the other rules. Despite targeting the same trailing equity volatility, their realized standalone volatilities were lower: 14.48% and 13.42%, versus 16.06% for momentum. The target is an estimate, not a guarantee; different positions, costs, caps, and subsequent market moves all affect realized outcomes. These results describe the chosen settings, not the model families in general.

### Why might a simple rule win?

Imagine each daily point change has a steady drift and a random component:

$$
\Delta P_i=\mu+\varepsilon_i.
$$

If the random components are independent, have zero mean, and have standard deviation $\sigma$, the expected drift over $n$ days grows as $n\mu$, while the noise grows as $\sqrt{n}\sigma$. Adding more observations can therefore make a persistent trend easier to distinguish from noise. But if the trend changes direction, a longer lookback can react too slowly; a faster signal is useful only if its gains from reacting outweigh its extra trading costs.

In this sample, momentum earned more futures P&L before costs and traded less than the Kalman and directional-change implementations. Removing the modeled one-way trading charge narrowed roughly half their CAGR gaps to momentum, but did not erase them. Slowing those two rules improved their results, while shortening momentum's lookback hurt it. That suggests the trading horizon and costs mattered here, not that a simpler formula will always win. Details are in the [model audit](06_AUDIT_01.md).

## Conclusion

Saying "trend following" is a bit like going to a restaurant and ordering "food": the broad intuition is clear, but the choices that follow matter. In this backtest, all six trend sleeves cushioned monthly drawdowns relative to 60/40, but only four raised CAGR, and the Sharpe tests do not establish superiority. The ranking describes these signals, parameters, costs, and markets in this sample, not what an investor would necessarily earn.

The next step would be to check synchronized valuations, realistic costs, and an untouched sample before comparing these rules with investable trend ETFs. Where disclosures permit, holdings or return regressions could suggest which signals an ETF resembles, without identifying its rules. Testing other parameters, combining signals, or changing their allocations would make for another exercise.

## Appendix: futures markets

All ten contracts have USD point P&L. Series inception is the first observation in the local provider file, not the contract's launch date. All ten series end on March 28, 2024. See the [source manifest](../data/trend_following_futures/sources_manifest.json) for provenance and limitations.

| Contract | Market | Provider ID | Series inception | Quotation unit | USD per point |
|---|---|---|---|---|---:|
| ES | E-mini S&P 500 | `SP500` | 1982-09-14 | Index points | 50 |
| ZT | US 2-year Treasury note | `US2` | 2000-03-02 | % of par | 2,000 |
| ZN | US 10-year Treasury note | `US10` | 1982-08-30 | % of par | 1,000 |
| 6J | Japanese yen | `JPY` | 1977-06-14 | USD per JPY | 12,500,000 |
| 6B | British pound | `GBP` | 1975-12-16 | USD per GBP | 62,500 |
| CL | WTI crude oil | `CRUDE_W` | 1990-10-16 | USD per barrel | 1,000 |
| NG | Henry Hub natural gas | `GAS_US` | 1990-07-26 | USD per MMBtu | 10,000 |
| GC | Gold | `GOLD` | 1975-04-01 | USD per troy ounce | 100 |
| HG | Copper | `COPPER` | 1995-09-01 | USD per pound | 25,000 |
| ZS | Soybeans | `SOYBEAN` | 1985-09-20 | US cents per bushel | 50 |

## Appendix: signal references

- **Momentum:** [Moskowitz, Ooi, and Pedersen, *Time Series Momentum*](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum). The point-difference rule here is an adaptation, not a replication of their futures excess-return signal.
- **EMA:** [Levine and Pedersen, *Which Trend Is Your Friend?*](https://www.aqr.com/Insights/Research/Journal-Article/Which-Trend-Is-Your-Friend), on moving-average filters. The spans here are illustrative.
- **Donchian:** [IG, *A Trader's Guide to Donchian Channels*](https://www.ig.com/en/trading-strategies/a-trader-s-guide-to-donchian-channels-200218). This version uses closes and its own entry and exit windows.
- **Regression:** [statsmodels, *RollingOLS*](https://www.statsmodels.org/stable/generated/statsmodels.regression.rolling.RollingOLS.html). The trading threshold is specific to this backtest.
- **Kalman:** [statsmodels, *State Space Modeling: Local Linear Trends*](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_local_linear_trend.html). Trading the slope is a separate application of the model.
- **Directional change:** [Petrov, Golub, and Olsen, *Instantaneous Volatility Seasonality of High-Frequency Markets in Directional-Change Intrinsic Time*](https://doi.org/10.3390/jrfm12020054). Their relative-price events are not this volatility-adjusted futures rule.
