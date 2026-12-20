# Project Log

## 2026-12-19

- Recorded the agreed European-call comparison: daily Black–Scholes delta, deep hedging, and linear signature hedging, with controlled simulation followed by held-out SPY replay.
- Inspected the prior notebooks and confirmed that the local SPY input contains adjusted closes, not option quotes. The replay is therefore scoped to a synthetic call.
- Removed the optional transaction-cost sensitivity; both experiments will exclude transaction costs.
- Documentation only; no notebook was run. The exact contract parameters and historical split remain to be specified before evaluation.

### Heston-only revision

- Replaced the previous simulation and delta benchmark with Heston throughout the project brief, as requested. Both experiments remain frictionless.
- Distinguished model delta from a minimum-variance hedge and documented the need for causal variance estimates and explicit risk-neutral pricing assumptions in the SPY replay.
- Documentation only; no notebook was run. The information set, Heston parameters, contract terms, and historical split remain open.

### Variance tests and methods guide

- Recorded the agreed comparison of true variance, estimated variance on the same simulated paths, and estimated variance in held-out historical replay. The replay will use hedges trained on simulations calibrated before the holdout.
- Added a concise guide to the finance, learning methods, premium sensitivity, replay, and interpretation so the experimental choices and their limitations are explicit.
- Documentation only; no notebook was run. Contract terms, sample dates, calibration, risk-neutral pricing assumptions, and the causal variance estimator remain open.

### Monte Carlo pricing and delta

- Recorded risk-neutral Monte Carlo as the agreed approach for Heston premiums and delta, and added pricing, delta, variance-estimation, and learning formulas to the methods guide.
- Distinguished shared premium error, delta-estimation error, and Heston discretization from daily rebalancing. The variance estimator, numerical scheme, delta estimator, and pricing parameters remain open.
- Documentation only; no notebook was run and no numerical results were produced.

### Contract and sample decisions

- Recorded the 21-session at-the-money call, the 1993-2019 calibration and 2020-2026 holdout dates, the 21-return rolling variance estimate, and normalized-error RMSE.
- Documented the assumed risk-neutral variance parameters, the agreed initial Monte Carlo pilot, and PyTorch approval. These choices make the comparison reproducible without treating model premiums as option quotes.
- Documentation only; no notebook was run or dependency installed. Physical calibration, cash rate and time convention, data provenance, discretization, and final numerical budget remain open.

### Pilot design decisions

- Recorded moment-matching calibration with fixed physical $\kappa=2$ per year, lag-21 targets, and minimal fit and stability checks; documented the risk of weak identification.
- Specified zero cash rate, 252-session years, full-truncation Euler variance, log-price updates, pathwise Monte Carlo delta with a finite-difference check, and variance initialization and premium rules.
- Recorded the different learned-rule inputs, simulation-only model selection, historical window schedule, downside and turnover definitions, and removal of risk-neutral sensitivity testing.
- Documentation only; no notebook was run. Inspected the local SPY snapshot and counted 80 complete historical windows with 14 unused return intervals. Data provenance and distribution treatment, remaining calibration and training details, and final numerical budgets remain unresolved. No data or dependencies were changed.

### Exploratory notebook implementation

- Implemented and executed the educational Heston, neural and linear-signature hedging notebook, including causal rolling variance, independent simulated samples, frozen historical replay, paired errors, turnover and pricing/delta diagnostics. Explanatory Markdown gives the financial intuition, equations and limitations.
- Input: existing `data/SPY.CSV`, 8,475 prices from 1993-01-29 to 2026-09-30, SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Its provider and distribution treatment remain unverified; it is an adjusted-price proxy, not quoted option data. No shared data or dependencies were changed.
- Pilot: 2,048 training, 512 validation and 256 simulated test paths; three calibration starts; signature depths 1 and 2; neural widths 16 and 32; 512 training-pricing and 8,000 evaluation-pricing paths; 4,000 delta paths; four risk-neutral substeps per day. An initial 1,000-versus-8,000-path and daily-versus-quarter-day diagnostic informed the exploratory budgets. The notebook contains exact seeds, bounds and weighting.
- Validation: notebook executed top-to-bottom; self-financing, scaling, straight-line signature, causality, historical variance warm-up and pathwise-versus-finite-difference delta checks passed. The replay yielded 80 windows and 14 unused return intervals. Python 3.13, NumPy 2.4.6, pandas 3.0.3, SciPy 1.15.3 and PyTorch 2.12.0 were available; pandas emitted an existing numexpr-version warning.
- Unresolved: calibration starting points give different parameters, the selected neural checkpoint reached the 300-step limit, pricing and time-discretization checks do not establish convergence, and risk-neutral sensitivity was not tested. Historical outcomes had been inspected during design; comparisons are descriptive and exploratory, not a pristine blind test. The first full refined execution took about 99 seconds after calibration on this machine.

### Line-by-line notebook explanations

- Added explanatory comments to every code line and a purpose and logic overview before each function, without changing the analysis.
- Validated that each code cell's Python syntax tree, saved outputs, and metadata were unchanged. The notebook was not rerun; existing outputs remain dated evidence and the limitations above remain unresolved.

### Rolling-variance-only smoke test

