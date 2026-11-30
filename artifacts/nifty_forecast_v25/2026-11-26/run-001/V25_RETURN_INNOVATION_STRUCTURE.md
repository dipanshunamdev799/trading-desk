# V25 — Return Innovation Structure

The principal directional result is negative: the structural, AR and residual regression models do not establish a useful daily sign mechanism against the zero-drift GJR control. Magnitude, variance and opening-gap predictability must be assessed separately.

| model | n | brier | crps | auc | log_loss | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| historical_drift_gaussian | 390 | 0.249940 | 0.004400 | 0.505853 | 0.693027 | 0.779487 | 0.019827 |
| zero_empirical_symmetric | 390 | 0.249995 | 0.004393 | 0.506313 | 0.693137 | 0.776923 | 0.019097 |
| zero_egarch_student | 390 | 0.250016 | 0.004351 | 0.500000 | 0.693179 | 0.830769 | 0.020250 |
| gas_scale | 390 | 0.250016 | 0.004361 | 0.500000 | 0.693179 | 0.812821 | 0.019647 |
| zero_gjr_student | 390 | 0.250016 | 0.004346 | 0.500000 | 0.693179 | 0.810256 | 0.018579 |
| zero_garch_student | 390 | 0.250016 | 0.004368 | 0.500000 | 0.693179 | 0.815385 | 0.019512 |
| zero_trailing_gaussian | 390 | 0.250016 | 0.004397 | 0.500000 | 0.693179 | 0.771795 | 0.019826 |
| gas_location | 390 | 0.250350 | 0.004457 | 0.497185 | 0.693856 | 0.825641 | 0.019635 |
| gas_joint | 390 | 0.250812 | 0.004372 | 0.493266 | 0.694800 | 0.812821 | 0.019657 |
| historical_beta_sign | 390 | 0.251450 | 0.004414 | 0.479890 | 0.696053 | 0.771795 | 0.019847 |
| daily_ar_gaussian | 390 | 0.251521 | 0.004442 | 0.479969 | 0.696199 | 0.774359 | 0.019826 |
| daily_structural_gaussian | 390 | 0.252279 | 0.004429 | 0.512745 | 0.697851 | 0.782051 | 0.019834 |
| structural_empirical_asymmetric | 390 | 0.255350 | 0.004439 | 0.476050 | 0.704065 | 0.769231 | 0.019298 |
| innovation_regression_gaussian | 390 | 0.255355 | 0.004468 | 0.497409 | 0.704253 | 0.766667 | 0.019829 |


The 513-point symmetric daily grid includes a zero-return atom, so a nominal zero-location sign probability can be 256/513 instead of exactly 0.5; Brier 0.250016 is a quadrature artifact, not evidence of directional skill. Tiny rankings of nearly tied probabilities likewise are not meaningful directional discrimination. The continuous-density score is retained separately from directional log loss.

Descriptive correlations use dated prequential residuals, without an iid significance claim:

| series | lag_sessions | n_pairs | correlation |
| --- | --- | --- | --- |
| daily_log_return | 1 | 464 | -0.001991 |
| daily_log_return | 5 | 460 | -0.020581 |
| daily_log_return | 21 | 444 | -0.022053 |
| standardized_prequential_innovation | 1 | 389 | 0.008067 |
| standardized_prequential_innovation | 5 | 385 | 0.047271 |
| standardized_prequential_innovation | 21 | 369 | 0.028945 |
| absolute_innovation | 1 | 389 | 0.070921 |
| absolute_innovation | 5 | 385 | 0.035167 |
| absolute_innovation | 21 | 369 | -0.048736 |
| squared_innovation | 1 | 389 | 0.010218 |
| squared_innovation | 5 | 385 | 0.011782 |
| squared_innovation | 21 | 369 | -0.042848 |
| overnight_log | 1 | 464 | -0.119225 |
| overnight_log | 5 | 460 | -0.036859 |
| overnight_log | 21 | 444 | -0.041306 |
| regular_log | 1 | 465 | -0.082403 |
| regular_log | 5 | 461 | 0.016202 |
| regular_log | 21 | 445 | -0.008975 |


The same-morning information attribution is decisive:

