# V25 — Direct Versus Iterated Forecasting

The strongest protected direct parents remain the comparison standard. A zero-log-drift GJR path law is the directional mechanism control. Fixed 75/25 mixtures combine complete laws and weights, rather than blending reported scores or selecting a mixture weight on the full cohort.

| horizon | model | n | brier | crps | auc | log_loss | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | V23_direction | 265 | 0.218097 | 0.010116 | 0.703540 | 0.626754 | 0.822642 | 0.045790 |
| 5 | V23_distribution | 265 | 0.220248 | 0.010090 | 0.701923 | 0.631442 | 0.830189 | 0.045829 |
| 5 | V24_distribution | 265 | 0.222114 | 0.010072 | 0.696754 | 0.634834 | 0.803774 | 0.041841 |
| 5 | V18_corporate | 265 | 0.223481 | 0.010318 | 0.682952 | 0.637789 | 0.818868 | 0.045700 |
| 5 | direct75_gas_location_scale 25 | 265 | 0.224319 | 0.010102 | 0.700912 | 0.640608 | 0.833962 | 0.046587 |
| 5 | V14_direct | 265 | 0.228529 | 0.010457 | 0.685609 | 0.648943 | 0.826415 | 0.045780 |
| 5 | parameter_mixture_gjr | 265 | 0.248050 | 0.010803 | 0.598464 | 0.689083 | 0.766038 | 0.044100 |
| 5 | state_fitted_var_gjr | 265 | 0.250287 | 0.010937 | 0.573256 | 0.693524 | 0.747170 | 0.044145 |
| 5 | state_persistence_gjr | 265 | 0.250860 | 0.010905 | 0.571610 | 0.693857 | 0.754717 | 0.044439 |
| 5 | ridge_decay5_gjr | 265 | 0.252261 | 0.010896 | 0.561475 | 0.697461 | 0.739623 | 0.042146 |
| 5 | gas_location_scale | 265 | 0.252465 | 0.010898 | 0.410949 | 0.698079 | 0.792453 | 0.045946 |
| 5 | ridge_gjr_student | 265 | 0.254086 | 0.010953 | 0.563554 | 0.701418 | 0.747170 | 0.042161 |
| 5 | zero_gjr_student | 265 | 0.254565 | 0.010991 | 0.418688 | 0.702294 | 0.750943 | 0.042094 |
| 21 | V23_shape | 217 | 0.210496 | 0.022911 | 0.790035 | 0.605351 | 0.705069 | 0.071099 |
| 21 | V23_sign | 217 | 0.210496 | 0.022751 | 0.790035 | 0.605351 | 0.723502 | 0.071730 |
| 21 | direct75_gas_location_scale 25 | 217 | 0.212330 | 0.022822 | 0.793874 | 0.612516 | 0.728111 | 0.079921 |
| 21 | V24_rolling | 217 | 0.212337 | 0.022705 | 0.779034 | 0.610079 | 0.709677 | 0.071192 |
| 21 | V22_foreign_tail | 217 | 0.223431 | 0.023174 | 0.758326 | 0.642855 | 0.755760 | 0.094566 |
| 21 | V21_position | 217 | 0.223819 | 0.023184 | 0.759965 | 0.646636 | 0.714286 | 0.071940 |
| 21 | state_persistence_gjr | 217 | 0.242850 | 0.024657 | 0.648361 | 0.676594 | 0.751152 | 0.090031 |
| 21 | V14_direct | 217 | 0.245042 | 0.024989 | 0.569154 | 0.683095 | 0.668203 | 0.071794 |
| 21 | gas_location_scale | 217 | 0.248691 | 0.024609 | 0.558326 | 0.690526 | 0.751152 | 0.096753 |
| 21 | ridge_decay5_gjr | 217 | 0.251016 | 0.024497 | 0.587532 | 0.695530 | 0.728111 | 0.085149 |
| 21 | zero_gjr_student | 217 | 0.252780 | 0.024724 | 0.560224 | 0.698721 | 0.714286 | 0.085036 |
| 21 | parameter_mixture_gjr | 217 | 0.255354 | 0.025565 | 0.594564 | 0.707759 | 0.764977 | 0.101440 |
| 21 | state_fitted_var_gjr | 217 | 0.257882 | 0.025091 | 0.563374 | 0.711756 | 0.741935 | 0.088686 |
| 21 | ridge_gjr_student | 217 | 0.262777 | 0.025831 | 0.591803 | 0.732876 | 0.695853 | 0.085372 |


Point changes in mixtures can reflect probability shrinkage, width, asymmetry or tails; they do not by themselves prove daily conditional-mean learning. The matched zero/ridge/decay, Gaussian/Student/empirical, GJR/EGARCH/GAS, held/evolving-state and coefficient-mixture comparisons are retained in the complete table. Thirty-three-model family uncertainty is calculated separately by metric/horizon/reference using 999 shared circular 21/42-session block bootstrap draws. Such intervals are conditional sensitivity summaries on exposed history and do not adjust cumulative V1–V25 selection.

The late known-first-gap controls preserve the same original endpoint populations:

| horizon | model | n | brier | crps | auc |
| --- | --- | --- | --- | --- | --- |
| 5.000000 | first_gap_then_ridge_gjr_student | 265 | 0.252019 | 0.010624 | 0.585961 |
| 5.000000 | first_gap_then_zero_gjr_student | 265 | 0.250592 | 0.010617 | 0.545969 |
| 21.000000 | first_gap_then_ridge_gjr_student | 217 | 0.264042 | 0.025646 | 0.581708 |
| 21.000000 | first_gap_then_zero_gjr_student | 217 | 0.253621 | 0.024639 | 0.531363 |


The neutral benchmark is the exact older 08:55 law carried unchanged to 09:10; source clock remains explicit. It is not represented as an independently reconstructed 09:10 neutral fit. The V24 Student/GJR sign-weighted path endpoint CRPS**0.022693258513155** is kept separate from the direct V23 sign law 0.022751 and V24 rolling-shape 0.022705. These are different full distributions.

[All models and cohorts](analysis/original-horizon-comparison.csv) · [All paired intervals](analysis/paired-family-intervals.csv.gz) · [All late-control intervals](gap-controls/paired-intervals.csv) · [Protected direct law identities](reproduction/benchmark-cases.csv.gz)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
