# V25 — Synthetic Mechanism Experiments

Eight synthetic mechanisms were run separately from real data: no directional signal, persistent location, temporary location, scale-only predictability, leverage, latent sign-state shifts, structural breaks and nonlinear misspecified transitions. There are 12 fixed seeds per environment,360 observations, rolling 126-observation estimation windows and 53 evaluation origins per seed/horizon. The resulting 50,880 analytical-law cases are simulated experiments, not additional NIFTY observations.

Five controls compare direct horizon regression, fitted daily AR iteration, held-state iteration, wrongly reversed persistence and zero drift at 5/21 sessions. Daily β is shrunk with fixed 25 penalty; fitted persistence has fixed 5 shrinkage. Each row stores the complete Gaussian-log-return/lognormal-arithmetic-return law μlog/σlog, permitting exact sign probabilities, CRPS and intervals. Even in leverage, break and latent environments, this is an intentionally misspecified Gaussian approximation, not an oracle.

| environment | model | n | brier | crps | coverage 80 | width 80 | beta_mse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| break | direct_horizon | 636 | 0.254803 | 0.027500 | 0.671384 | 0.094860 | 0.000003 |
| break | iterated_fitted | 636 | 0.253745 | 0.027028 | 0.716981 | 0.098519 | 0.000004 |
| break | iterated_hold | 636 | 0.268390 | 0.028628 | 0.716981 | 0.104769 | 0.000004 |
| break | iterated_wrong | 636 | 0.249859 | 0.026747 | 0.691824 | 0.095690 | 0.000004 |
| break | zero_drift | 636 | 0.250000 | 0.026749 | 0.688679 | 0.095677 | 0.000002 |
| latent_shifts | direct_horizon | 636 | 0.245879 | 0.024459 | 0.643082 | 0.083362 | 0.000001 |
| latent_shifts | iterated_fitted | 636 | 0.233363 | 0.023152 | 0.770440 | 0.099897 | 0.000000 |
| latent_shifts | iterated_hold | 636 | 0.237411 | 0.024665 | 0.830189 | 0.118431 | 0.000000 |
| latent_shifts | iterated_wrong | 636 | 0.247887 | 0.024280 | 0.710692 | 0.092940 | 0.000000 |
| latent_shifts | zero_drift | 636 | 0.250000 | 0.024427 | 0.705975 | 0.092868 | 0.000002 |
| leverage | direct_horizon | 636 | 0.289574 | 0.038298 | 0.633648 | 0.112407 | 0.000002 |
| leverage | iterated_fitted | 636 | 0.259599 | 0.035197 | 0.710692 | 0.127001 | 0.000001 |
| leverage | iterated_hold | 636 | 0.269756 | 0.036172 | 0.701258 | 0.129291 | 0.000001 |
| leverage | iterated_wrong | 636 | 0.250257 | 0.034315 | 0.720126 | 0.125570 | 0.000001 |
| leverage | zero_drift | 636 | 0.250000 | 0.034292 | 0.718553 | 0.125558 | 0.000000 |
| misspecified_transition | direct_horizon | 636 | 0.239451 | 0.026658 | 0.677673 | 0.089118 | — |
| misspecified_transition | iterated_fitted | 636 | 0.236291 | 0.026061 | 0.740566 | 0.100859 | 0.000001 |
| misspecified_transition | iterated_hold | 636 | 0.229519 | 0.026010 | 0.787736 | 0.112231 | 0.000001 |
| misspecified_transition | iterated_wrong | 636 | 0.248236 | 0.027232 | 0.688679 | 0.095794 | 0.000001 |
| misspecified_transition | zero_drift | 636 | 0.250000 | 0.027370 | 0.688679 | 0.095717 | — |
| null | direct_horizon | 636 | 0.269132 | 0.021980 | 0.683962 | 0.080166 | 0.000001 |
| null | iterated_fitted | 636 | 0.263351 | 0.021367 | 0.789308 | 0.092717 | 0.000000 |
| null | iterated_hold | 636 | 0.281200 | 0.022757 | 0.759434 | 0.095639 | 0.000000 |
| null | iterated_wrong | 636 | 0.250537 | 0.020530 | 0.797170 | 0.091402 | 0.000000 |
| null | zero_drift | 636 | 0.250000 | 0.020499 | 0.801887 | 0.091394 | 0.000000 |
| persistent | direct_horizon | 636 | 0.222946 | 0.024917 | 0.676101 | 0.085605 | 0.000001 |
| persistent | iterated_fitted | 636 | 0.217538 | 0.023826 | 0.745283 | 0.099798 | 0.000000 |
| persistent | iterated_hold | 636 | 0.213003 | 0.024309 | 0.779874 | 0.109715 | 0.000000 |
| persistent | iterated_wrong | 636 | 0.246801 | 0.025937 | 0.680818 | 0.093768 | 0.000000 |
| persistent | zero_drift | 636 | 0.250000 | 0.026149 | 0.676101 | 0.093728 | 0.000002 |
| scale_only | direct_horizon | 636 | 0.276473 | 0.017649 | 0.690252 | 0.063305 | 0.000000 |
| scale_only | iterated_fitted | 636 | 0.254310 | 0.016534 | 0.794025 | 0.074269 | 0.000000 |
| scale_only | iterated_hold | 636 | 0.262775 | 0.017332 | 0.798742 | 0.076624 | 0.000000 |
| scale_only | iterated_wrong | 636 | 0.249947 | 0.016183 | 0.790881 | 0.073348 | 0.000000 |
| scale_only | zero_drift | 636 | 0.250000 | 0.016176 | 0.790881 | 0.073337 | 0.000000 |
| temporary | direct_horizon | 636 | 0.252630 | 0.022343 | 0.753145 | 0.087770 | 0.000008 |
| temporary | iterated_fitted | 636 | 0.250207 | 0.022248 | 0.778302 | 0.094142 | 0.000001 |
| temporary | iterated_hold | 636 | 0.265939 | 0.027472 | 0.907233 | 0.165739 | 0.000001 |
| temporary | iterated_wrong | 636 | 0.250013 | 0.022233 | 0.776730 | 0.093262 | 0.000001 |
| temporary | zero_drift | 636 | 0.250000 | 0.022225 | 0.778302 | 0.092963 | 0.000002 |


Persistent fitted iteration can improve on direct learning in a controlled environment, but the outcome depends on true persistence, shrinkage and model misspecification. Such success does not establish that the NIFTY daily conditional mean has the required strength or stability. The first synthetic pass mistakenly used an effectively duplicated linear eighth environment and compared direct β/h to a structural β. All original outputs/code are preserved; the eighth world now uses state-dependentφ=0.95 above zero/−0.5 below zero, and direct β recovery uses the correct sum-of-powers exposure. Break-world recovery targets use exposure-weighted β; nonlinear-world structural direct recovery is left undefined. No market candidate or parameter was selected using the correction. A metadata-only sentence correction is also recorded.

When parsing CSV, literal environment name `null` must be preserved with keep_default_na=False; it is a valid DGP name, not a missing row. All eight worlds are retained. Independent review checked 80 analytical CRPS values by CDF quadrature, with maximum error 1.12e−15, and confirmed the seven unaffected environments retain identical laws/scores.

[All synthetic laws and cases](synthetic/cases.csv.gz) · [Eight-world summary](synthetic/summary.csv) · [Seeds/contracts](synthetic/recipes.json) · [Correction custody](engineering-amendments/synthetic-correction.json)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
