# V24 — Date Specific Directional Information

V23’s date-specific component is an exposed association, not established incremental predictive resolution. A causal six-input conditional calibrator and a one-input shape-correction calibrator fail to improve the proper-score point estimate. Delaying the correction five issue dates still produces a fairly similar monthly Brier, which weakens an interpretation based on precise day-specific timing.

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| calibration_intercept | 217 | 11 | 0.223708 | 0.023086 | 0.644099 | 0.626728 | 0.645902 | 0.722304 |
| conditional_calibration | 217 | 11 | 0.229959 | 0.023455 | 0.670120 | 0.599078 | 0.622476 | 0.711001 |
| shape_feature_calibration | 217 | 11 | 0.231530 | 0.023480 | 0.657678 | 0.585253 | 0.599698 | 0.676143 |
| constant_past_shape_correction | 217 | 11 | 0.220030 | 0.023038 | 0.633233 | 0.612903 | 0.646419 | 0.760699 |
| random_past_shape_correction | 217 | 11 | 0.219333 | 0.023006 | 0.632979 | 0.631336 | 0.663978 | 0.773727 |
| persistent_random_correction | 217 | 11 | 0.230262 | 0.023471 | 0.665187 | 0.603687 | 0.640552 | 0.737921 |
| delayed_shape_correction | 217 | 11 | 0.212425 | 0.022818 | 0.614251 | 0.663594 | 0.691501 | 0.773857 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.605351 | 0.709677 | 0.732485 | 0.790035 |

| model | gain | paired lower | paired upper | simultaneous lower | simultaneous upper |
| --- | --- | --- | --- | --- | --- |
| v23_shape | 0.013212 | -0.008877 | 0.033015 | -0.018252 | 0.044677 |
| conditional_calibration | -0.006251 | -0.029265 | 0.010207 | -0.035032 | 0.022530 |
| constant_past_shape_correction | 0.003678 | -0.017780 | 0.022203 | -0.025949 | 0.033305 |
| delayed_shape_correction | 0.011283 | -0.009527 | 0.029332 | -0.018388 | 0.040955 |

The six conditional inputs are FII21-session position change, participant concentration, domestic financial rotation, official equal-weight participation, completed corporate price reaction and trailing volatility. All are read from their prior as-of snapshots; imputation/normalization uses only matured fitting rows. The separate shape-feature model receives the logit difference between shape and parent.

Random controls draw from eligible old corrections or use a fixed seeded persistent AR(1) process. The additional blocked-past correction averages an already matured21-origin correction block. A separate39-run evaluation-wide block permutation of adjustments is explicitly a hindsight falsification diagnostic, never a forecast candidate. It is not conflated with the refit/reselection null experiment.

The original monthly gain drops to 0.002883 after removing its most favorable21-origin block, August 28–September 28,2026, and 0.001437 after removing42 origins. Those are robustness deletions selected with hindsight. Complete leave-month and all observed-calendar phases remain visible, including unfavorable phases.

Final review corrected a warm-up error isolated to this delay control: the first five dates had incorrectly reused the first known correction while being marked inactive. The ten total weekly/monthly cases now use the unchanged parent. Their prior full laws and scores are retained, and the matched endpoint summaries were regenerated. No primary fit, V23 candidate or path weight changed.

![Monthly probability and episode sensitivity](monthly-probabilities-and-episodes.png)

Evidence: [evaluation-stability.csv.gz](evaluation-stability.csv.gz) · [date-adjustment-block-permutation-summary.csv](date-adjustment-block-permutation-summary.csv) · [additional-falsification-cases.csv.gz](additional-falsification-cases.csv.gz) · [law-geometry-associations.csv.gz](law-geometry-associations.csv.gz) · [delay-warmup-amendment.json](delay-warmup-amendment.json).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