- Changed both learned rules' training and validation, simulated testing, Heston delta, and all model premiums to use the causal 21-return rolling variance estimate. Heston's latent variance remains internal to path generation. Retained the three strategies but removed the full-information test, leaving simulated and historical comparisons.
- Executed the complete notebook with 20 neural training steps per candidate and the existing simulation and pricing budgets; saved these smoke-test outputs in the notebook. The selected signature depth was 2, the selected neural width was 16, and its best checkpoint was step 10. Increase `EPOCHS` before the longer run; this short run is not evidence of the final hedge ranking.
- Input: 8,475 SPY adjusted prices from 1993-01-29 to 2026-09-30, SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Reproduced 80 historical windows with 14 unused return intervals. Validated all four premium arrays against repeated seeded calculations from their respective estimated variances, both learned rules' causality on five simulated paths, sample shapes, six finite summary rows, and the 21-return simulated and historical warm-up estimates.
- The notebook ran in Python 3.13 and emitted the existing pandas/numexpr version warning. Source provenance and distribution treatment remain unverified; calibration instability, short training, model-premium assumptions, and Monte Carlo/time-step uncertainty remain unresolved. The user had removed the earlier notebook diagnostic section; this run did not reproduce its pricing/delta refinement checks.

### Educational diagnostics plots

- Added training and validation MSE at matching ten-step checkpoints for the selected neural network, marking its selected checkpoint. Retained the actual holdings used in each replay, and plotted all three strategies against normalized adjusted SPY for the first historical contract. Added paired historical differences in absolute normalized error versus Heston delta; these differences are not RMSE.
- Re-executed the complete notebook at the existing 20-step smoke-test setting using SPY SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Validated checkpoint timing and losses, holdings and their reproduced errors and turnover, first-window dates, all four plot outputs, and exact agreement of the displayed summary metrics with the pre-change run. Existing code comments were preserved. Visually inspected the three new plots.
- The selected width-16 network's best checkpoint was step 10. This short run does not establish convergence or support final comparisons; increase `EPOCHS` before the longer run. The existing pandas/numexpr warning and the previously recorded data, model, and numerical limitations remain unresolved.

### Plot captions and portfolio-value illustration

- Added a self-financing portfolio-value plot for the first historical synthetic contract, using the same positions and common premium as the replay and showing the call payoff only at expiry. Added a caption, intuition, and reading guidance to each of the six figures, including the limitation that intermediate portfolio values are not option-marked hedging errors.
- Re-executed the notebook with 20 neural training steps and the existing simulation budgets on SPY SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Verified that all six figures have rendered captions, that the new portfolio paths start at the premium and reconcile with daily gains and terminal hedging errors, and that all displayed comparison metrics match the prior run. Existing comments and function definitions were preserved; visually inspected the new figure.
- The first 2020-01-02 to 2020-02-03 contract's payoff was zero. This one example is not representative, and the 20-step run is a smoke test rather than a final comparison. The previous pandas/numexpr warning and data, model, and numerical limitations remain unresolved.

## 2026-12-20

### Documentation and 1,000-step run

- Updated the brief and methods guide to match the two-test notebook, its current 4,000-path delta budget and the planned 1,000 neural steps per candidate. Clarified that the finite-difference delta check and time-step refinements are not in the current notebook. Corrected the displayed Heston shock-correlation equation without changing the simulation.
- Replaced the six segmented plot captions with two-sentence printed explanations and clarified the figure and panel titles. Retained existing code comments apart from updating their obsolete training-step counts.
- Executed the complete notebook at 1,000 steps per candidate on 8,475 SPY adjusted prices from 1993-01-29 to 2026-09-30, SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Validated 100 ten-step checkpoints per candidate, selection and saved model losses, six finite strategy results, 80 historical windows and 14 unused intervals, self-financing portfolio identities, and all six rendered figures and explanations. Inspected the figures and confirmed the corrected equations render with KaTeX.
- The run selected signature depth 2 and neural width 32. Both widths had their best checkpoint at step 1,000; the selected network may not have converged. This remains exploratory: the holdout was previously inspected; SPY provenance and distribution treatment, physical calibration stability, risk-neutral model sensitivity, and Monte Carlo and time-step accuracy remain unresolved. The existing pandas/numexpr warning persists.

### Learning comparison and simulated-path spaghetti

- Expanded the simulation illustration to 25 color-matched spot paths and rolling variance estimates. The latent Heston variance remains internal to simulation and is not supplied to the hedges.
- Recorded neural training and validation MSE after every optimizer step, retaining checkpoint selection only at every tenth step. Added the selected signature fit's training and validation MSE as fixed horizontal reference lines; the least-squares signature fit has no epochs. Both methods use validation for selection, so the plotted validation comparison is not a final test.
- Re-executed the notebook with 1,000 steps per neural candidate and SPY SHA-256 `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Checked 25 plotted price/variance pairs, color alignment, per-step losses, ten-step checkpoint eligibility, fixed signature reference values and all six figures; visually inspected both revised plots. Signature selection, neural selection and displayed strategy metrics matched the previous run.
- The run again selected signature depth 2 and neural width 32 at step 1,000; optimization may not have converged. The existing pandas/numexpr warning, previously inspected holdout, unverified SPY provenance and distribution treatment, and model and numerical limitations remain unresolved.
