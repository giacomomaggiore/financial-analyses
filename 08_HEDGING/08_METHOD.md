# Hedging a European Call: Method and Foundations

This guide explains the pilot in [08_README.MD](./08_README.MD). The [audit and results](./OUTPUT/08_AUDIT_AND_RESULTS.md) document numerical checks and interpretation. Notebook outputs are exploratory and dated; data provenance, distribution treatment, numerical adequacy and risk-neutral pricing assumptions remain limitations.

### Implemented pilot settings

The notebook matches moments using 48 independent 252-return simulated paths after a 252-day burn-in and common random numbers. It weights moment mismatches by a 12-block historical standard-error approximation, floored at 5% of each target magnitude; block dependence makes this a rough objective scale rather than an inference. Three bounded starting points are compared. The chosen fit depends on simulation and the objective, and the starting-point fits differ.

The learned rules use 2,048 training paths and 512 validation paths. Signature depths 1 and 2 and positive ridge penalties $10^{-8}$ through $10^{-2}$ in decade steps are compared; neural widths 16 and 32 are compared and each candidate is configured for 5,000 full-batch Adam steps at learning rate 0.003. Training and validation MSE are recorded after each step, while neural checkpoint selection remains every 10 steps. Each signature candidate is fitted once by ridge; the selected fit's training and validation MSE appear as fixed comparison lines, not an epoch-by-epoch learning history. The best neural validation checkpoint is restored and may occur before the training limit. In the 2026-12-20 run with 1,000 steps, depth 2 and width 32 were selected; the selected neural checkpoint was at step 1,000, so optimization may not have converged. Training premiums use 512 pricing paths per contract; validation and test premiums use 8,000, and each delta uses 4,000. Pricing uses quarter-day substeps; physical test paths and trading decisions remain daily. These choices do not establish numerical or optimization convergence.

## 1. The call and the hedge

A European call gives its buyer a payoff at maturity $T$ when the underlying price $S_T$ is above the strike $K$:

$$H=\max(S_T-K,0).$$

Each contract is at the money at inception, $K=S_0$, and expires after 21 trading sessions, an approximation to one month. The call seller receives a premium at the start but owes this payoff at maturity. To offset the liability, the seller holds some underlying and the remainder in cash. The position is updated daily: a rising underlying can increase the call's value, so owning the underlying can offset part of the seller's loss. The hedge will not generally match every price move exactly.

The hedge is **self-financing**: after the initial premium, changes in the stock position are paid for from the cash account, without adding or withdrawing money. If $h_n$ is the number of underlying units held after rebalancing at $t_n$, and cash earns a continuously compounded rate $r$, then

$$V_{n+1}=h_nS_{n+1}+(V_n-h_nS_n)e^{r(t_{n+1}-t_n)},\qquad V_0=p.$$

Here $p$ is the initial premium and $V_n$ is the hedge portfolio value. The terminal hedging error is

$$E=V_T-H.$$

A positive error is a surplus; a negative error is a shortfall. The pilot uses $r=0$ and 252 trading sessions per year, so $T=21/252$ years. The experiment excludes transaction costs. Daily trading and the use of an adjusted-price proxy are idealizations, not guaranteed executable trades.

## 2. Heston and variance

Volatility describes the scale of price fluctuations; variance is volatility squared. Heston models variance itself as changing over time. A common physical-measure specification is

$$
\begin{aligned}
\frac{dS_t}{S_t}&=\mu\,dt+\sqrt{v_t}\,dW_t^S,\\
dv_t&=\kappa(\theta-v_t)\,dt+\xi\sqrt{v_t}\,dW_t^v,\\
dW_t^S\,dW_t^v&=\rho\,dt.
\end{aligned}
$$

