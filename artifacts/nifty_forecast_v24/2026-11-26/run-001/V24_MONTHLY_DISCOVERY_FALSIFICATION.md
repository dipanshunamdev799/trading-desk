# V24 — Monthly Discovery Falsification

The V23 monthly discovery survives as a useful retrospective candidate, but V24 does not turn it into independent evidence. Direct family-adjusted comparisons against the V21 parent remain inconclusive. Simple causal calibration does not recover most of the point-estimate gain; timing delays, donor changes and episode concentration limit the claim of new date-specific information.

| model | gain | paired lower | paired upper | simultaneous lower | simultaneous upper |
| --- | --- | --- | --- | --- | --- |
| v23_shape | 0.013323 | -0.000269 | 0.032849 | -0.010596 | 0.037242 |
| v23_sign_mass | 0.013323 | -0.000269 | 0.032849 | -0.010596 | 0.037242 |
| shape_rolling_median_idr | 0.011482 | 0.004210 | 0.021583 | -0.001430 | 0.024394 |
| shape_state_volatility_median_idr | 0.011606 | 0.001802 | 0.027599 | -0.007586 | 0.030799 |

## Direct shape/sign refit and reselection

| statistic | observed | null mean | exceedances | bounded rank fraction | minimum fraction |
| --- | --- | --- | --- | --- | --- |
| best_shape_gain | 0.011496 | 0.023986 | 26 | 0.675000 | 0.025000 |
| selected_shape_gain | 0.009912 | 0.018167 | 23 | 0.600000 | 0.025000 |

Before fitting the bounded null family, registered four shapes: expanding, last 126, symmetric and volatility-conditioned history. In each of 39 synthetic worlds, contiguous21-session blocks of the observed2025+ daily log-return series are permuted without replacement. All overlapping21-session labels are recomputed. Four shape libraries and two causal calibrators are refitted using that world’s prior matured labels; a shape is reselected from earlier matured forecast losses. Each probability is imposed coherently on the original parent atoms by the exact sign projection.

The maximum observed shape gain against the causal intercept is0.011496;26 of 39 null worlds match or exceed it, giving the bounded rank fraction0.675. The past-only selected-shape gain is0.009912;23 of 39 null worlds exceed it, fraction0.600. These synthetic stationary-block references do not support the discovery. They are not exact randomization p-values under nonstationarity, do not refit inherited V21 models and do not adjust the entire V1–V24 search or all 24 shape-map variants.

## Additional challenges

| model | n | brier | crps |
| --- | --- | --- | --- |
| library_delayed21_matured_donors | 217 | 0.215481 | 0.023015 |
| past_blocked_shape_adjustment | 217 | 0.219920 | 0.023009 |

| omitted training episode | model | n | brier | crps |
| --- | --- | --- | --- | --- |
| 2026-01 | intercept | 217 | 0.241062 | 0.023934 |
| 2026-01 | rolling_shape | 217 | 0.211011 | 0.022670 |
| 2026-03 | intercept | 217 | 0.226002 | 0.023124 |
| 2026-03 | rolling_shape | 217 | 0.212936 | 0.022738 |
| 2026-06 | intercept | 217 | 0.220553 | 0.022997 |
| 2026-06 | rolling_shape | 217 | 0.212081 | 0.022460 |
| 2026-09 | intercept | 217 | 0.222380 | 0.023013 |
| 2026-09 | rolling_shape | 217 | 0.212337 | 0.022701 |

Training-episode exclusion actually removes the stated January/March/June/September 2026 donor or calibration-fitting observations and refits the law; it is not merely deletion of test rows. The 21-mature-donor library delay differs from the five-issue probability delay. All disjoint calendar phases, both cohorts, leave-month tests, symmetric shapes, random donors, persistent random corrections and the strongest favorable block deletion remain in the record.

Evidence: [shape-sign-null-registration.json](shape-sign-null-registration.json) · [shape-sign-null-summary.csv](shape-sign-null-summary.csv) · [shape-sign-null-fitted-states.json.gz](shape-sign-null-fitted-states.json.gz) · [shape-sign-null-recipes.json](shape-sign-null-recipes.json) · [training-episode-exclusion-cases.csv.gz](training-episode-exclusion-cases.csv.gz) · [falsification-laws.npz](falsification-laws.npz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
