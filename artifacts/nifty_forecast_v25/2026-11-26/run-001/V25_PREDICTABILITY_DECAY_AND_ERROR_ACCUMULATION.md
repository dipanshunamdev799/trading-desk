# V25 — Predictability Decay And Error Accumulation

The same 217 monthly-origin joint laws provide every cumulative and disjoint-segment comparison, avoiding different-origin explanations for horizon decay. Session 1,2–3,4–5,6–10,11–15 and 16–21 segment returns use endpoint log differences from the same scenario. Later segments are forecasts at the original issue time; they are not updated with subsequently observed returns.

| horizon | model | brier | crps | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- |
| 1 | gas_location_scale | 0.251541 | 0.004904 | 0.760369 | 0.020086 |
| 1 | ridge_decay5_gjr | 0.250148 | 0.004908 | 0.764977 | 0.019151 |
| 1 | ridge_gjr_student | 0.250148 | 0.004908 | 0.764977 | 0.019151 |
| 1 | state_fitted_var_gjr | 0.250877 | 0.004882 | 0.778802 | 0.020663 |
| 1 | zero_gjr_student | 0.251541 | 0.004882 | 0.774194 | 0.019146 |
| 3 | gas_location_scale | 0.251911 | 0.008265 | 0.774194 | 0.035841 |
| 3 | ridge_decay5_gjr | 0.257161 | 0.008425 | 0.769585 | 0.033501 |
| 3 | ridge_gjr_student | 0.258078 | 0.008458 | 0.764977 | 0.033504 |
| 3 | state_fitted_var_gjr | 0.251260 | 0.008326 | 0.792627 | 0.035365 |
| 3 | zero_gjr_student | 0.254141 | 0.008300 | 0.774194 | 0.033481 |
| 5 | gas_location_scale | 0.251698 | 0.010295 | 0.797235 | 0.046725 |
| 5 | ridge_decay5_gjr | 0.256324 | 0.010462 | 0.741935 | 0.043019 |
| 5 | ridge_gjr_student | 0.258074 | 0.010558 | 0.751152 | 0.043030 |
| 5 | state_fitted_var_gjr | 0.252926 | 0.010424 | 0.751152 | 0.045167 |
| 5 | zero_gjr_student | 0.255175 | 0.010340 | 0.751152 | 0.042983 |
| 10 | gas_location_scale | 0.250987 | 0.015200 | 0.783410 | 0.066334 |
| 10 | ridge_decay5_gjr | 0.252860 | 0.015079 | 0.764977 | 0.059658 |
| 10 | ridge_gjr_student | 0.255862 | 0.015366 | 0.774194 | 0.059709 |
| 10 | state_fitted_var_gjr | 0.254065 | 0.015158 | 0.788018 | 0.062649 |
| 10 | zero_gjr_student | 0.256550 | 0.015154 | 0.764977 | 0.059589 |
| 15 | gas_location_scale | 0.251069 | 0.019583 | 0.755760 | 0.081769 |
| 15 | ridge_decay5_gjr | 0.252682 | 0.019382 | 0.764977 | 0.072547 |
| 15 | ridge_gjr_student | 0.261497 | 0.020059 | 0.746544 | 0.072666 |
| 15 | state_fitted_var_gjr | 0.252152 | 0.019286 | 0.797235 | 0.075779 |
| 15 | zero_gjr_student | 0.255728 | 0.019541 | 0.746544 | 0.072453 |
| 21 | gas_location_scale | 0.248691 | 0.024609 | 0.751152 | 0.096753 |
| 21 | ridge_decay5_gjr | 0.251016 | 0.024497 | 0.728111 | 0.085149 |
| 21 | ridge_gjr_student | 0.262777 | 0.025831 | 0.695853 | 0.085372 |
| 21 | state_fitted_var_gjr | 0.257882 | 0.025091 | 0.741935 | 0.088686 |
| 21 | zero_gjr_student | 0.252780 | 0.024724 | 0.714286 | 0.085036 |


