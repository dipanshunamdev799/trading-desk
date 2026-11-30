# V24 — Original Horizon Forecasting

The primary historical vintage is January 2025–November 17,2026. All new acquisition after that freeze is stored separately and enters current-data dry-runs or forward settlement only. Primary forecasts are five and 21 cash sessions at the original native09:10 IST clock, with inputs available by 08:55. The 217 monthly and 265 weekly outcomes have already been studied repeatedly.

The original populations remain265 weekly origins (173 earlier,92 later;53 disjoint windows) and 217 monthly origins (141 earlier,76 later;11 disjoint). Every primary candidate supplies a complete law at every original origin. Insufficient calibration history retains the parent probability; ordinary sign-projection heads retain the whole parent law. Threshold arms still retain their declared finite-bin representation even before calibration activates, and conditional shape arms can use their unconditional donor fallback. Active-only and combined comparisons are both saved, so warm-up does not silently alter coverage.

## Weekly original panel

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V22/exact_v14 | 265 | 53 | 0.228529 | 0.010457 | 0.648943 | 0.626415 | 0.636001 | 0.685609 |
| V23/residual_worst_environment | 265 | 53 | 0.218097 | 0.010116 | 0.626754 | 0.649057 | 0.650006 | 0.703540 |
| parent | 265 | 53 | 0.220248 | 0.010090 | 0.631442 | 0.641509 | 0.640564 | 0.701923 |
| shape_rolling_median_idr | 265 | 53 | 0.218705 | 0.010212 | 0.628222 | 0.641509 | 0.639669 | 0.711654 |
| calibration_intercept | 265 | 53 | 0.222262 | 0.010202 | 0.636548 | 0.664151 | 0.655463 | 0.676686 |
| conditional_calibration | 265 | 53 | 0.221398 | 0.010168 | 0.634908 | 0.652830 | 0.648013 | 0.683790 |
| minimum_distortion_sign_mean | 265 | 53 | 0.222262 | 0.010135 | 0.636548 | 0.664151 | 0.655463 | 0.676686 |

## Monthly original panel

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V22/parent_mixture_foreign_tail | 217 | 11 | 0.223431 | 0.023174 | 0.642855 | 0.580645 | 0.620060 | 0.758326 |
| parent | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.605351 | 0.709677 | 0.732485 | 0.790035 |
| v23_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.790035 |
| calibration_intercept | 217 | 11 | 0.223708 | 0.023086 | 0.644099 | 0.626728 | 0.645902 | 0.722304 |
| calibration_slope | 217 | 11 | 0.226043 | 0.023174 | 0.656361 | 0.626728 | 0.645902 | 0.722649 |
| conditional_calibration | 217 | 11 | 0.229959 | 0.023455 | 0.670120 | 0.599078 | 0.622476 | 0.711001 |
| shape_rolling_median_idr | 217 | 11 | 0.212337 | 0.022705 | 0.610079 | 0.622120 | 0.655781 | 0.779034 |

## Monthly earlier and later cohorts

| model | n | disjoint n | brier | crps | accuracy | coverage80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 141 | 7 | 0.194994 | 0.020572 | 0.588652 | 0.794326 | 0.074245 |
| v23_shape | 141 | 7 | 0.189948 | 0.020224 | 0.780142 | 0.744681 | 0.073355 |
| v23_sign_mass | 141 | 7 | 0.189948 | 0.020463 | 0.758865 | 0.794326 | 0.074040 |
| calibration_intercept | 141 | 7 | 0.196411 | 0.020480 | 0.652482 | 0.787234 | 0.075208 |
| calibration_slope | 141 | 7 | 0.193854 | 0.020396 | 0.652482 | 0.787234 | 0.074915 |
| conditional_calibration | 141 | 7 | 0.196372 | 0.020678 | 0.609929 | 0.780142 | 0.074032 |
| shape_rolling_median_idr | 141 | 7 | 0.186697 | 0.020284 | 0.652482 | 0.758865 | 0.073359 |

| model | n | disjoint n | brier | crps | accuracy | coverage80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 76 | 4 | 0.277296 | 0.028030 | 0.552632 | 0.565789 | 0.067664 |
| v23_shape | 76 | 4 | 0.248618 | 0.027895 | 0.578947 | 0.631579 | 0.066914 |
| v23_sign_mass | 76 | 4 | 0.248618 | 0.026998 | 0.578947 | 0.592105 | 0.067445 |
| calibration_intercept | 76 | 4 | 0.274351 | 0.027921 | 0.578947 | 0.565789 | 0.068090 |
| calibration_slope | 76 | 4 | 0.285764 | 0.028328 | 0.578947 | 0.552632 | 0.065038 |
| conditional_calibration | 76 | 4 | 0.292273 | 0.028607 | 0.578947 | 0.539474 | 0.063832 |
| shape_rolling_median_idr | 76 | 4 | 0.259905 | 0.027196 | 0.565789 | 0.618421 | 0.067172 |

The full comparison also reports calibration intercept/slope, mean and median return, magnitude MAE, ordinary MAE, RMSE, interval score/coverage/width and tail errors. Direction and distribution ranks remain separate; no new composite score or accuracy-optimized decision threshold is introduced. The best new weekly Brier0.218705 does not beat the actual V23 weekly 0.218097 reference.

Evidence: [complete-model-comparison.csv](complete-model-comparison.csv) · [new-model-ranks.csv](new-model-ranks.csv) · [paired-family-intervals.csv.gz](paired-family-intervals.csv.gz) · [evaluation-stability.csv.gz](evaluation-stability.csv.gz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