Here $v_t$ is variance, $\mu$ is the assumed price drift, $\theta$ is the long-run variance level, $\kappa$ controls how quickly variance tends toward it, $\xi$ controls variance fluctuations, and $\rho$ describes the correlation between price and variance shocks. This is a simplified model of market behavior, not a promise that real prices follow it. See [Heston (1993)](https://doi.org/10.1093/rfs/6.2.327).

**Physical versus risk-neutral assumptions:** the physical measure generates market paths for training and testing. The risk-neutral measure generates model premiums and Heston delta. For both historical assets, pricing uses SPY's fitted physical variance-process parameters and zero spot drift; the synthetic stress scales both physical and pricing variance parameters. Tesla's separate physical calibration is used only to generate the signature model's training and validation prices, not to price options. Historical adjusted closes do not identify option-implied risk-neutral parameters. The notebook does not isolate the effect of changing the risk-neutral dynamics.

### Physical calibration and simulation

Fit physical parameters using the 1993-01-29 to 2019-12-31 SPY sample. Match daily log-return mean and variance, lag-21 squared-return autocovariance, and the lag-21 cross-moment of a return with a future squared return. Fix $\kappa=2$ per year and fit $\mu$, $\theta$, $\xi$, and $\rho$ using constrained parameters and multiple starting points. Compare fitted and historical target moments and check whether repeated fits give materially different parameters. The fixed $\kappa$ is illustrative, not estimated, and four targets do not guarantee stable or unique identification of the remaining parameters. A poor or unstable fit limits any historical conclusion. The notebook records objective weighting, bounds, and fitting budgets.

Simulate physical variance with daily full-truncation Euler steps and update log price; risk-neutral pricing uses quarter-day steps. The current notebook does not perform a time-step refinement test. Initialize simulated variance from a distribution of pre-holdout 21-return rolling estimates and simulate pre-contract history to warm up the estimator; the estimated distribution is a proxy for true variance. The contract's variance after warm-up need not equal its pre-warm-up draw.

**Variance is not directly observed in historical prices.** Simulation provides a true model variance state, but replay needs an estimate made only from information available at that date. Even if the Heston model were correct, this estimate could be noisy.

### Estimating variance from prices

The selected estimate is rolling variance over $L=21$ daily log returns. Let $R_t=\log(S_t/S_{t-1})$ and let $\bar R_t$ be its mean over those returns. Annualizing with 252 trading days gives

$$
\widehat v_t=\frac{252}{L-1}\sum_{j=0}^{L-1}(R_{t-j}-\bar R_t)^2,
\qquad \widehat\sigma_t=\sqrt{\widehat v_t}.
$$

It measures recent variation, not the true instantaneous Heston state, and may react slowly to changing conditions. A Heston-based particle filter is an alternative but is not selected. The rolling estimate must use only prices available at the decision time; simulated paths also need enough prior history to initialize it. Historical warm-up may use prices preceding the holdout.

### Risk-neutral Monte Carlo pricing

The project will estimate Heston call prices by risk-neutral Monte Carlo, not by an inverse Fourier transform. Starting from the current price and variance, simulate $M$ future paths under the separately specified risk-neutral Heston dynamics. Assuming a zero-dividend underlying and constant cash rate $r$, its price drift under the risk-neutral measure is $r$; variance parameters must also be specified under that measure. Discount and average the simulated call payoffs:

$$
\widehat C_t=e^{-r(T-t)}\frac{1}{M}\sum_{j=1}^{M}\max(S_T^{(j)}-K,0).
$$

The initial estimate is the common premium for the strategies on a contract. For both simulated and historical contracts, condition it on the initial causal variance estimate. Treating that backward-looking estimate as the model state is a plug-in assumption, not an option-implied calibration. Pricing simulations are separate from the physical-measure paths used for training and evaluation; they must not use future realized test-path shocks. A Monte Carlo premium is an estimate of a model price, not an observed option quote.

### Monte Carlo Heston delta

Delta is the sensitivity of the call price to spot while current variance is held fixed:

$$
\Delta_t=\frac{\partial C(t,S_t,v_t)}{\partial S_t}.
$$

A possible numerical cross-check is to bump spot by a small amount $\varepsilon$ in both directions, compute a Monte Carlo call price at each bumped spot, and take the difference. The current notebook does not perform this check:

$$
\widehat\Delta_t=\frac{\widehat C(t,S_t+\varepsilon,v_t)-\widehat C(t,S_t-\varepsilon,v_t)}{2\varepsilon}.
$$

Use the same simulated shocks for both bumps to reduce noise, while keeping variance and all other inputs fixed. For example, if spot is USD 100, $\varepsilon$ is USD 0.50, and the bumped prices are USD 5.70 and USD 5.20, delta is approximately 0.50 units per call. This is an illustration, not a result.

Use the pathwise Monte Carlo estimate as the primary delta. For the standard zero-dividend Heston setup, when variance dynamics do not depend on starting spot and differentiation is valid,

$$
\widehat\Delta_t=e^{-r(T-t)}\frac{1}{M}\sum_{j=1}^{M}
\mathbf{1}_{\{S_T^{(j)}>K\}}\frac{S_T^{(j)}}{S_t}.
$$

An earlier pilot compared 1,000 with 8,000 inner paths and daily with quarter-day pricing steps at selected states; those diagnostics are not part of the current notebook. The current configuration uses 256 simulated test paths and 4,000 inner paths per delta estimate in small batches. These counts are not precision guarantees. Pricing simulation steps are separate from the daily physical-path and trading frequency. A noisy common premium affects every strategy, while noisy Monte Carlo delta estimates directly affect the delta benchmark. Finite training samples also affect both learned rules.

## 3. Three trading rules

- **Heston delta:** the change in the model call price for a small change in spot, holding variance fixed. Holding that many units of the underlying offsets the model price's immediate spot sensitivity. With correlated price and variance shocks, this price delta is not necessarily the stock position that minimizes hedging-error variance.
- **Deep hedging:** a neural network takes current time, normalized spot and variance, and outputs a stock position. Its weights are trained to reduce average squared normalized terminal error over simulated paths. The network can represent nonlinear rules, but training may not find the best possible rule.
- **Linear signature hedge:** summarize the observed path using time-augmented, truncated signature features, then learn a linear rule for holdings using regression on terminal hedging error. Signature features describe aspects of the path and its ordering; a fixed truncation retains only limited information. The variance input must also be available to this rule so the comparison uses the same information.

Both learned strategies use normalized squared terminal error and start with the same premium as delta hedging; the signature training objective additionally penalizes nonconstant coefficients. They share underlying observations, variance estimates, contract terms, trading dates, cash rate, and test paths. The neural rule uses the current state while the linear signature rule also encodes path history. The replay observes the day-$n$ adjusted close, resets its position at that proxy level, then applies it to the next return. This avoids using the next return in the decision but is not evidence of executable same-close fills. These tests compare complete rules, not the isolated effects of nonlinearity or path history. For the existing feature construction and regression, see the [signature notebook](./deep_hedging_signature.ipynb) and [seminar notes](https://giacomomaggiore.com/notes/21-seminar-computational-finance#signature-based-deep-hedging).

For simulated paths $i=1,\ldots,N$, the neural rule minimizes the empirical mean squared terminal error normalized by each path's initial underlying price; this is also the data-fit component of the signature objective:

$$
\widehat{\mathcal L}=\frac{1}{N}\sum_{i=1}^{N}\left(\frac{V_T^{(i)}-H^{(i)}}{S_0^{(i)}}\right)^2.
$$

For the linear signature rule, write $h_n=a^\top\phi_n$, where $\phi_n$ contains a constant and causal signature features. With time measured from zero, define discounted prices $\widetilde S_n=e^{-rt_n}S_n$ and initial premium $p_i$ for path $i$. The regression fits

$$
A_i=\frac{1}{S_0^{(i)}}\sum_n\phi_n^{(i)}(\widetilde S_{n+1}^{(i)}-\widetilde S_n^{(i)}),
\quad y_i=\frac{e^{-rT}H^{(i)}-p_i}{S_0^{(i)}},\quad
\widehat a=\underset{a}{\arg\min}\left[\frac{1}{N}\sum_{i=1}^{N}(A_i^\top a-y_i)^2+\lambda\sum_{j=1}^{p}a_j^2\right].
$$

The signature features are standardized using the training sample; $a_0$ is a constant stock holding and is not penalized. The positive $\lambda$ and signature depth are selected together by unpenalized MSE on separate simulated validation paths. The implementation uses an augmented SVD least-squares solve, not an explicit matrix inverse. At the notebook's zero cash rate, the data-fit term is the same normalized terminal MSE used for evaluation; the penalty changes the signature training objective. Ridge does not guarantee bounded holdings or improved out-of-sample performance. The neural network instead learns a nonlinear rule by numerical optimization.

Even with continuous trading, stochastic variance generally leaves risk that stock and cash alone cannot eliminate. Daily rebalancing adds further hedging error. A learned rule that beats Heston price delta under squared error has not necessarily beaten the best possible stock hedge: the objectives and strategy classes differ.

## 4. Training, validation, and the historical holdout

Training a learned hedge is like practicing in a simulator:

1. Use available SPY prices from 1993-01-29 through 2019-12-31 to fit the physical Heston parameters as described above.
2. Generate simulated paths and train both learned rules using causal rolling variance estimates to reduce terminal squared error. Initialize variance and warm up the rolling estimator without looking at holdout outcomes; latent Heston variance generates prices but is not supplied to the hedge rules.
3. Fix small candidate sets for signature depth and ridge penalty and neural-network settings before selection on separate simulated validation paths, then evaluate on separate simulated test paths. Do not tune on historical outcomes.
4. Freeze the learned weights, feature scaling, selected settings, calibration and pricing rules before the historical replay.

Frozen rules can still change their stock positions each day in response to new prices and causal variance estimates. Freezing means not changing the learned parameters or tuning choices after seeing holdout results. Historical windows are not training examples in the agreed replay design. The historical holdout runs from 2020-01-02 through 2026-09-30 in the inspected data snapshot. Start on the first holdout session and start each subsequent contract at the previous expiry. The inspected snapshot yields 80 complete 21-return windows and 14 unused return intervals; consecutive windows share an endpoint price but not return intervals.

## 5. Two tests and what they reveal

1. **Heston simulation:** evaluate all strategies on new simulated paths, using the same causal variance estimate for every strategy and for the initial model premium.
2. **Historical replay:** apply the frozen rules, one day at a time, to held-out SPY adjusted-price windows, using a common causal variance estimate. For each synthetic contract, start with the same model premium across strategies, update stock and cash positions, and compare the final hedge value with the synthetic payoff. Use non-overlapping windows.

The replay's variance estimate can change as new prices arrive, but it cannot use future prices. Its parameters and any warm-up history must be specified without using holdout outcomes for tuning. Initial premiums can differ between contracts when their starting inputs differ; they must be common to the strategies within each contract. A position uses the observed close and is booked at that same close, without modeling any execution delay.

For intuition, suppose a synthetic contract starts at an adjusted price of USD 100 with a strike of USD 100. If a rule initially holds 0.5 units, it allocates USD 50 to the underlying and puts the remaining premium in the cash account. If that balance is negative, the model assumes borrowing at the same cash rate. The rule rebalances as prices arrive. At expiry, its final portfolio value is compared with the call payoff. This is an illustration, not a chosen contract.

Comparing simulation with replay probes **model-to-history mismatch**: real SPY paths and estimated states may differ from those represented in training. A poor replay result might reflect that mismatch, estimation error, or the rule itself; these tests cannot isolate every cause or identify the separate effect of replacing true variance with an estimate. Strong replay performance also does not guarantee future performance.

The replay is not quoted-option P&L. Adjusted closes do not contain option prices or observed variance; confirm their source and distribution treatment. They represent an adjusted-price proxy, not necessarily the cash flows from holding actual SPY shares. No transaction costs, spreads, commissions, or taxes are modeled.

## 6. Comparing errors

Normalize each terminal error by that contract's initial underlying price: $e_i=E_i/S_0^{(i)}$. The primary metric is the root mean squared normalized error, or normalized RMSE. For $N$ paths or windows,

$$\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}e_i^2},\qquad
\mathrm{RMSE}^2=\bar e^2+\frac{1}{N}\sum_{i=1}^{N}(e_i-\bar e)^2.$$

