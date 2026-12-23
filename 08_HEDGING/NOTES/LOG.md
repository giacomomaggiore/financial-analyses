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

### Log-scaled learning plot

- Set both axes of the neural/signature learning comparison to logarithmic scales so training-step progression and low MSE differences are easier to inspect; data and checkpoint selection are unchanged.
- Validation: compiled and rendered the learning-plot section with positive sample values; confirmed both axis scales are logarithmic and limits are positive. The full notebook was not rerun.

## 2026-12-21

### Synthetic variance sensitivity

- Added a sensitivity experiment with eight long-run variance levels from 0 to 1, scaled initial variance and variance shocks, common random numbers, and scenario-consistent risk-neutral premiums and deltas. Kept the learned strategies frozen and retained existing simulation and training budgets. Saved normalized RMSE and mean error to `OUTPUT/variance_sensitivity.csv` and a three-line chart to `OUTPUT/images/variance_sensitivity.png`.
- Executed the necessary calibration, simulation, 5,000-step training, and sensitivity cells on the existing SPY snapshot; checked that unit scaling reproduces the baseline paths, rolling variance and premiums exactly, and that the zero-variance scenario has deterministic prices and zero premium. Each level uses 256 paths. The input fingerprint was `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`.
- The notebook changed during the run, so its sensitivity result displays were recovered from the generated CSV and image rather than copied from the execution kernel. The sensitivity run's selected model checkpoint was not captured separately. The existing notebook's current 5,000-step output selects width 16 at step 4,950 and signature depth 2, but does not independently prove which checkpoint produced the recovered CSV. The full notebook was not re-executed after merging.
- Replotted the same CSV as one chart with three lines; verified each line against all eight CSV values, compiled the changed cell, visually inspected the plot, and checked that the notebook embeds the saved image. High-variance scenarios stress fixed rules outside their training regime; the results remain sensitive to finite samples, calibration, premiums, training and discretization. The existing pandas/numexpr warning persists.

### SPY and Tesla historical variance groups

- Trained the SPY models once with the configured 5,000-step budget, then froze the same SPY-calibrated dynamics and selected neural and signature rules for both SPY and Tesla. Replayed 80 non-overlapping 21-session contracts per asset, from 2020-01-02 through 2026-09-10, leaving 14 return intervals unused. Grouped each asset's contracts retrospectively by inception variance into 27, 26 and 27 contracts. This describes historical regimes rather than a controlled variance intervention or live classifier.
- SPY SHA-256: `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029`. Tesla SHA-256: `8cf57b3a545b7932ed917255478386a5ea3c530f0c9b5a3f2a3c6735a13ca38e`. Tesla is the normalized TSLA series from the November 2026 S&P 500 snapshot, with Yahoo recorded as its source; the provider describes adjusted closes as split/dividend-adjusted. Security identity, currency and corporate-action treatment are not independently verified. The SPY provider and distribution treatment remain unverified.
- Selected neural width 16 at step 4,950, fingerprint `e969c37fda22d9a11d9216da5414695beae282a8c3a4e5966560c41630b8a03d`; selected signature depth 2, fingerprint `88f16153303cb5c416310fa897d00c1a717deae2d7bf9d0eed828b9a895b0cc3`. Fingerprints cover model arrays, not a saved model checkpoint. Saved grouped and per-contract CSVs and two three-line charts with independent y-scales in `OUTPUT/`.
- Independently recomputed all 160 inception variances from preceding returns and all 18 grouped RMSEs from per-contract errors; checked date continuity, group sizes, model inputs, plotted line values and the input fingerprints. The numerical run executed the necessary notebook cells, not the entire notebook; the plot alone was subsequently redrawn from the unchanged CSV for readability. The existing pandas/numexpr warning persists.
- Tesla had 62.0% of decision-time variance estimates above the 99th percentile of the SPY simulated training estimates. In Tesla's low-variance group, the first contract accounts for 74.8% of the signature rule's total squared error. This is a small, exploratory, out-of-distribution replay with model-based premiums rather than quoted options; it does not identify a causal volatility effect or establish general rankings. Cross-asset differences can reflect jumps, other market conditions, premium misspecification and model transfer, as well as variance.

