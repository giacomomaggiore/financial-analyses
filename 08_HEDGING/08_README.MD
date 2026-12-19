# Hedging a European Call

## Question

How do deep hedging and signature-based hedging compare with daily Heston delta hedging in simulation and on held-out SPY paths?

Start with the intuition: a call seller buys some of the underlying to offset the liability's exposure to price moves and updates that position as the exposure changes. Then define the European call payoff, the self-financing stock-and-cash portfolio, and the terminal hedging error: hedge portfolio value minus the call payoff.

## Strategies

Compare three strategies for the same short European call, hedging with the underlying and cash only. Each contract is at the money at inception ($K=S_0$) and expires after 21 trading sessions, used as a one-month approximation. Rebalance daily.

1. **Heston delta:** estimate the sensitivity of the Heston call price to spot with pathwise risk-neutral Monte Carlo, holding the variance state fixed, at each daily rebalancing date. Check it against common-random-number central differences at selected states. This model delta is not necessarily the minimum-variance stock hedge when spot and variance are correlated.
2. **Deep hedging:** adapt the Heston section of the [existing European-call notebook](https://github.com/giacomomaggiore/ml-finance-insurance/blob/main/3-deep-hedging/3-main.ipynb) to learn holdings from current normalized spot, time, and variance, using squared terminal hedging error normalized by the initial underlying price.
3. **Linear signature hedge:** reuse the causal, time-augmented path features and regression approach from the [signature notebook](./deep_hedging_signature.ipynb) and [seminar notes](https://giacomomaggiore.com/notes/21-seminar-computational-finance#signature-based-deep-hedging), replacing the path-dependent payoff with the same European call and fitting against the same normalized loss. Include variance as an input. The linear rule uses path history while the neural rule uses current state; their feature sets differ.

## Experiment

1. **Controlled simulation.** Train the learned hedges on frictionless Heston spot and true variance paths with separate training, validation, and test samples. All strategies observe the true simulated variance during the primary test. Repeat the test on the same paths with the same frozen rules, replacing true variance with the same causal estimate for every strategy. Keep the strike, maturity, initial premium, cash rate, and rebalancing grid unchanged. Specify physical-measure simulation and risk-neutral pricing parameters separately. With stochastic variance, stock and cash generally cannot eliminate all hedging risk, even with continuous trading.
2. **Historical replay.** Calibrate the physical Heston simulation on the available daily USD [SPY adjusted closes](../data/SPY.CSV) from 1993-01-29 through 2019-12-31. Train and select the learned hedges on simulations, then freeze their rules and tuning before replaying holdout windows from 2020-01-02 through 2026-09-30. Start the first contract on the first holdout session and each subsequent contract at the previous expiry; windows share an endpoint price but not return intervals. Exclude the final incomplete contract. The inspected snapshot contains 8,475 prices, yielding 80 complete windows and 14 unused return intervals; record the exact snapshot when reproducing the experiment. All strategies use the same causal estimate based on 21 preceding daily log returns. Use a common Heston model premium for each contract. This is a synthetic call on an adjusted-price proxy, not a backtest of quoted options or realized option P&L.

For the pilot, fit physical parameters by matching pre-holdout daily log-return mean and variance, lag-21 squared-return autocovariance, and lag-21 return-to-future-squared-return cross-moment. Fix physical mean reversion at $\kappa=2$ per year; fit the other four parameters with constraints and multiple starting points. Compare fitted and historical moments and check fit stability. The fixed value is illustrative, and the remaining parameters may still be weakly identified. Initialize simulated variance from the pre-holdout rolling-variance distribution and simulate prior history to warm up the causal estimator.

Use the physical Heston variance parameters under the risk-neutral measure, with zero cash rate. This is an explicit modeling assumption, not an option-market calibration: adjusted closes do not identify option-implied parameters. Label premiums as model-based. No risk-neutral sensitivity test is planned, so the dependence of the results on pricing assumptions remains unresolved.

Compare the two simulation tests and historical replay to assess the effects of estimated variance and model-to-history mismatch; the comparison cannot isolate every source of mismatch. Exclude transaction costs from all tests. Report RMSE of terminal hedging error divided by each contract's initial underlying price as the primary metric, alongside mean normalized error, mean and worst normalized shortfall, normalized turnover, and an error-distribution chart. Mean shortfall averages over all contracts, including zero for non-losses. Turnover sums absolute traded dollar amounts divided by initial spot, including initial entry but excluding final liquidation; it is not a cost estimate. Show paired errors for historical windows and report simulation and replay separately. Treat differences descriptively, without a preset improvement threshold or a formal uncertainty test.

Estimate each common Heston premium with separate risk-neutral Monte Carlo paths. For simulated contracts, condition the premium on initial true variance and keep it unchanged when replacing variance inputs with estimates; for historical contracts, use the initial estimated variance. Keep pricing paths independent of realized test-path futures. Use a constant zero cash rate, 252 sessions per year, and full-truncation Euler variance with a log-price update. Check pricing and delta estimates for Monte Carlo sampling error and time-discretization error; the daily rebalancing interval is separate from the simulation step.

For an initial MacBook Air M2 pilot, use 256 simulated test paths and 1,000 inner Monte Carlo paths per delta estimate in small batches. Select signature depth and neural settings from small candidate sets fixed before selection on independent simulated validation paths, never historical outcomes. Increase the simulation count and refine the Heston time step to check stability and runtime before choosing the final settings; these pilot counts are not accuracy guarantees. PyTorch is approved; if missing, the shared requirements may be updated after checking affected projects.

The notebook now runs this exploratory pilot. Its saved outputs use the SPY snapshot with SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Source provenance and distribution treatment remain unverified. Fit instability, the selected neural checkpoint reaching the training limit, Monte Carlo noise, discretization and model-premium assumptions limit the results; the numerical budgets are not accuracy guarantees. See [08_METHOD.md](./08_METHOD.md) for the foundations and implemented settings.

### Reproduce

Run [08_main.ipynb](./08_main.ipynb) from the repository root or project directory using the shared Python environment. It requires NumPy, pandas, Matplotlib, SciPy, PyTorch, and Jupyter. SciPy and PyTorch must already be available in that environment; the shared dependency manifest was not changed. The notebook reads the existing SPY file, prints its fingerprint, and performs no downloads. Saved outputs are from the snapshot above, not proof that a later run uses the same input. The holdout has already been inspected during project design, so the historical replay is exploratory rather than a pristine blind evaluation.

## Deliverables

- **`08_main.ipynb`:** an executable Python notebook that reproduces the simulation, replay, comparison table, and chart.
- **[08_METHOD.md](./08_METHOD.md):** a concise guide to the theory and experimental design.


## Research references

- [Heston (1993)](https://doi.org/10.1093/rfs/6.2.327): stochastic volatility and European option pricing.
- [Hull and White (2017)](https://doi.org/10.1016/j.jbankfin.2017.05.006): minimum-variance delta using option data; outside the adjusted-close replay's scope.
- [Bühler et al.](https://arxiv.org/abs/1802.03042) and [Ruf and Wang](https://arxiv.org/abs/2004.08891): deep hedging with frictions and the importance of simple empirical comparators, respectively.
- [Abi Jaber and Gérard](https://arxiv.org/abs/2508.02759): signature-based hedging when the underlying dynamics have memory.
