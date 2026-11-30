# V25 — Complete Model Comparison

The historical freeze remains **17 November 2026**. The daily official cash database contains **466 sessions**, 1 January 2025–17 November 2026. A missing previous close on the first date is retained; no pre-2025 warm-up is imported. The original evaluation panels remain **265 weekly origins (173 earlier,92 later;53 disjoint outcomes)** and **217 monthly origins (141 earlier,76 later;11 disjoint outcomes)**. All are research-exposed. 

Twelve separate machine-readable leaderboards retain daily direction/distribution/innovation/volatility, original weekly/monthly direction/distributions, dynamic/static, direct/iterated, market paths and parameter uncertainty. Metrics include Brier, directional log loss, CRPS, AUC, MAE, RMSE, calibration, coverage/width, variance QLIKE, disjoint counts and earlier/later scopes where the target supports them. A continuous daily likelihood score is kept distinct from binary log loss. Some innovation/magnitude targets do not have meaningful AUC or directional Brier; missing metrics are not invented.

Every primary original-horizon model and protected direct reference, combined scope:

| horizon | model | n | disjoint_n | brier | crps | auc | mae | rmse | log_loss | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | V23_direction | 265 | 53 | 0.218097 | 0.010116 | 0.703540 | 0.014181 | 0.020064 | 0.626754 | 0.822642 | 0.045790 |
| 5 | V23_distribution | 265 | 53 | 0.220248 | 0.010090 | 0.701923 | 0.014264 | 0.020008 | 0.631442 | 0.830189 | 0.045829 |
| 5 | V24_distribution | 265 | 53 | 0.222114 | 0.010072 | 0.696754 | 0.014264 | 0.020008 | 0.634834 | 0.803774 | 0.041841 |
| 5 | direct75_state_fitted_var_gjr 25 | 265 | 53 | 0.222953 | 0.010064 | 0.707496 | 0.014172 | 0.019741 | 0.637508 | 0.833962 | 0.046195 |
| 5 | V18_corporate | 265 | 53 | 0.223481 | 0.010318 | 0.682952 | 0.014567 | 0.020797 | 0.637789 | 0.818868 | 0.045700 |
| 5 | direct75_gas_location_scale 25 | 265 | 53 | 0.224319 | 0.010102 | 0.700912 | 0.014188 | 0.019864 | 0.640608 | 0.833962 | 0.046587 |
| 5 | direct75_zero_gjr_student 25 | 265 | 53 | 0.224741 | 0.010104 | 0.701577 | 0.014189 | 0.019868 | 0.641460 | 0.822642 | 0.045764 |
| 5 | V14_direct | 265 | 53 | 0.228529 | 0.010457 | 0.685609 | 0.014842 | 0.020794 | 0.648943 | 0.826415 | 0.045780 |
| 5 | head_pooled_direct | 265 | 53 | 0.247334 | 0.010923 | 0.554891 | 0.014906 | 0.020321 | 0.687543 | 0.781132 | 0.048356 |
| 5 | parameter_mixture_gjr | 265 | 53 | 0.248050 | 0.010803 | 0.598464 | 0.014882 | 0.020125 | 0.689083 | 0.766038 | 0.044100 |
| 5 | neutral_0855_carried_forward | 265 | 53 | 0.250000 | 0.011089 | 0.500000 | 0.015072 | 0.020528 | 0.693147 | 0.777358 | 0.043170 |
| 5 | state_fitted_var_gjr | 265 | 53 | 0.250287 | 0.010937 | 0.573256 | 0.015026 | 0.020388 | 0.693524 | 0.747170 | 0.044145 |
| 5 | head_1_direct | 265 | 53 | 0.250758 | 0.011061 | 0.555844 | 0.015160 | 0.020516 | 0.695050 | 0.766038 | 0.049632 |
| 5 | state_persistence_gjr | 265 | 53 | 0.250860 | 0.010905 | 0.571610 | 0.015034 | 0.020282 | 0.693857 | 0.754717 | 0.044439 |
| 5 | head_3_direct | 265 | 53 | 0.251245 | 0.011067 | 0.544237 | 0.015033 | 0.020537 | 0.695695 | 0.773585 | 0.049209 |
| 5 | ridge_gjr_symmetric | 265 | 53 | 0.251279 | 0.010891 | 0.578771 | 0.015039 | 0.020323 | 0.695483 | 0.754717 | 0.043422 |
| 5 | zero_gjr_empirical | 265 | 53 | 0.251402 | 0.010923 | 0.560089 | 0.015062 | 0.020519 | 0.695958 | 0.766038 | 0.043551 |
| 5 | head_5_direct | 265 | 53 | 0.251569 | 0.011074 | 0.537422 | 0.015061 | 0.020597 | 0.696410 | 0.777358 | 0.048927 |
| 5 | ridge_gjr_empirical | 265 | 53 | 0.251835 | 0.010884 | 0.573343 | 0.015085 | 0.020306 | 0.696564 | 0.754717 | 0.043620 |
| 5 | ridge_decay5_gjr | 265 | 53 | 0.252261 | 0.010896 | 0.561475 | 0.015014 | 0.020303 | 0.697461 | 0.739623 | 0.042146 |
| 5 | gas_location | 265 | 53 | 0.252391 | 0.011057 | 0.415165 | 0.015165 | 0.020611 | 0.697932 | 0.777358 | 0.044863 |
| 5 | zero_fixed_student | 265 | 53 | 0.252391 | 0.010991 | 0.415165 | 0.015138 | 0.020584 | 0.697932 | 0.758491 | 0.044141 |
| 5 | zero_iv_student | 265 | 53 | 0.252391 | 0.010780 | 0.415165 | 0.015140 | 0.020590 | 0.697932 | 0.792453 | 0.046383 |
| 5 | zero_fixed_gaussian | 265 | 53 | 0.252405 | 0.010994 | 0.415598 | 0.015138 | 0.020584 | 0.697960 | 0.769811 | 0.045340 |
| 5 | zero_garch_student | 265 | 53 | 0.252427 | 0.010947 | 0.410921 | 0.015140 | 0.020587 | 0.698002 | 0.758491 | 0.044715 |
| 5 | gas_location_scale | 265 | 53 | 0.252465 | 0.010898 | 0.410949 | 0.015141 | 0.020587 | 0.698079 | 0.792453 | 0.045946 |
| 5 | gas_scale_zero | 265 | 53 | 0.252465 | 0.010898 | 0.410949 | 0.015141 | 0.020587 | 0.698079 | 0.792453 | 0.045946 |
| 5 | ridge_gjr_skew_student | 265 | 53 | 0.253304 | 0.010941 | 0.563785 | 0.015119 | 0.020367 | 0.699675 | 0.747170 | 0.042345 |
| 5 | zero_iv_gjr_mix | 265 | 53 | 0.253329 | 0.010837 | 0.414472 | 0.015144 | 0.020594 | 0.699812 | 0.781132 | 0.044698 |
| 5 | ridge_fixed_gaussian | 265 | 53 | 0.253722 | 0.010990 | 0.549059 | 0.015138 | 0.020369 | 0.701395 | 0.750943 | 0.045436 |
| 5 | historical_drift_gjr | 265 | 53 | 0.253950 | 0.011016 | 0.451028 | 0.015133 | 0.020694 | 0.701073 | 0.743396 | 0.042081 |
| 5 | ridge_gjr_student | 265 | 53 | 0.254086 | 0.010953 | 0.563554 | 0.015122 | 0.020368 | 0.701418 | 0.747170 | 0.042161 |
| 5 | zero_gjr_student | 265 | 53 | 0.254565 | 0.010991 | 0.418688 | 0.015146 | 0.020596 | 0.702294 | 0.750943 | 0.042094 |
| 5 | state_mean_revert_gjr | 265 | 53 | 0.255211 | 0.011074 | 0.542129 | 0.015216 | 0.020669 | 0.704005 | 0.758491 | 0.044401 |
| 5 | zero_egarch_student | 265 | 53 | 0.256016 | 0.010950 | 0.434194 | 0.015153 | 0.020586 | 0.705215 | 0.818868 | 0.049205 |
| 5 | head_21_direct | 265 | 53 | 0.256707 | 0.011381 | 0.444733 | 0.015458 | 0.021280 | 0.706719 | 0.796226 | 0.049969 |
| 5 | state_random_gjr | 265 | 53 | 0.258150 | 0.011087 | 0.547846 | 0.015297 | 0.020594 | 0.710885 | 0.743396 | 0.042173 |
| 5 | state_reversed_gjr | 265 | 53 | 0.258214 | 0.011195 | 0.518365 | 0.015359 | 0.020904 | 0.710538 | 0.750943 | 0.044226 |
| 5 | filtered_location_gjr | 265 | 53 | 0.267587 | 0.011276 | 0.479383 | 0.015581 | 0.021056 | 0.729028 | 0.762264 | 0.042021 |
| 21 | V23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.790035 | 0.029248 | 0.042508 | 0.605351 | 0.705069 | 0.071099 |
| 21 | V23_sign | 217 | 11 | 0.210496 | 0.022751 | 0.790035 | 0.029107 | 0.042634 | 0.605351 | 0.723502 | 0.071730 |
| 21 | direct75_gas_location_scale 25 | 217 | 11 | 0.212330 | 0.022822 | 0.793874 | 0.029777 | 0.042781 | 0.612516 | 0.728111 | 0.079921 |
| 21 | V24_rolling | 217 | 11 | 0.212337 | 0.022705 | 0.779034 | 0.029059 | 0.042202 | 0.610079 | 0.709677 | 0.071192 |
| 21 | direct75_state_fitted_var_gjr 25 | 217 | 11 | 0.213453 | 0.022842 | 0.797843 | 0.029564 | 0.042871 | 0.613863 | 0.755760 | 0.078462 |
| 21 | direct75_zero_gjr_student 25 | 217 | 11 | 0.213665 | 0.022900 | 0.793529 | 0.029778 | 0.042794 | 0.615442 | 0.723502 | 0.076980 |
| 21 | V22_foreign_tail | 217 | 11 | 0.223431 | 0.023174 | 0.758326 | 0.029781 | 0.043039 | 0.642855 | 0.755760 | 0.094566 |
| 21 | V21_position | 217 | 11 | 0.223819 | 0.023184 | 0.759965 | 0.029737 | 0.043023 | 0.646636 | 0.714286 | 0.071940 |
| 21 | state_persistence_gjr | 217 | 11 | 0.242850 | 0.024657 | 0.648361 | 0.033006 | 0.045086 | 0.676594 | 0.751152 | 0.090031 |
| 21 | V14_direct | 217 | 11 | 0.245042 | 0.024989 | 0.569154 | 0.033042 | 0.045216 | 0.683095 | 0.668203 | 0.071794 |
| 21 | gas_location | 217 | 11 | 0.248499 | 0.024757 | 0.563805 | 0.033385 | 0.044913 | 0.690143 | 0.760369 | 0.093200 |
| 21 | zero_fixed_student | 217 | 11 | 0.248499 | 0.024882 | 0.563805 | 0.033425 | 0.044887 | 0.690143 | 0.709677 | 0.095475 |
| 21 | zero_iv_student | 217 | 11 | 0.248499 | 0.025242 | 0.563805 | 0.033213 | 0.044704 | 0.690143 | 0.732719 | 0.099242 |
| 21 | gas_location_scale | 217 | 11 | 0.248691 | 0.024609 | 0.558326 | 0.033319 | 0.044773 | 0.690526 | 0.751152 | 0.096753 |
| 21 | gas_scale_zero | 217 | 11 | 0.248691 | 0.024609 | 0.558326 | 0.033319 | 0.044773 | 0.690526 | 0.751152 | 0.096753 |
| 21 | zero_garch_student | 217 | 11 | 0.248798 | 0.024667 | 0.548533 | 0.033309 | 0.044760 | 0.690739 | 0.751152 | 0.092419 |
| 21 | zero_fixed_gaussian | 217 | 11 | 0.248900 | 0.024884 | 0.552890 | 0.033429 | 0.044872 | 0.690944 | 0.714286 | 0.096180 |
| 21 | neutral_0855_carried_forward | 217 | 11 | 0.250000 | 0.025543 | 0.500000 | 0.033404 | 0.044875 | 0.693147 | 0.700461 | 0.081016 |
| 21 | ridge_fixed_gaussian | 217 | 11 | 0.250398 | 0.025629 | 0.595772 | 0.034481 | 0.047228 | 0.696223 | 0.732719 | 0.096768 |
| 21 | zero_iv_gjr_mix | 217 | 11 | 0.250732 | 0.024919 | 0.544564 | 0.033254 | 0.044748 | 0.694616 | 0.755760 | 0.094885 |
| 21 | ridge_decay5_gjr | 217 | 11 | 0.251016 | 0.024497 | 0.587532 | 0.032756 | 0.044703 | 0.695530 | 0.728111 | 0.085149 |
| 21 | zero_gjr_student | 217 | 11 | 0.252780 | 0.024724 | 0.560224 | 0.033305 | 0.044814 | 0.698721 | 0.714286 | 0.085036 |
| 21 | zero_gjr_empirical | 217 | 11 | 0.253412 | 0.024764 | 0.555910 | 0.033345 | 0.044955 | 0.699982 | 0.723502 | 0.087237 |
| 21 | parameter_mixture_gjr | 217 | 11 | 0.255354 | 0.025565 | 0.594564 | 0.034087 | 0.047214 | 0.707759 | 0.764977 | 0.101440 |
| 21 | zero_egarch_student | 217 | 11 | 0.257124 | 0.024907 | 0.604357 | 0.033202 | 0.044679 | 0.707488 | 0.783410 | 0.104201 |
| 21 | state_fitted_var_gjr | 217 | 11 | 0.257882 | 0.025091 | 0.563374 | 0.033166 | 0.045901 | 0.711756 | 0.741935 | 0.088686 |
| 21 | head_pooled_direct | 217 | 11 | 0.259129 | 0.026068 | 0.566178 | 0.034217 | 0.047331 | 0.714200 | 0.695853 | 0.091521 |
| 21 | head_3_direct | 217 | 11 | 0.259348 | 0.026238 | 0.585548 | 0.034026 | 0.047951 | 0.714792 | 0.691244 | 0.091320 |
| 21 | ridge_gjr_skew_student | 217 | 11 | 0.261055 | 0.025763 | 0.597584 | 0.034336 | 0.047071 | 0.728999 | 0.695853 | 0.085711 |
| 21 | state_random_gjr | 217 | 11 | 0.262196 | 0.025785 | 0.593572 | 0.034318 | 0.047091 | 0.733358 | 0.691244 | 0.085656 |
| 21 | ridge_gjr_student | 217 | 11 | 0.262777 | 0.025831 | 0.591803 | 0.034336 | 0.047077 | 0.732876 | 0.695853 | 0.085372 |
| 21 | ridge_gjr_empirical | 217 | 11 | 0.263013 | 0.025841 | 0.589344 | 0.034349 | 0.047193 | 0.731402 | 0.695853 | 0.087586 |
| 21 | historical_drift_gjr | 217 | 11 | 0.263103 | 0.025220 | 0.314021 | 0.034196 | 0.045709 | 0.719464 | 0.714286 | 0.084891 |
| 21 | head_1_direct | 217 | 11 | 0.264061 | 0.026221 | 0.567386 | 0.034880 | 0.047926 | 0.730410 | 0.705069 | 0.093923 |
| 21 | ridge_gjr_symmetric | 217 | 11 | 0.264458 | 0.025838 | 0.582010 | 0.034313 | 0.047112 | 0.736162 | 0.714286 | 0.087455 |
| 21 | head_5_direct | 217 | 11 | 0.271106 | 0.027180 | 0.530975 | 0.035526 | 0.049447 | 0.740546 | 0.682028 | 0.087537 |
| 21 | state_mean_revert_gjr | 217 | 11 | 0.281807 | 0.026561 | 0.430198 | 0.035292 | 0.048378 | 0.763300 | 0.737327 | 0.089712 |
| 21 | head_21_direct | 217 | 11 | 0.284584 | 0.026125 | 0.475971 | 0.034069 | 0.047013 | 0.771228 | 0.709677 | 0.091321 |
| 21 | state_reversed_gjr | 217 | 11 | 0.286832 | 0.026850 | 0.398706 | 0.035718 | 0.048823 | 0.774787 | 0.718894 | 0.089399 |
| 21 | filtered_location_gjr | 217 | 11 | 0.371903 | 0.032981 | 0.295211 | 0.043981 | 0.057298 | 1.014103 | 0.548387 | 0.084225 |