### Ridge and separately trained Tesla signature

- Replaced the signature strategy's unregularized fit throughout the notebook with ridge on standardized features, leaving the constant stock position unpenalized. Jointly select depth 1 or 2 and $\lambda\in\{10^{-8},\ldots,10^{-2}\}$ on independent simulated validation paths, minimizing unpenalized normalized error MSE. SPY and synthetic tests use the SPY-calibrated signature; Tesla has a separate model trained and validated on simulations calibrated to Tesla's 2010–2019 prices. Both replays retain the SPY-based Heston premiums and delta and the frozen SPY-trained neural rule. Tesla training premiums use the same SPY-based pricing assumption as its replay.
- Re-executed the full notebook with 5,000 neural steps and existing simulation and pricing budgets. SPY selected depth 2 and $\lambda=0.001$; Tesla selected depth 2 and $\lambda=0.01$, the largest candidate, so the grid does not establish an optimal penalty. Selected neural width 16 at step 4,950. The input snapshots have the same SPY and Tesla SHA-256 hashes recorded above. The Tesla calibration fits converged from all three starts for seed 100; an independent seed-101 check produced materially different parameters, with drift and correlation at bounds. Calibration stability remains unresolved.
- Kept primary RMSE over every contract and added median absolute normalized error to the summary, grouped CSV and a separate historical chart. Recomputed all 18 RMSEs and medians independently from per-contract errors; confirmed unchanged Heston/neural errors, premiums, dates and variance groupings versus the pre-ridge replay. Tested ridge first-order conditions, unpenalized intercept, coefficient shrinkage and invalid penalties, and verified the default simulator reproduces the prior SPY paths exactly. Inspected the two updated historical figures.
- The prior unregularized SPY-trained signature's Tesla low-variance RMSE was 0.3701; the separately trained Tesla ridge model's is 0.0344. The first Tesla contract's normalized error fell from 1.6627 to 0.1114, contributing 38.9% of the new group's squared error; its median absolute error rose from 0.0170 to 0.0198. This comparison changes both regularization and the training distribution, so it does not isolate ridge's effect. The Tesla signature and SPY-trained neural rule are not equally asset-tailored. Historical outcomes were already inspected, group samples remain small, and the existing pandas/numexpr warning persists.

## 2026-12-22

- Audited the full workflow and recorded findings in [08_AUDIT_AND_RESULTS.md](../OUTPUT/08_AUDIT_AND_RESULTS.md). Unified the existing calibration and historical window logic, removed the duplicate SPY contract display (the combined CSV retains every row), eliminated a duplicate premium computation, and clarified Markdown and stale comments without deleting code comments. Integrated concurrent notebook cleanup and kept the agreed model designs and numerical settings.
- Recomputed all historical grouped metrics and verified all 160 signature replay errors with a separate cash ledger. Tested pathwise delta against finite differences and the Black–Scholes limit, probed pricing resolution and sample influence, and compared Tesla ridge with matched-training OLS. The March 2020 window changes SPY's overall RMSE ranking in a leave-one-out check; Tesla ridge shrinks peak holdings but does not improve overall RMSE relative to matched OLS. No holdout tuning was performed.
- Verified exact equality of refactored calibration and window inputs and of representative pricing outputs. All notebook code cells also ran in sequence at reduced budgets with scratch outputs. No new production-budget run was needed; all three full-run CSVs are unchanged. The audit does not establish numerical convergence or executable historical P&L; asset-specific Tesla training remains asymmetric and input provenance remains unverified.

## 2026-12-22

