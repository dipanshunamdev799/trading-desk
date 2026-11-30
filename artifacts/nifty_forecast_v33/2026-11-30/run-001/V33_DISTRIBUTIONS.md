# NIFTY V33 — Return magnitude and probability distributions

A direction probability, a point return and a full probability law answer different questions.

The primitive laws retain 160 float 64 atoms; the equal pool has 320. Conditional residuals use a training-only ridge location, nested final 20% validation with a one-date gap, penalties 25/125, clipping at±5 training SD and an out-of-sample-to-in-sample residual inflation capped[1,2]. Hyperparameters are selected from past matured data only. Shallow trees have depth 2 and minimumleaf=max(20,n/6), mixed 50/50 withridge; they are a bounded alternative, not an unrestricted forest search. Gaussian and unit-variance t 6, historical and momentum/reversal controls are retained.

| target | model | n | mae | mean_ae | median_absolute_error | rmse | bias | spearman | crps | cover50 | cover80 | cover90 | width80 | is80 | pit_ks_distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| daily | Gaussian | 217 | 0.007217 | 0.007217 | 0.005416 | 0.009578 | 0.000089 | -0.156801 | 0.005269 | 0.506912 | 0.751152 | 0.829493 | 0.020716 | 0.035397 | 0.057632 |
| daily | Student | 217 | 0.007217 | 0.007217 | 0.005416 | 0.009578 | 0.000088 | -0.156771 | 0.005283 | 0.442396 | 0.714286 | 0.820276 | 0.018971 | 0.036013 | 0.063882 |
| daily | control | 217 | 0.005389 | 0.005415 | 0.003897 | 0.007204 | 0.000338 | 0.602908 | 0.003978 | 0.529954 | 0.755760 | 0.843318 | 0.015906 | 0.027025 | 0.047149 |
| daily | historical | 217 | 0.007229 | 0.007217 | 0.005372 | 0.009579 | 0.000077 | -0.156531 | 0.005309 | 0.423963 | 0.709677 | 0.811060 | 0.018030 | 0.036527 | 0.063882 |
| daily | price | 217 | 0.007245 | 0.007234 | 0.005210 | 0.009703 | 0.000554 | -0.032613 | 0.005306 | 0.483871 | 0.764977 | 0.834101 | 0.021048 | 0.035831 | 0.059562 |
| daily | selected_ridge | 217 | 0.005671 | 0.005679 | 0.004012 | 0.007523 | 0.000635 | 0.550773 | 0.004166 | 0.493088 | 0.751152 | 0.847926 | 0.016807 | 0.028078 | 0.062846 |
| daily | selected_tree | 217 | 0.005791 | 0.005805 | 0.004390 | 0.007625 | 0.000140 | 0.558625 | 0.004240 | 0.428571 | 0.709677 | 0.861751 | 0.016471 | 0.028313 | 0.064574 |
| gap | Gaussian | 217 | 0.004487 | 0.004489 | 0.002667 | 0.007248 | 0.000062 | -0.163569 | 0.003506 | 0.668203 | 0.866359 | 0.912442 | 0.016076 | 0.025752 | 0.111694 |
| gap | Student | 217 | 0.004487 | 0.004489 | 0.002667 | 0.007248 | 0.000062 | -0.163313 | 0.003465 | 0.631336 | 0.838710 | 0.907834 | 0.014722 | 0.025391 | 0.086694 |
| gap | control | 217 | 0.001992 | 0.002017 | 0.001348 | 0.003484 | -0.000222 | 0.881811 | 0.001514 | 0.566820 | 0.843318 | 0.912442 | 0.006481 | 0.010682 | 0.059937 |
| gap | historical | 217 | 0.004492 | 0.004489 | 0.002649 | 0.007247 | 0.000032 | -0.149577 | 0.003512 | 0.364055 | 0.672811 | 0.829493 | 0.009205 | 0.027333 | 0.092022 |
| gap | price | 217 | 0.004609 | 0.004587 | 0.002760 | 0.007376 | 0.000220 | -0.070403 | 0.003534 | 0.447005 | 0.746544 | 0.861751 | 0.011100 | 0.026435 | 0.069297 |
| gap | selected_ridge | 217 | 0.001992 | 0.002017 | 0.001348 | 0.003484 | -0.000222 | 0.881811 | 0.001514 | 0.566820 | 0.843318 | 0.912442 | 0.006481 | 0.010682 | 0.059937 |
| gap | selected_tree | 217 | 0.002365 | 0.002372 | 0.001460 | 0.004202 | -0.000259 | 0.882726 | 0.001825 | 0.511521 | 0.774194 | 0.903226 | 0.006721 | 0.013290 | 0.050778 |
| regular | Gaussian | 217 | 0.005332 | 0.005331 | 0.003913 | 0.006990 | 0.000028 | -0.161683 | 0.003881 | 0.520737 | 0.751152 | 0.852535 | 0.015611 | 0.025647 | 0.047408 |
| regular | Student | 217 | 0.005332 | 0.005331 | 0.003913 | 0.006990 | 0.000027 | -0.161559 | 0.003892 | 0.465438 | 0.728111 | 0.843318 | 0.014296 | 0.026053 | 0.057488 |
| regular | control | 217 | 0.005358 | 0.005358 | 0.004046 | 0.007090 | 0.000414 | 0.043526 | 0.003904 | 0.529954 | 0.755760 | 0.880184 | 0.015937 | 0.026055 | 0.044268 |
| regular | historical | 217 | 0.005336 | 0.005331 | 0.004003 | 0.006990 | 0.000035 | -0.167281 | 0.003894 | 0.470046 | 0.732719 | 0.834101 | 0.014400 | 0.026273 | 0.051066 |
| regular | price | 217 | 0.005329 | 0.005335 | 0.004065 | 0.007045 | 0.000284 | 0.007649 | 0.003874 | 0.511521 | 0.764977 | 0.866359 | 0.016001 | 0.025932 | 0.049453 |
| regular | selected_ridge | 217 | 0.005471 | 0.005479 | 0.003940 | 0.007223 | 0.000490 | 0.032285 | 0.003981 | 0.534562 | 0.764977 | 0.880184 | 0.016724 | 0.026490 | 0.050749 |
| regular | selected_tree | 217 | 0.005552 | 0.005566 | 0.004231 | 0.007244 | 0.000404 | -0.018596 | 0.003995 | 0.502304 | 0.764977 | 0.875576 | 0.016685 | 0.026572 | 0.044960 |

MAE uses the predictive median; mean absolute error and RMSE use the predictive mean. CRPS uses the exact empirical law. Pinball losses at 0.1/0.25/0.5/0.75/0.9 and 50/80/90/95% interval scores are in per-origin score files. PIT is randomized on tied atomic mass; calibration bins/intercept/slope and AUC are separate diagnostics. No new full-period calibrator is fitted on 2026.

![Calibration](figures/calibration.png)

[Independent event/mean and CDF-integral score checks](audit/independent-score-checks.csv). Primitive D1/D2/D3 heads are separate estimators and are not claimed to be a single coherent joint law. The coherent envelope laws are separately constructed/scored in the scenario report. Residual-law adequacy and finite-sample calibration remain limitations.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
