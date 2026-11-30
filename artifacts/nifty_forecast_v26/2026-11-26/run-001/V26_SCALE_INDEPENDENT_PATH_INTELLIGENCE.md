# V26 — Scale Independent Path Intelligence

## Executive Summary

The tested state-conditioned geometry models do not establish a reliable scale-independent forecasting advantage. Absolute range can improve while normalized range and efficiency deteriorate; this is why scale and shape cannot be treated as the same target. The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation, bootstrap or extra forecast row creates independent market evidence.

| horizon | model | range_crps | normalized_range_crps | efficiency_crps | variance_hhi_crps | rv_mae |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | independent_days | 0.008735 | 0.294944 | 0.167813 | 0.086000 | 0.056303 |
| 5 | temporally_shuffled | 0.008148 | 0.296402 | 0.170967 | 0.084001 | 0.051501 |
| 5 | positioning_joint | 0.008481 | 0.297491 | 0.171357 | 0.084110 | 0.053305 |
| 5 | momentum_joint | 0.008385 | 0.297593 | 0.170405 | 0.084253 | 0.053492 |
| 5 | unconditional_joint | 0.008417 | 0.297873 | 0.170195 | 0.084025 | 0.052995 |
| 5 | fixed_scale_shape | 0.008671 | 0.298070 | 0.170967 | 0.084001 | 0.048282 |
| 5 | independent_scale_shape | 0.008400 | 0.298070 | 0.170967 | 0.084001 | 0.051119 |
| 5 | joint_joint | 0.008264 | 0.298070 | 0.170967 | 0.084001 | 0.051501 |
| 5 | geometry_tilt | 0.008249 | 0.298285 | 0.171599 | 0.084428 | 0.051403 |
| 5 | volatility_joint | 0.007715 | 0.298823 | 0.169579 | 0.083789 | 0.047492 |
| 5 | breadth_joint | 0.008397 | 0.298831 | 0.171078 | 0.084482 | 0.052998 |
| 5 | zero_gjr_control | 0.006212 | 0.307495 | 0.164969 | 0.082140 | 0.040896 |
| 21 | independent_days | 0.019381 | 0.238974 | 0.096421 | 0.028303 | 0.050909 |
| 21 | geometry_tilt | 0.017862 | 0.241452 | 0.099498 | 0.030666 | 0.048921 |
| 21 | zero_gjr_control | 0.014096 | 0.241617 | 0.096525 | 0.026808 | 0.037332 |
| 21 | positioning_joint | 0.018205 | 0.242766 | 0.100703 | 0.029905 | 0.049944 |
| 21 | unconditional_joint | 0.018206 | 0.244440 | 0.100511 | 0.029820 | 0.049799 |
| 21 | joint_joint | 0.017974 | 0.244474 | 0.100420 | 0.030201 | 0.049002 |
| 21 | independent_scale_shape | 0.017997 | 0.244474 | 0.100420 | 0.030201 | 0.048969 |
| 21 | fixed_scale_shape | 0.019226 | 0.244474 | 0.100420 | 0.030201 | 0.046593 |
| 21 | breadth_joint | 0.017975 | 0.244866 | 0.100048 | 0.030011 | 0.049068 |
| 21 | volatility_joint | 0.017187 | 0.244945 | 0.100156 | 0.030797 | 0.047585 |
| 21 | momentum_joint | 0.018207 | 0.244972 | 0.100810 | 0.030493 | 0.049102 |
| 21 | temporally_shuffled | 0.018379 | 0.247697 | 0.100420 | 0.030201 | 0.049002 |


Six fixed information families compare unconditional history, volatility, momentum, positioning, breadth and a joint state. Inputs are origin-known past RMS/IV ratio, momentum 5/21, past efficiency/variance concentration, financial rotation, equal-weight spread, FII positioning/HHI, corporate reaction, breadth and lagged guarded constituent-contribution concentration. Kernel transforms use only past mature donors, bandwidth 1 and 50% uniform shrinkage; duplicate features are canonicalized. The geometry-tilt model fits three standardized targets—efficiency, normalized range and variance HHI—with Ridge 125 and tilt strength 0.25, then conservatively combines the tilt with the historical conditional law. Realized future geometry is a label, never an origin predictor.

Joint sampling retains each donor's future-risk ratio together with its normalized shape. The independent scale-shape control deliberately breaks that pairing; fixed-scale shape uses an explicitly degenerate future-RV approximation. Equal normalized-geometry scores between joint/independent/fixed-scale arms are a useful invariance consequence because their shape donor support is the same, not three independent discoveries. Temporal shuffling preserves cumulative endpoint, close-return RV and efficiency while changing order-dependent excursions and persistence; it tests a distinct property.

| horizon | geometry | n | spearman_future_rv | classification |
| --- | --- | --- | --- | --- |
| 5 | efficiency | 461 | -0.039656 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | normalized_range | 461 | -0.387535 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | normalized_drawdown | 461 | -0.086857 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | variance_hhi | 461 | 0.054560 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | largest_variance_share | 461 | 0.046992 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | direction_change_fraction | 461 | 0.068583 | descriptivejointoutcomes, noforecastorcausalclaim |
| 5 | excursion_imbalance | 461 | -0.018967 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | efficiency | 445 | 0.060287 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | normalized_range | 445 | -0.092933 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | normalized_drawdown | 445 | -0.226872 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | variance_hhi | 445 | 0.318556 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | largest_variance_share | 445 | 0.307778 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | direction_change_fraction | 445 | 0.434075 | descriptivejointoutcomes, noforecastorcausalclaim |
| 21 | excursion_imbalance | 445 | -0.050409 | descriptivejointoutcomes, noforecastorcausalclaim |


Those correlations are between realized outcomes, not forecasting or causal evidence. The additional realized-risk-stratified table is also an outcome-conditioned diagnostic; future risk never becomes a forecast-origin feature. Primary paired family intervals against unconditional, volatility-only and strongest protected path laws are retained. The 39-world refit/reselection null does not support the small selected range gain; normalized range deteriorates. Generic path simulation, efficiency, Markov states and historical matching already appeared beforeV26; the incremental questions here are scale-shape dependence, matched component attribution and chronological geometry forecasting.

[Scale/shape scores](analysis/path-summary.csv) · [Matched family intervals](analysis/path-family-intervals.csv.gz) · [Realized-risk strata](analysis/realized-risk-conditioned-shape.csv) · [Falsification](V26_VALIDATION_AND_FALSIFICATION.md)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