Normalization makes windows with different starting price levels more comparable. RMSE penalizes large errors, whether they are surpluses or shortfalls. It combines the mean normalized error $\bar e$ and the dispersion of normalized errors. Report mean normalized error, mean and worst normalized shortfall, and normalized turnover. Define shortfall as $\max(-e_i,0)$; average it over all contracts, including zeros for non-losses, and report its maximum. For turnover, sum absolute dollar amounts traded at each rebalance and divide by initial spot. Include the initial entry from zero holdings but exclude final liquidation. Turnover is not a transaction-cost estimate.

### Synthetic variance sensitivity

For each target long-run variance $\theta_a=a\theta$, set $v_{0,a}=av_0$ and $\xi_a=\sqrt{a}\xi$ while retaining $\kappa$, $\rho$, physical drift, and all other contract and numerical settings. This scales the full latent variance process under the same random shocks; it is not a change to initial variance alone. Use the same scaled parameters under the risk-neutral measure for the scenario's common premium and Heston delta. The zero scenario has deterministic physical prices at the unchanged drift and a zero-rate risk-neutral ATM premium of zero. At zero variance, an ATM call's spot derivative has a kink, so the existing strict in-the-money pathwise delta convention is not a unique derivative.

Apply the same baseline-trained and validation-selected learned rules to 256 paired synthetic paths per level, without retraining. The x-axis is annualized long-run variance, not each path's realized variance; RMSE is of terminal error divided by initial spot. Common random numbers reduce noise in comparisons but do not make the scenarios independent. High-variance results primarily test extrapolation outside the training distribution, not the quality of rules retrained for those regimes. Finite test samples, training convergence, model premiums and numerical discretization remain limitations.

