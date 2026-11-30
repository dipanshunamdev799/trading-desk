# V25 — Dynamic Conditional Distributions

Daily log return is modeled as μ+σZ, and arithmetic return as exp(log return)−1. Gaussian and variance-standardized Student-t 6 innovations, empirical prequential residuals, a mirrored symmetric empirical pool and a regularized two-piece Student transform are explicit finite laws. The skew transform is centered/scaled using a fixed 2,049-point reference; its asymmetry ratio is half-shrunk and bounded, not selected on evaluation scores. The empirical pool uses only earlier prequential errors; early insufficient libraries use the declared Student fallback.

Trailing-volatility, implied-volatility, GARCH, GJR, EGARCH and a fixed 50/50 IV/GJR variance combination are controls. V14 already fitted these volatility processes. Monthly refits use only available 2025–2026 daily returns with fixedStudent 6 likelihood. Three GAS fits update location, scale or both. Student 6 scores are7z/(4+z²) for scaled location and7z²/(4+z²)−1 for log scale; persistence is fixed 0.97, location gain bounded[0,0.10], scale gain[0,0.15], with at most two estimated dynamic gains. Location-only GAS uses its fitted fixed scale consistently. Finite optimizer terminal iterates and all convergence flags/messages are retained rather than quietly tuned away. Daily/recursive state bounds remain explicit.

The mechanism follows the likelihood-score construction in [Creal, Koopman and Lucas, Generalized Autoregressive Score Models](https://doi.org/10.1002/jae.1279). A hand-triggered shock update is not called a likelihood-score model. This research fits dynamic location/scale; conditional shape alternatives are training-only fixed shape rules, with no claim of a fitted time-varying tail parameter.

| model | brier | crps | negative_log_density | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- |
| daily_structural_gaussian | 0.252279 | 0.004429 | -3.444957 | 0.782051 | 0.019834 |
| gas_joint | 0.250812 | 0.004372 | -3.470894 | 0.812821 | 0.019657 |
| gas_location | 0.250350 | 0.004457 | -3.406881 | 0.825641 | 0.019635 |
| gas_scale | 0.250016 | 0.004361 | -3.472618 | 0.812821 | 0.019647 |
| structural_empirical_asymmetric | 0.255350 | 0.004439 | — | 0.769231 | 0.019298 |
| zero_egarch_student | 0.250016 | 0.004351 | -3.442644 | 0.830769 | 0.020250 |
| zero_empirical_symmetric | 0.249995 | 0.004393 | — | 0.776923 | 0.019097 |
| zero_garch_student | 0.250016 | 0.004368 | -3.466718 | 0.815385 | 0.019512 |
| zero_gjr_student | 0.250016 | 0.004346 | -3.475557 | 0.810256 | 0.018579 |


The full daily volatility comparison separately scores squared close-return second moments and an intraday-plus-gap quadratic-variation proxy. They are different outcomes and neither converts volatility predictability into sign predictability.

| model | n | n_intraday | second_moment_qlike | intraday_qv_proxy_mae | intraday_qv_proxy_qlike |
| --- | --- | --- | --- | --- | --- |
| daily_ar_gaussian | 390 | 383 | 1.375732 | 0.000056 | 0.477274 |
| daily_structural_gaussian | 390 | 383 | 1.374940 | 0.000056 | 0.478393 |
| gas_joint | 390 | 383 | 1.351869 | 0.000054 | 0.412753 |
| gas_location | 390 | 383 | 1.553380 | 0.000062 | 0.639516 |
| gas_scale | 390 | 383 | 1.351525 | 0.000054 | 0.411883 |
| historical_beta_sign | 390 | 383 | 1.376293 | 0.000056 | 0.478555 |
| historical_drift_gaussian | 390 | 383 | 1.376293 | 0.000056 | 0.478480 |
| innovation_regression_gaussian | 390 | 383 | 1.376717 | 0.000056 | 0.474499 |
| structural_empirical_asymmetric | 390 | 383 | 1.374137 | 0.000056 | 0.477242 |
| zero_egarch_student | 390 | 383 | 1.556567 | 0.000058 | 0.708379 |
| zero_empirical_symmetric | 390 | 383 | 1.375462 | 0.000056 | 0.477370 |
| zero_garch_student | 390 | 383 | 1.374165 | 0.000054 | 0.432023 |
| zero_gjr_student | 390 | 383 | 1.359522 | 0.000050 | 0.372151 |
| zero_trailing_gaussian | 390 | 383 | 1.376293 | 0.000056 | 0.478555 |


[Exact definitions](models/feature-definitions.json) · [All chronological parameters](models/fitted-states.json.gz) · [Daily distributions](daily/laws.npz) · [Independent likelihood derivatives](validation/independent-review-stable.json)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
