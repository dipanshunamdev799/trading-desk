# V24 — Complete Model Comparison

The machine-readable comparison contains every new endpoint candidate and every recovered same-clock benchmark, with combined, earlier, later, active and original-disjoint summaries. Counts, diagnostic calibration coefficients, Brier, log loss, CRPS, direction accuracy/balanced accuracy/AUC, return and magnitude errors,80% coverage/width, tails and PIT are retained. Raw case tables and complete laws permit different summaries without rerunning a model search.

## Weekly proper-score leaders

| model | n | disjoint n | brier | crps | mae | magnitude mae | coverage80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V23/residual_worst_environment | 265 | 53 | 0.218097 | 0.010116 | 0.014181 | 0.009714 | 0.822642 | 0.045790 |
| shape_rolling_median_idr | 265 | 53 | 0.218705 | 0.010212 | 0.014173 | 0.009807 | 0.815094 | 0.045664 |
| V23/protected_direction | 265 | 53 | 0.220133 | 0.010180 | 0.014217 | 0.009553 | 0.826415 | 0.045773 |
| V22/secondary_location_beyond_gift | 265 | 53 | 0.220133 | 0.010180 | 0.014217 | 0.009553 | 0.826415 | 0.045773 |
| parent | 265 | 53 | 0.220248 | 0.010090 | 0.014264 | 0.009550 | 0.830189 | 0.045829 |
| V23/component_location_only | 265 | 53 | 0.220248 | 0.010090 | 0.014264 | 0.009550 | 0.830189 | 0.045829 |
| shape_volatility_normalized_median_idr | 265 | 53 | 0.220258 | 0.010139 | 0.014124 | 0.009577 | 0.818868 | 0.045725 |
| V22/secondary_location_domestic_only | 265 | 53 | 0.220368 | 0.010130 | 0.014221 | 0.009525 | 0.830189 | 0.045758 |
| shape_symmetric_median_idr | 265 | 53 | 0.220424 | 0.010078 | 0.014018 | 0.009716 | 0.826415 | 0.045717 |
| shape_student_t_median_idr | 265 | 53 | 0.220460 | 0.010073 | 0.014018 | 0.009628 | 0.822642 | 0.045717 |
| shape_gaussian_median_idr | 265 | 53 | 0.220614 | 0.010075 | 0.014020 | 0.009535 | 0.822642 | 0.045717 |
| shape_state_breadth_median_idr | 265 | 53 | 0.220669 | 0.010147 | 0.014212 | 0.009843 | 0.826415 | 0.045698 |

## Monthly proper-score leaders

| model | n | disjoint n | brier | crps | mae | magnitude mae | coverage80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shape_rolling_median_idr | 217 | 11 | 0.212337 | 0.022705 | 0.029059 | 0.020955 | 0.709677 | 0.071192 |
| shape_chronological_residual_median_idr | 217 | 11 | 0.220968 | 0.022721 | 0.029222 | 0.020766 | 0.705069 | 0.071078 |
| v23_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.029107 | 0.021293 | 0.723502 | 0.071730 |
| V23/parent_with_domestic_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.029107 | 0.021293 | 0.723502 | 0.071730 |
| delayed_shape_correction | 217 | 11 | 0.212425 | 0.022818 | 0.029251 | 0.021250 | 0.718894 | 0.072125 |
| location_error_correction | 217 | 11 | 0.217693 | 0.022849 | 0.029492 | 0.021544 | 0.718894 | 0.071940 |
| shape_volatility_normalized_median_idr | 217 | 11 | 0.214424 | 0.022905 | 0.029331 | 0.021080 | 0.737327 | 0.071383 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.029248 | 0.021185 | 0.705069 | 0.071099 |
| V23/component_historical_shape_only | 217 | 11 | 0.210496 | 0.022911 | 0.029248 | 0.021185 | 0.705069 | 0.071099 |
| shape_state_breadth_median_idr | 217 | 11 | 0.213550 | 0.022991 | 0.029484 | 0.021005 | 0.723502 | 0.071622 |
| signmag_shape_risk_scaled | 217 | 11 | 0.210496 | 0.023002 | 0.029678 | 0.022087 | 0.769585 | 0.086274 |
| random_past_shape_correction | 217 | 11 | 0.219333 | 0.023006 | 0.029573 | 0.021249 | 0.709677 | 0.072472 |

A shared circular21/42-session block bootstrap uses999 replicates. For each horizon, metric and specified reference, a centered standardized maximum across the complete frozen new family gives a simultaneous interval. Unadjusted paired percentile bounds are shown separately. The family is conditional on these experiments; it is not a joint interval across every metric/horizon/reference and it does not adjust unknown prior discretionary searches.

Protected references are the V21 monthly parent, its V23 shape and sign variants, the causal intercept and the actual V23 weekly direction law. This prevents a new method from being called a winner merely for beating an older weaker label. The 53/11 disjoint outcome-window limitation is reflected in saved counts, full phase sensitivity and cautious inference; the 265/217 overlapping rows are not treated as independent.

![Monthly paired proper-score comparisons](monthly-calibration-and-shape.png)

Evidence: [complete-model-comparison.csv](complete-model-comparison.csv) · [paired-family-intervals.csv.gz](paired-family-intervals.csv.gz) · [new-model-ranks.csv](new-model-ranks.csv) · [path-model-comparison.csv](path-model-comparison.csv) · [multihorizon-model-comparison.csv](multihorizon-model-comparison.csv).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