### Historical variance groups and cross-asset transfer

Replay SPY and Tesla adjusted-price histories using matching non-overlapping 21-session contract dates. For each asset, fit neural and ridge signature rules on the same simulations calibrated to its pre-2020 prices and select their respective settings on the same independent validation paths. Separately replay the SPY-trained neural rule on Tesla as a transfer comparison. For both assets, retain the SPY-calibrated Heston dynamics for model premiums and delta, initialized with the asset's own trailing 21-return variance estimate; Tesla training premiums use the same SPY-based pricing rule as its historical replay. Classify each asset's holdout contracts into three groups by that inception variance, with thresholds calculated retrospectively across its holdout sample. Report the group count, variance range and median, and each strategy's normalized terminal-error RMSE and median absolute error. The median initial variance is not realized future variance. Although each estimate uses only prior returns, retrospective group boundaries would not be available for a live classifier.

The Tesla neural and signature rules share training and validation paths, but their feature sets, model classes, regularization and optimization remain different; the SPY-trained neural rule is an additional transfer benchmark. Tesla calibration remains sensitive to simulation shocks and parameter bounds, even if its starting-point fits agree. The option premium is SPY-based and is not an observed Tesla option price. Group comparisons are observational, potentially dependent and affected by regime differences beyond variance; small groups do not establish a causal volatility effect or reliable rankings. Median absolute error is less sensitive to outliers than RMSE but can hide tail risk; every contract remains in RMSE. The source describes Tesla prices as split/dividend-adjusted, but identity, currency and corporate-action treatment are unverified, and adjusted-price replay is not executable quoted-option P&L.

