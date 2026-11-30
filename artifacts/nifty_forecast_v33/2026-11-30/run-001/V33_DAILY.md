# NIFTY V33 — D3 full daily direction

At 08:55 the full daily control has useful historical discrimination, while the selected technical addition worsens it.

D3 is C/Cprev−1. The arithmetic identity is `(1+D3)=(1+D1)*(1+D2)`. Premarket GIFT can anticipate the opening component even when the subsequent regular-session sign remains difficult.

| model | n | brier | log_loss | correct | balanced_accuracy | auc | base_positive_rate | crps | mae | rmse | cover80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 217 | 0.188501 | 0.556827 | 0.737327 | 0.737385 | 0.785211 | 0.502304 | 0.003978 | 0.005389 | 0.007204 | 0.755760 | 0.015906 |
| equal_pool | 217 | 0.191448 | 0.563681 | 0.709677 | 0.709735 | 0.780071 | 0.502304 | 0.004046 | 0.005476 | 0.007330 | 0.751152 | 0.016651 |
| best_single | 217 | 0.196651 | 0.575280 | 0.695853 | 0.695719 | 0.766862 | 0.502304 | 0.004166 | 0.005671 | 0.007523 | 0.751152 | 0.016807 |
| selected_ridge | 217 | 0.196651 | 0.575280 | 0.695853 | 0.695719 | 0.766862 | 0.502304 | 0.004166 | 0.005671 | 0.007523 | 0.751152 | 0.016807 |
| selected_tree | 217 | 0.197499 | 0.581474 | 0.686636 | 0.686799 | 0.764568 | 0.502304 | 0.004240 | 0.005791 | 0.007625 | 0.709677 | 0.016471 |
| price | 217 | 0.249146 | 0.691261 | 0.511521 | 0.509981 | 0.533682 | 0.502304 | 0.005306 | 0.007245 | 0.009703 | 0.764977 | 0.021048 |
| neutral | 217 | 0.250000 | 0.693147 | 0.502304 | 0.500000 | 0.500000 | 0.502304 | 0.005273 | 0.007204 | 0.009529 | 0.709677 | 0.018238 |
| Student | 217 | 0.250703 | 0.694554 | 0.474654 | 0.474898 | 0.480377 | 0.502304 | 0.005283 | 0.007217 | 0.009578 | 0.714286 | 0.018971 |
| Gaussian | 217 | 0.250726 | 0.694601 | 0.470046 | 0.470226 | 0.470396 | 0.502304 | 0.005269 | 0.007217 | 0.009578 | 0.751152 | 0.020716 |
| GARCH | 217 | 0.250862 | 0.694875 | 0.488479 | 0.488660 | 0.482671 | 0.502304 | 0.005173 | 0.007217 | 0.009575 | 0.774194 | 0.022220 |
| Gaussian_EGARCH | 217 | 0.250988 | 0.695125 | 0.479263 | 0.479528 | 0.468952 | 0.502304 | 0.005131 | 0.007217 | 0.009578 | 0.806452 | 0.023140 |
| Student_EGARCH | 217 | 0.251155 | 0.695459 | 0.483871 | 0.484200 | 0.457187 | 0.502304 | 0.005160 | 0.007217 | 0.009577 | 0.769585 | 0.021939 |
| historical | 217 | 0.251847 | 0.696844 | 0.460829 | 0.459905 | 0.438413 | 0.502304 | 0.005309 | 0.007229 | 0.009579 | 0.709677 | 0.018030 |
| reversal | 217 | 0.255039 | 0.703393 | 0.511521 | 0.511510 | 0.523700 | 0.502304 | 0.005357 | 0.007240 | 0.009754 | 0.691244 | 0.018027 |
| momentum | 217 | 0.269910 | 0.738606 | 0.483871 | 0.483818 | 0.478678 | 0.502304 | 0.005491 | 0.007465 | 0.009807 | 0.691244 | 0.018027 |

On 217 confirmation dates the control scores 0.188501 Brier and 73.73% accuracy, with roughly 50.23% positive days. The development-selected technicalridge scores 0.196651 Brier and 69.59% accuracy. The equal pool is 0.191448; these are not evidence that adding more indicators improves the daily control. The control is a benchmark, not a newly qualified V33 candidate. Its exact comparison with existing GIFT mechanisms and same-date price controls is archived.

At 15:00 the final daily sign is largely already visible: the selected point result reaches 94.91% accuracy on 216 dates, but this includes the observed prefix. The independently scored remaining movement has Brier near 0.25. The high full-day accuracy cannot be relabeled a 94.91% prediction of the last half-hour.

[All42508:55daily cases](evaluation/leaderboard-all-origins.csv) and [early/later/monthly breakdowns](evaluation/cohorts.csv) preserve the larger population and do not replace the 2026 confirmation cohort.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