| clock | target_type | model | n | brier | crps | auc |
| --- | --- | --- | --- | --- | --- | --- |
| native_0910 | gap_adjusted_daily | regularized_location | 390 | 0.293401 | 0.004429 | 0.400445 |
| native_0910 | gap_adjusted_daily | zero_location | 390 | 0.249956 | 0.003650 | 0.500000 |
| native_0910 | overnight | regularized_location | 390 | 0.172972 | 0.002047 | 0.891733 |
| native_0910 | overnight | zero_location | 390 | 0.250076 | 0.002895 | 0.500000 |
| native_0910 | regular_session | regularized_location | 390 | 0.253596 | 0.003556 | 0.486123 |
| native_0910 | regular_session | zero_location | 390 | 0.249966 | 0.003486 | 0.500000 |
| postopen_0920_completed_bar | remaining_after_0920 | regularized_location | 388 | 0.255591 | 0.003273 | 0.482682 |
| postopen_0920_completed_bar | remaining_after_0920 | zero_location | 388 | 0.250021 | 0.003222 | 0.500000 |


The overnight model has useful historical opening-gap information, while the regular-session and completed 09:20 remaining-return regressions fail against zero-location controls. The original six-input gap-adjusted diagnostic merely subtracts the predicted gap from an uninformed total-day head; its deterioration cannot establish that all information is in the gap. Therefore a separately registered **late attribution control** refits no new penalty: it uses the sum of the already causal nine-input gap and regular-session locations, algebraically equivalent to the same-penalty total-day linear head. Its total-day Brier/CRPS and the residual after subtracting the previously predicted gap are:

| model | n | brier | crps | auc |
| --- | --- | --- | --- | --- |
| gap_adjusted_component_location | 390 | 0.252257 | 0.003692 | 0.495375 |
| total_gap_informed | 390 | 0.208902 | 0.003692 | 0.747159 |


This is exposed attribution work outside the original 33-law family, not independent confirmation or a newly invented gap/session architecture. The regular-session target and total-minus-predicted-gap target are distinct: the latter still includes unpredictable gap error. V16/V17 already studied session decomposition.

| model | innovation_mae | innovation_crps | innovation_sign_brier | extreme_brier |
| --- | --- | --- | --- | --- |
| zero_gjr_student | 0.006106 | 0.004346 | 0.248025 | 0.059184 |
| zero_egarch_student | 0.006106 | 0.004351 | 0.249959 | 0.059935 |
| gas_scale | 0.006106 | 0.004361 | 0.247331 | 0.058168 |
| zero_garch_student | 0.006106 | 0.004368 | 0.247452 | 0.059488 |
| gas_joint | 0.006137 | 0.004372 | 0.248560 | 0.058164 |
| zero_empirical_symmetric | 0.006106 | 0.004393 | 0.246432 | 0.058153 |
| zero_trailing_gaussian | 0.006106 | 0.004397 | 0.247191 | 0.057925 |
| historical_drift_gaussian | 0.006107 | 0.004400 | 0.247397 | 0.057928 |
| historical_beta_sign | 0.006124 | 0.004414 | 0.247959 | 0.057937 |
| daily_structural_gaussian | 0.006171 | 0.004429 | 0.250018 | 0.057996 |
| structural_empirical_asymmetric | 0.006171 | 0.004439 | 0.251684 | 0.058372 |
| daily_ar_gaussian | 0.006166 | 0.004442 | 0.249909 | 0.057932 |
| gas_location | 0.006120 | 0.004457 | 0.248050 | 0.064707 |
| innovation_regression_gaussian | 0.006247 | 0.004468 | 0.253886 | 0.058007 |


Every innovation law and its target are translated by the same known baseline arithmetic mean. CRPS and MAE are translation-invariant, so the corresponding innovation CRPS/MAE equal the original-return scores algebraically; they are not independent corroborating evidence. Innovation sign and extreme-event Brier, standardized serial structure and magnitude prediction address distinct questions.

| target | model | mae | square | qlike |
| --- | --- | --- | --- | --- |
| absolute_innovation | past_mean | 0.527830 | 0.469807 | — |
| absolute_innovation | regularized_prediction | 0.518122 | 0.485988 | — |
| squared_innovation | past_mean | 1.170429 | 3.506659 | 1.328432 |
| squared_innovation | regularized_prediction | 1.114777 | 3.522899 | 1.358055 |


[All residual diagnostics](daily/serial-structure.csv) · [Innovation targets](daily/innovation-target-cases.csv.gz) · [Magnitude cases](daily/innovation-magnitude-cases.csv.gz) · [Late initial-gap registration](gap-controls/registration-amendment.json)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