- Audited the contract, causality, calibration, risk-neutral pricing and delta, ridge objective, neural selection, replay, and reported metrics. Consolidated repeated notebook prose and removed unused pricing calculations and bookkeeping without changing seeds, strategy assumptions, comments' coverage, or recorded outputs.
- Verified both price fingerprints against the notebook, independently reconstructed all 160 contract dates and inception variances and all 18 grouped metric rows, and reconciled the 24 saved sensitivity RMSEs to displayed precision. Notebook validation and Python compilation passed. Focused tests confirmed bit-for-bit agreement for simulated spot, estimated variance, premiums, and delta across four variance scales, including batch boundaries; separately checked the cash ledger, causal signature features, ridge first-order conditions, and zero-variance delta convention. No full rerun or output regeneration; saved simulation and neural-training results were inspected, not retrained.
- SPY replay RMSE was 118.0, 123.3, and 105.3 bp of initial spot for Heston, neural, and signature respectively. The signature beat Heston in absolute error on 34 of 80 contracts. Omitting the two contracts starting 2020-03-04 and 2020-04-02 for an influence check reverses the ranking (83.9, 80.1, and 95.5 bp); the primary all-contract metrics are unchanged. Fixed-position common premium shifts of up to 50 bp in either direction did not change the SPY or Tesla winner; this is not risk-neutral repricing or retraining.
- Independently changing calibration seed 100 to 101 moved SPY long-run variance from 0.0571 to 0.0330 and correlation from -0.885 to -0.584; Tesla drift and correlation hit their bounds. At three illustrative pricing states, pathwise delta agreed with a common-shock bump within 0.0001; the 4,000-path delta sampling standard errors were 0.0045 to 0.0084 units. Higher path counts and finer steps were spot checks, not end-to-end ranking or convergence tests. Prioritized follow-ups are alternate calibration seeds and test windows, a matched Tesla training experiment, and stronger stock-only benchmarks. Data provenance, live fill assumptions, risk-neutral parameters, and robustness outside this sample remain unresolved.

### Article figures and results

- Filled the article's seven bracketed placeholders with Italian explanations, simulation and SPY tables, and three figures exported directly from saved notebook outputs. Marked added and corrected prose in bold and corrected nearby claims that conflicted with the notebook, including training, variance sensitivity and Tesla transfer.
- Validated figures against their embedded notebook bytes, reconciled tables with the displayed notebook summary, and checked image links and remaining placeholders. The notebook was not rerun; its outputs remain dated evidence. Historical limitations and calibration uncertainty remain unchanged.

- Added a March 4–April 2, 2020 SPY case to the article, with daily spot, holdings and hedge portfolio values. Rebuilt the selected SPY signature fit and neural checkpoint from the notebook and replayed the original SPY batch using the original seeds. Both model fingerprints, the opening premium, and all three terminal errors matched the saved run. No full notebook rerun or change to the underlying results; the example is an influential window, not representative trading evidence.
- Exported an English-labeled version of the March chart and linked it from the article. Rebuilt the same selected models and replay; verified their fingerprints, premium and terminal errors against the saved outputs. Preserved the Italian image and did not rerun the full notebook.
- Added short, bold explanations to the existing article structure for the March contract, the three rules, simulated versus historical results, the March influence check and the conclusion; left the variance/Tesla section and existing sentences unchanged. Checked the influence figures against the saved contract errors. No notebook rerun.

### Matched Tesla neural and signature training

- Parameterized the existing neural trainer and evaluator so Tesla's neural and signature rules use the same 2,048 Tesla-calibrated training paths, 512 independent validation paths and SPY-based model premiums. Selected neural widths 16 and 32 over the existing 5,000-step budget; Tesla selected width 32 at step 3,680. Retained the SPY-trained neural replay separately in the per-contract CSV and a comparison table. Both historical variance charts retain the same three primary strategy lines and now show asset-specific learned rules. SPY, Heston pricing, delta and signature settings are unchanged.
- Re-executed only the necessary calibration, simulation, selected SPY checkpoint, historical replay and Tesla training/reporting cells in a separate kernel; did not run the full notebook or synthetic stress cell. Restored the SPY width-16 checkpoint at step 4,950 and verified its SHA-256 `e969c37fda22d9a11d9216da5414695beae282a8c3a4e5966560c41630b8a03d`; the Tesla neural fingerprint is `19005aeab9eb8b7cc10c501604be5dcdbe48e33f7b7b74798d6ab5d1e8525ba7`. Input fingerprints were SPY `6c9d6023ae0aa176a55527882fec5b52e5992f095afc4dd4c4a2e7ca0a6e6029` and Tesla `8cf57b3a545b7932ed917255478386a5ea3c530f0c9b5a3f2a3c6735a13ca38e`.
- Reconciled all 160 contract dates, variance estimates and premiums, the unchanged SPY, Heston and signature errors, and the retained SPY-trained neural transfer errors against the preceding saved run. Independently recomputed all 18 group RMSEs, medians and mean errors; verified both chart files and notebook-embedded figures. Tested deterministic neural training, explicit data dependence and checkpoint validation loss; notebook schema and Python cells compile.
- Over 80 Tesla contracts, normalized RMSE was 2.316% for Heston, 2.419% for the Tesla-trained neural hedge, 3.371% for Tesla signature and 3.749% for the SPY-trained neural transfer. The corresponding median absolute errors were 1.346%, 1.223%, 2.376% and 1.735%. Differences are exploratory: the holdout was already inspected; pricing remains SPY-based, model classes and inputs differ, and the SPY and Tesla neural widths and checkpoints were independently selected. Calibration instability, source limitations, finite training and omitted costs remain unresolved.