| first_session | last_session | model | brier | crps |
| --- | --- | --- | --- | --- |
| 1 | 1 | gas_location_scale | 0.251541 | 0.004904 |
| 1 | 1 | ridge_decay5_gjr | 0.250148 | 0.004908 |
| 1 | 1 | ridge_gjr_student | 0.250148 | 0.004908 |
| 1 | 1 | state_fitted_var_gjr | 0.250877 | 0.004882 |
| 1 | 1 | zero_gjr_student | 0.251541 | 0.004882 |
| 2 | 3 | gas_location_scale | 0.251030 | 0.006831 |
| 2 | 3 | ridge_decay5_gjr | 0.252068 | 0.006863 |
| 2 | 3 | ridge_gjr_student | 0.252958 | 0.006886 |
| 2 | 3 | state_fitted_var_gjr | 0.248593 | 0.006766 |
| 2 | 3 | zero_gjr_student | 0.251650 | 0.006817 |
| 4 | 5 | gas_location_scale | 0.248510 | 0.006817 |
| 4 | 5 | ridge_decay5_gjr | 0.246008 | 0.006753 |
| 4 | 5 | ridge_gjr_student | 0.245423 | 0.006744 |
| 4 | 5 | state_fitted_var_gjr | 0.249354 | 0.006772 |
| 4 | 5 | zero_gjr_student | 0.249495 | 0.006810 |
| 6 | 10 | gas_location_scale | 0.251884 | 0.010421 |
| 6 | 10 | ridge_decay5_gjr | 0.254952 | 0.010390 |
| 6 | 10 | ridge_gjr_student | 0.260200 | 0.010477 |
| 6 | 10 | state_fitted_var_gjr | 0.259159 | 0.010451 |
| 6 | 10 | zero_gjr_student | 0.255138 | 0.010436 |
| 11 | 15 | gas_location_scale | 0.249839 | 0.011456 |
| 11 | 15 | ridge_decay5_gjr | 0.253836 | 0.011560 |
| 11 | 15 | ridge_gjr_student | 0.266832 | 0.011820 |
| 11 | 15 | state_fitted_var_gjr | 0.254903 | 0.011544 |
| 11 | 15 | zero_gjr_student | 0.252789 | 0.011552 |
| 16 | 21 | gas_location_scale | 0.248847 | 0.013467 |
| 16 | 21 | ridge_decay5_gjr | 0.253243 | 0.013669 |
| 16 | 21 | ridge_gjr_student | 0.262555 | 0.013962 |
| 16 | 21 | state_fitted_var_gjr | 0.263868 | 0.013858 |
| 16 | 21 | zero_gjr_student | 0.253329 | 0.013671 |


The location half-life is fixed at five sessions before evaluation. No best decay is selected retrospectively. Learned VAR persistence is estimated from training data and bounded; constant location, zero drift, filtered location and mean reversion remain visible. Increasing interval width measures accumulating uncertainty, not independent information or automatic calibration. Differences between later-segment scores test whether initial signal survives; they cannot establish causality or a stable economic regime. Direct original 265/217 scores must be used for final weekly/monthly rankings rather than the smaller 217-origin common-prefix subset.

A late implementation-completeness control also implements the requested decay toward historical expectation: μ(k)=0.3×past 126-day mean+(origin μ−0.3×past 126-day mean)×0.5^(k/5). It introduces no new fitted parameter or selected decay. It is retained outside the original 33-law book and H11 selector, with 482 endpoint laws,1,302 common-prefix and 1,302 segment cases. Its deterministic finite-law construction translates a paired decay-to-zero GJR support; adding the same constant to location and generated return preserves conditional GJR residuals. All 265 supports have zero return-bound crossings; float 32 translation/rounding and exact support hashes are explicit.

| horizon | n | brier | crps | mae | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 265 | 0.252134 | 0.010900 | 0.015016 | 0.743396 | 0.042143 |
| 21 | 217 | 0.257106 | 0.024780 | 0.033315 | 0.723502 | 0.085054 |


[Historical-decay registration](secondary-controls/registration-amendment.json) · [Complete historical-decay laws](secondary-controls/laws.npz) · [Historical-decay prefixes](secondary-controls/prefix-cases.csv.gz) · [Historical-decay segments](secondary-controls/segment-cases.csv.gz)

[Every prefix law score](primary/joint-marginals.csv.gz) · [Every segment score](primary/segments.csv.gz) · [Cohort prefix summary](analysis/joint-prefix-comparison.csv) · [Cohort segment summary](analysis/segment-comparison.csv)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