**Why the premium matters:** the premium is the hedge's starting capital, and the learned rules are trained against it. With unchanged trades and zero interest, reducing the common premium by USD 2 per share reduces every terminal error by USD 2. For example:

| Strategy | Original errors (USD) | Original RMSE (USD) | Errors with USD 2 less premium | New RMSE (USD) |
|---|---:|---:|---:|---:|
| A | 2, 2 | 2 | 0, 0 | 0 |
| B | -1, 1 | 1 | -3, -1 | 2.24 |

The ranking reverses even though both strategies receive the same premium. With nonzero interest, the premium difference also accrues interest; if the learned rules are retrained, their trades can change as well. No pricing sensitivity test is planned, so this dependence on the model premium remains a limitation of the comparison.

Compare historical errors **in pairs**, using the same window for every strategy. This reveals whether an apparent advantage is consistent or driven by a few episodes. Non-overlapping windows avoid reusing days within the evaluation but are not necessarily statistically independent. Longer maturities mean fewer windows and less informative comparisons. Report the sample dates, number of windows, and error units; treat differences descriptively, not as proof of superiority.

## Further reading

- [Bühler et al., *Deep Hedging*](https://arxiv.org/abs/1802.03042): learning hedging strategies, including settings with trading frictions.
- [Ruf and Wang, *Hedging with Linear Regressions and Neural Networks*](https://arxiv.org/abs/2004.08891): neural approaches and comparison with simpler methods.
- [Abi Jaber and Gérard, *Hedging with memory: shallow and deep learning with signatures*](https://arxiv.org/abs/2508.02759): signature methods for hedging with path dependence.