## 2026-12-23

- Audited the article against the notebook, figures and saved results. Limited article edits to percentage display and table markup; left substantive corrections for the audit report.
- Matched both price fingerprints, recalculated overall and grouped metrics from the 160 saved historical rows, checked the March 2020 price and payoff, and tested the influence of excluding one or both early-2020 SPY windows. The March call's terminal losses were 2.051% to 6.304% of initial spot. Historical errors were aggregated from the saved replay, not regenerated.
- Reproduced the signature stress at the three highest variance levels without writing notebook outputs. At long-run variance 1, the five largest errors accounted for 86.429% of squared error, not 80% of RMSE. Removing those five leaves a 17.454% RMSE, so the stress result is not solely due to those paths. No full notebook rerun or change to research assumptions.
- Reproduced all six synthetic baseline table entries at article precision and retrained the selected width-16 neural candidate, recovering its validation checkpoint at step 4,950. The learning trace drops both in the first ten steps and around steps 125-200; it does not establish convergence or test performance by step.
- Corrected the article's March 2020 normalized losses and identified its synthetic contract and model premium; corrected the variance-stress contribution and the RMSE excluding five paths using the checks above. No notebook results or research assumptions changed.

### Notebook readability and correctness review

- Rewrote notebook Markdown to describe the implemented contract, model, estimators, training, replay, and reporting, with concise equations and intuition. Removed historical-version discussion and prospective work from those cells. Formatted code, replaced opaque neural tensor names, and consolidated repeated error metrics. Preserved all 360 existing code comments, correcting typos and the description of the nine ordered second-level signature integrals.
- Corrected the neural trainer's implicit unit-initial-spot assumption: both trading increments and payoff-minus-premium targets are now divided by each contract's initial spot. Existing notebook inputs start at one, so this fixes general price-scale consistency without changing the configured experiment. Calibration, seeds, candidate grids, numerical budgets, and research assumptions are unchanged.
- Added three focused regression tests covering neural price-scale invariance, shared metrics and invalid errors, and causal signature holdings with an independent self-financing cash ledger. Confirmed the normalization test fails before the fix and passes afterward. All tests, notebook schema validation, Python compilation, Ruff's undefined/unused-name checks, and whitespace checks pass. Embedded outputs and their execution metadata are preserved; they are not presented as newly executed notebook outputs.
- Executed every notebook code cell at the configured production budgets, including all four 5,000-step neural candidates and all eight variance scenarios, with exports redirected to session scratch storage. Reproduced all three existing CSVs exactly: 24 sensitivity rows, 18 grouped metric rows, and 160 paired historical contracts. Recovered the SPY width-16 checkpoint at step 4,950 and Tesla width-32 checkpoint at step 3,680 with their recorded fingerprints. Both input fingerprints match the snapshots above. Shared data and project outputs were not overwritten.
- The initial post-run cash-ledger checker subtracted neural holdings in float32 and introduced rounding differences of about $3\times10^{-8}$; this was a checker issue, not a discrepancy in the notebook's gains calculation. Corrected the checker to promote holdings before subtraction and tested the ledger identity with both float32 and float64 positions. This reproduction verifies the configured implementation, not data provenance, calibration stability, or numerical convergence.