The exact 08:55 neutral law is carried forward with its clock, not silently made into a new 09:10 fit. The 12-board CSVs expose all rows; original combined/earlier/later/disjoint scopes, forecast mean/median, median/mean absolute error, quantiles, PIT and calibration bins/slopes are archived. Each original law retains its full atom/weight support. The full-model 33-candidate intervals are bounded per metric/horizon/reference; neither those intervals nor 39 representative nulls erase cumulative V1–V25 search. The late known-gap supplement remains a separate attribution study. The required late decay-to-historical control has its own 482-law casebook and is not silently inserted into the primary search or H11 correction. Extreme-episode sensitivity separately removes the largest squared-return five-session episode, worst/best five-session returns and largest absolute one-session shock. Episode selection uses actual market outcomes, independently of model gains; every overlapping target window is removed. This is a retrospective sensitivity check rather than a new test sample. Model-favorable deletions remain separately labeled.

[Twelve leaderboards](analysis/leaderboards/10-direct-iterated.csv) · [Original cohorts/disjoint scores](analysis/original-horizon-comparison.csv) · [Probability calibration bins](analysis/calibration-bins.csv) · [Calibration decomposition](analysis/calibration-decomposition.csv) · [Forecast mean/median and PIT](analysis/forecast-return-moments.csv) · [Dependent-block intervals](analysis/paired-family-intervals.csv.gz) · [All phases/month/model-favorable deletions](analysis/original-stability.csv.gz) · [Outcome-defined episodes](analysis/extreme-episode-definitions.csv) · [Episode sensitivity](analysis/extreme-episode-sensitivity.csv.gz)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
