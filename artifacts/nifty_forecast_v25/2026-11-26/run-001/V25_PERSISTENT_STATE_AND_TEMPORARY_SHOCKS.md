# V25 — Persistent State And Temporary Shocks

Four external states—financial leadership, equal-weight participation, FII positioning and corporate count—use training-only median/SD transforms and a Ridge 25 VAR shrunk toward 0.8I, with spectral radius capped 0.98. Joint empirical residuals pair return innovations with next-state errors only when both are already observed. The simulation compares unchanged external states, fixed 0.5 mean reversion, fitted VAR, reversed VAR and an unrelated randomized state process. Missing future reports are never read from subsequent actual feature rows. States are filtered/observed as of origin, not retrospectively smoothed latent states.

State forecasting error and return forecasting are separate tests:

| method | field | squared_error | absolute_error |
| --- | --- | --- | --- |
| estimated_VAR | FII_index_futures_d 21 | 0.215877 | 0.278133 |
| estimated_VAR | count 9 | 0.322485 | 0.440391 |
| estimated_VAR | domestic_rotation_finance | 0.719798 | 0.647368 |
| estimated_VAR | eq500_spread 5 | 0.310180 | 0.429760 |
| persistence | FII_index_futures_d 21 | 0.179509 | 0.255439 |
| persistence | count 9 | 0.331753 | 0.441035 |
| persistence | domestic_rotation_finance | 0.857663 | 0.701168 |
| persistence | eq500_spread 5 | 0.324908 | 0.439027 |
| reversed_VAR | FII_index_futures_d 21 | 5.295542 | 1.524489 |
| reversed_VAR | count 9 | 3.568645 | 1.575338 |
| reversed_VAR | domestic_rotation_finance | 2.812380 | 1.303899 |
| reversed_VAR | eq500_spread 5 | 3.167074 | 1.361515 |
| training_mean | FII_index_futures_d 21 | 1.689438 | 0.835098 |
| training_mean | count 9 | 1.165964 | 0.894173 |
| training_mean | domestic_rotation_finance | 1.213241 | 0.849589 |
| training_mean | eq500_spread 5 | 1.037710 | 0.776567 |


| horizon | model | brier | crps | auc | coverage 80 |
| --- | --- | --- | --- | --- | --- |
| 5 | direct75_state_fitted_var_gjr 25 | 0.222953 | 0.010064 | 0.707496 | 0.833962 |
| 5 | direct75_zero_gjr_student 25 | 0.224741 | 0.010104 | 0.701577 | 0.822642 |
| 5 | ridge_gjr_student | 0.254086 | 0.010953 | 0.563554 | 0.747170 |
| 5 | state_fitted_var_gjr | 0.250287 | 0.010937 | 0.573256 | 0.747170 |
| 5 | state_mean_revert_gjr | 0.255211 | 0.011074 | 0.542129 | 0.758491 |
| 5 | state_persistence_gjr | 0.250860 | 0.010905 | 0.571610 | 0.754717 |
| 5 | state_random_gjr | 0.258150 | 0.011087 | 0.547846 | 0.743396 |
| 5 | state_reversed_gjr | 0.258214 | 0.011195 | 0.518365 | 0.750943 |
| 5 | zero_gjr_student | 0.254565 | 0.010991 | 0.418688 | 0.750943 |
| 21 | direct75_state_fitted_var_gjr 25 | 0.213453 | 0.022842 | 0.797843 | 0.755760 |
| 21 | direct75_zero_gjr_student 25 | 0.213665 | 0.022900 | 0.793529 | 0.723502 |
| 21 | ridge_gjr_student | 0.262777 | 0.025831 | 0.591803 | 0.695853 |
| 21 | state_fitted_var_gjr | 0.257882 | 0.025091 | 0.563374 | 0.741935 |
| 21 | state_mean_revert_gjr | 0.281807 | 0.026561 | 0.430198 | 0.737327 |
| 21 | state_persistence_gjr | 0.242850 | 0.024657 | 0.648361 | 0.751152 |
| 21 | state_random_gjr | 0.262196 | 0.025785 | 0.593572 | 0.691244 |
| 21 | state_reversed_gjr | 0.286832 | 0.026850 | 0.398706 | 0.718894 |
| 21 | zero_gjr_student | 0.252780 | 0.024724 | 0.560224 | 0.714286 |


The audit detected a material first-pass implementation error: the state Ridge had been trained in units of trailing 21-session sample SD, but recursive μ was multiplied by conditional GJR SD and the trailing-SD feature was replaced by GJR SD. The corrected implementation maintains a scenario-specific 21-return buffer, recomputes its sample SD, scales Ridge μ in the fitted units and uses GJR solely for innovation noise. Every state's first-session μ must equal the original chronological fitted daily μ to1e−13. Raw current external fields are preserved at session 1; the persistence control holds them raw, and dynamic alternatives update only after that first session. This gives a meaningful matched state comparison. The full original results, code and null archives remain preserved; corrected primary/precision/H11 runs use the same seeds and candidate family.

V9 already tested EW Ridge/Kalman/adaptive regimes and V14 already simulated states. The incremental question here is whether daily-supervised fitted state transitions add to matched zero/held controls. No persistent economic return component is established merely by low state-variable forecast error or a retrospective state-model point lead.

[State predictions](models/state-forecast-cases.csv.gz) · [Correction receipt](engineering-amendments/recursive-correction.json) · [First-pass custody](engineering-amendments/recursive-first-pass/manifest.json) · [Corrected refit nulls](V25_VALIDATION_AND_FALSIFICATION.md)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
