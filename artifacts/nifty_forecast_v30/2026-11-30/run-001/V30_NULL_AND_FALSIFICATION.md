# NIFTY V30 — Nulls and falsification

## Executive Summary

Conditional null worlds repeat the actual head fits and the model/clock/horizon selection. Additional band, tail-side and endpoint-shape worlds prevent interpreting one favorable proper-score cell as general success.

| hypothesis | metric | selected_parent | selected_clock | selected_horizon | selected_model | gain | worlds | rank_fraction |
|---|---|---|---|---|---|---|---|---|
| H1 | rv_crps | Gaussian_EGARCH | 1500.000000 | 5.000000 | future_scale | -0.000228 | 99 | 0.540000 |
| H2 | rv_crps | Gaussian_EGARCH | 1500.000000 | 5.000000 | term_tilt | -0.000315 | 99 | 0.780000 |
| H3 | rv_crps | Gaussian_EGARCH | 1500.000000 | 5.000000 | fixed_decay | 0.000067 | 99 | 0.120000 |
| H4 | rv_crps | Gaussian_EGARCH | 1500.000000 | 5.000000 | implied_realized | 0.000319 | 99 | 0.020000 |
| H5 | rv_crps | Gaussian_EGARCH | 1500.000000 | 21.000000 | asymmetry | 0.000179 | 99 | 0.410000 |
| H6 | rv_crps | raw_IV | 1500.000000 | 21.000000 | fixed_shape | 0.000262 | 99 | 0.010000 |
| GLOBAL_RV | rv_crps | Gaussian_EGARCH | 1500.000000 | 5.000000 | implied_realized | 0.000319 | 99 | 0.040000 |
| H2_target | band_qlike | Gaussian_EGARCH | 1500.000000 | 21.000000 | term_tilt | -0.019869 | 99 | 0.860000 |
| H5_target | up_semivar_crps | Gaussian_EGARCH | 1500.000000 | 21.000000 | asymmetry | 0.000058 | 99 | 0.420000 |
| H6_target | endpoint_crps | Gaussian_EGARCH | 1815.000000 | 21.000000 | conditional_shape | 0.000034 | 99 | 0.040000 |
| GLOBAL_CONDITIONAL_SCORE_MAX | practical_standardized_max | — | — | — | — | 5.842132 | 99 | 0.420000 |

There are 99 dependence-preserving conditional worlds for the primary RV tests and 99 corresponding target-specific worlds. Common date blocks alternate 21/42 sessions, and upstream protected parameters/paths stay fixed. All correction heads and training-only scalers are refitted; controls and actual choices are reselected. These ranks are not probabilities of model validity and do not remove cumulative V12–V30 historical exposure. The upside-variation selection rank is 0.42 despite favorable individual intervals; band timing is 0.86. The endpoint-shape rank 0.04 accompanies a gain of only about 0.000034, below 0.0001.

Independent CDF-integral checks cover 78,628 C-only RV laws; maximum CRPS/MAE/QLIKE reconstruction error is 8.17e-14, future-target error 2.72e-15, and original protected A replay error 2e-15. All 3384 saved fitted states pass maturity guards; future-information poisons change predictions by zero. Duplicate features, common-random construction, sign/mean constraints and variance aggregation are checked. Scenario convergence uses predeclared dates and nested 512/1024/2048 panels, holding fitted heads fixed.

[Diagnostic band-anchor timing repair](verification/band-anchor-timing-repair.json): initial 15:00 band probabilities and state normalization used the unavailable completed current return; these were recomputed from prior completed sessions. Fitted heads and continuous variance forecasts were unchanged. [Independent numerical receipt](verification/independent-numerics.json), [timing/coherence](verification/timing-coherence-invariance.json), [paired candidate convergence](verification/paired-candidate-convergence.csv), [null scorer equivalence](verification/null-scorer-equivalence.json), [complete gates](validation/fixed-rule-verdicts.csv). Primary RV support requires practical gain 0.0005, positive later cohort, positive 21/42 lower bounds, at least 60% positive phases, preserved calibration/distribution, stronger-parent success and null rank ≤0.05. No deployment is allowed even if a retrospective cell passes.

[Research index](README.md).
