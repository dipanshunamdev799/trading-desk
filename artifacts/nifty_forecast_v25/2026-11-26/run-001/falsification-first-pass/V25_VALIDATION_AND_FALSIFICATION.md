# V25 — Validation and falsification

H11 re-ran daily regression, state-transition fitting and causal model selection in the observed world and 39 fixed null worlds. All 217 original monthly origins retain their exact original native 09:10 issues and target/maturity dates; each law uses 512 common-random 21-session recursive paths. The four selection candidates are Ridge/GJR Student, five-session half-life Ridge/GJR, fitted-state VAR/GJR and VAR/GJR with the sign of its transition matrix reversed. A zero-drift GJR Student law is the comparator. A causal external-state VAR delayed by five sessions is an additional diagnostic excluded from the four-candidate search and its null maximum.

## Observed-world results at the registered falsification budget

| model | n | brier | crps | accuracy | cover80 | width80 |
| --- | --- | --- | --- | --- | --- | --- |
| ridge_decay5_gjr | 217 | 0.250696789 | 0.024513712 | 0.502304147 | 0.732718894 | 0.084934217 |
| ridge_gjr_student | 217 | 0.262504789 | 0.025830136 | 0.539170507 | 0.682027650 | 0.085157533 |
| state_fitted_var_gjr | 217 | 0.250504226 | 0.024828778 | 0.557603687 | 0.728110599 | 0.083966823 |
| state_reversed_gjr | 217 | 0.276900788 | 0.026342962 | 0.364055300 | 0.695852535 | 0.084905116 |
| state_shift5_gjr_diagnostic | 217 | 0.271167984 | 0.025905485 | 0.428571429 | 0.728110599 | 0.087763513 |
| zero_gjr_student | 217 | 0.252616144 | 0.024743702 | 0.520737327 | 0.714285714 | 0.084820873 |

The same-world causal Brier selector has Brier 0.256910948 and CRPS 0.024929121; gains versus zero-drift are −0.004294804 Brier and −0.000185419 CRPS. A positive gain means improvement. It selects fitted-state VAR on 95 origins, five-session decay on 72 and fixed Ridge on 50; there are six changes. The selector uses at most 126 earlier fully matured forecasts, requires 30, and otherwise uses the predeclared Ridge/GJR fallback. Each origin's choice, exact training count and last eligible maturity are retained. This 512-draw panel is separate from the primary 1,024-draw comparison.

## Conditional block-refit reference

| statistic | observed | null_count_at_least_observed | rank_fraction | null_mean | null_min | null_max |
| --- | --- | --- | --- | --- | --- | --- |
| selected_brier_gain | -0.004294804 | 5 | 0.150000000 | -0.025505118 | -0.066353143 | 0.036299851 |
| selected_crps_gain | -0.000185419 | 8 | 0.225000000 | -0.001606818 | -0.004915996 | 0.002116375 |
| best_brier_gain | 0.002111918 | 9 | 0.250000000 | -0.009610862 | -0.047083543 | 0.036299851 |
| best_crps_gain | 0.000229990 | 10 | 0.275000000 | -0.000460388 | -0.002888822 | 0.002116375 |

There are 39 null replicates, so the minimum possible one-sided rank fraction is 0.025. These are conditional randomization references for the bounded four-candidate family. They do not adjust for the cumulative V1–V25 research search or the broader primary panel, establish independent future performance, or create 39 fresh histories. All history through 2026-11-17 is research-exposed. Neither the causal selector nor the retrospective best candidate establishes a robust H11 improvement.

The null construction centers and reorders the complete available prequential standardized log-innovation tape in contiguous 21-session blocks without replacement. The randomized tape contains 390 sessions from 2025-04-24; the first 76 observations, which lack prequential fits, remain unchanged. The removed center is −0.035251343801. There are eighteen full 21-session blocks and one 12-session block. Each world rebuilds every overlapping monthly target and endogenous lag-return input, refits daily Ridge coefficients and preprocessing under the original 252-session/maturity rules, re-estimates the state VAR at all 217 origins, and repeats past-only selection. Both return innovations and their pairing with following state innovations change. The original four exogenous-state tapes, causal scale tape and GJR calibrations/initial variances remain fixed as conditioning variables. The numeric VAR A matrix can therefore be identical across worlds even though it is recomputed: conditional on the same exogenous transitions, its data and regularization do not change; the jointly sampled return/state residual law does change. No realized future state is inserted into a recursive forecast. This experiment tests location/alignment and bounded selection conditional on the observed state/risk tapes; it does not test a full joint market null or GARCH parameter estimation.

## Information and duplication sentinels

All 13 checks passed, including an independent observed-world reproduction of all 390 daily Ridge fits and 217 VAR fits, and full-law tests at the first/middle/last monthly origins for zero, fixed Ridge, fitted-state and reversed-state generators. Replacing current/future raw returns, candles and risk observations and future feature vectors leaves past-only fits and complete generated OHLC hashes unchanged; the legitimate current as-of feature row remains fixed. Appending an exact duplicate feature leaves fitted predictions and complete law hashes byte-identical. The independent observed refit's maximum coefficient, forecast-mean and VAR discrepancies are all zero. The direct uniform-law CRPS/probability scorer agrees with the archived pure Law implementation within 1e-14. An additional 54 selected observed/null/shifted-control full-OHLC laws were reconstructed from saved fits and source tapes with identical float32 endpoint arrays and full path hashes.

## Complete experiment custody

The archive retains 52,080 monthly laws with exact 512-atom endpoint support, uniform 1/512 weights, probabilities, Brier, CRPS, issue/target/maturity clocks and selected identities. This represents 26,664,960 joint paths and 559,964,160 simulated daily candles. Full 21-session OHLC supports for every law are losslessly reconstructible from the retained counterfactual tape, per-world exact daily/VAR fits, immutable primary risk preparation, fixed random seed, unchanged simulate function and each law's full-OHLC SHA256. Each world retains 780 daily coefficient/preprocessing fits and 434 ordinary/shifted monthly VAR/residual states: 31,200 daily fits and 17,360 VAR fits overall. Source versions and input hashes were fixed before the run and rechecked after it. Editorial spacing in this report was cleaned after completion; registered code, models, supports and statistics were unchanged.

Evidence: [registration](falsification/registration.json), [ranks](falsification/ranks.csv), [all world statistics](falsification/world-statistics.csv), [observed cohort leaderboard](falsification/observed-leaderboard.csv), [information/duplicate sentinels](falsification/invariance-tests.json), [full-law replay sentinels](falsification/exact-replay-tests.json), [full provenance and custody](falsification/receipt.json). Per-world endpoint supports, coefficient/VAR states, complete recipes, case scores and selector traces are under `falsification/worlds/`.
