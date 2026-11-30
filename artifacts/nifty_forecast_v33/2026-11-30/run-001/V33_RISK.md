# NIFTY V33 — D6 volatility and range

Risk information is more useful than new directional indicators, but no tested risk candidate clears every benchmark and uncertainty gate.

Keep daily close squared return, absolute arithmetic daily return, overnight loggap², regular-session RV5, minute-suffix RV1, high-low logrange and close-grid drawdown separate. Regular RV5 averages five edge-completed 5 minute grids. Annualized realized volatility is√(252*RV5). Official close reconciliation is outside regular RV5 and enters the V27 total quadratic variation proxy separately.

| clock | target | model | n | primary_loss | crps | qlike | cover80 | cover90 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0855 | logrange | GARCH | 217 | 0.337904 | 0.003536 | — | 0.691244 | 0.751152 |
| 0855 | logrange | Gaussian_EGARCH | 217 | 0.519668 | 0.004258 | — | 0.686636 | 0.778802 |
| 0855 | logrange | HAR | 217 | 0.170130 | 0.002408 | — | 0.788018 | 0.880184 |
| 0855 | logrange | Student_EGARCH | 217 | 0.621184 | 0.004015 | — | 0.672811 | 0.778802 |
| 0855 | logrange | control | 217 | 0.179120 | 0.002432 | — | 0.778802 | 0.898618 |
| 0855 | logrange | historical | 217 | 0.222212 | 0.002838 | — | 0.760369 | 0.861751 |
| 0855 | logrange | raw_IV_mapped | 217 | 0.428241 | 0.004730 | — | 0.746544 | 0.889401 |
| 0855 | logrange | selected_ridge | 217 | 0.162767 | 0.002357 | — | 0.783410 | 0.880184 |
| 0855 | logrange | selected_tree | 217 | 0.170255 | 0.002381 | — | 0.783410 | 0.889401 |
| 0855 | logrv | GARCH | 217 | 0.453008 | 0.000018 | 0.274884 | 0.834101 | 0.926267 |
| 0855 | logrv | Gaussian_EGARCH | 217 | 0.619147 | 0.000018 | 0.518430 | 0.847926 | 0.912442 |
| 0855 | logrv | HAR | 217 | 0.336319 | 0.000016 | 0.178833 | 0.801843 | 0.866359 |
| 0855 | logrv | Student_EGARCH | 217 | 0.757635 | 0.000017 | 0.847675 | 0.866359 | 0.903226 |
| 0855 | logrv | control | 217 | 0.432265 | 0.000016 | 0.256027 | 0.811060 | 0.866359 |
| 0855 | logrv | historical | 217 | 0.525889 | 0.000020 | 0.318658 | 0.792627 | 0.880184 |
| 0855 | logrv | raw_IV_mapped | 217 | 0.449134 | 0.000018 | 0.224048 | 0.774194 | 0.866359 |
| 0855 | logrv | selected_ridge | 217 | 0.335382 | 0.000015 | 0.199019 | 0.811060 | 0.884793 |
| 0855 | logrv | selected_tree | 217 | 0.328731 | 0.000015 | 0.190995 | 0.801843 | 0.870968 |
| 1020 | logrange | GARCH | 216 | 0.332470 | 0.003512 | — | 0.694444 | 0.754630 |
| 1020 | logrange | Gaussian_EGARCH | 216 | 0.507292 | 0.004256 | — | 0.689815 | 0.782407 |
| 1020 | logrange | HAR | 216 | 0.147424 | 0.002225 | — | 0.782407 | 0.884259 |
| 1020 | logrange | Student_EGARCH | 216 | 0.597279 | 0.004010 | — | 0.675926 | 0.782407 |
| 1020 | logrange | control | 216 | 0.162073 | 0.002286 | — | 0.763889 | 0.893519 |
| 1020 | logrange | historical | 216 | 0.222024 | 0.002843 | — | 0.759259 | 0.861111 |
| 1020 | logrange | raw_IV_mapped | 216 | 0.425783 | 0.004728 | — | 0.750000 | 0.888889 |
| 1020 | logrange | selected_ridge | 216 | 0.152113 | 0.002252 | — | 0.796296 | 0.879630 |
| 1020 | logrange | selected_tree | 216 | 0.139060 | 0.002167 | — | 0.814815 | 0.893519 |
| 1020 | suffix_logrv | GARCH | 216 | 0.427254 | 0.000010 | 0.270046 | 0.791667 | 0.935185 |
| 1020 | suffix_logrv | Gaussian_EGARCH | 216 | 0.593283 | 9.9925e-06 | 0.503865 | 0.828704 | 0.902778 |
| 1020 | suffix_logrv | HAR | 216 | 0.306642 | 9.14055e-06 | 0.179119 | 0.805556 | 0.907407 |
| 1020 | suffix_logrv | Student_EGARCH | 216 | 0.714604 | 9.64995e-06 | 0.803121 | 0.847222 | 0.898148 |
| 1020 | suffix_logrv | control | 216 | 0.356115 | 8.98827e-06 | 0.206421 | 0.800926 | 0.879630 |
| 1020 | suffix_logrv | historical | 216 | 0.528133 | 0.000012 | 0.311826 | 0.759259 | 0.875000 |
| 1020 | suffix_logrv | raw_IV_mapped | 216 | 0.435837 | 0.000011 | 0.217727 | 0.787037 | 0.879630 |
| 1020 | suffix_logrv | selected_ridge | 216 | 0.311802 | 8.71829e-06 | 0.196745 | 0.782407 | 0.898148 |
| 1020 | suffix_logrv | selected_tree | 216 | 0.287954 | 8.41687e-06 | 0.189908 | 0.805556 | 0.935185 |
| 1500 | logrange | GARCH | 216 | 0.332470 | 0.003512 | — | 0.694444 | 0.754630 |
| 1500 | logrange | Gaussian_EGARCH | 216 | 0.507292 | 0.004256 | — | 0.689815 | 0.782407 |
| 1500 | logrange | HAR | 216 | 0.117867 | 0.001975 | — | 0.800926 | 0.875000 |
| 1500 | logrange | Student_EGARCH | 216 | 0.597279 | 0.004010 | — | 0.675926 | 0.782407 |
| 1500 | logrange | control | 216 | 0.128658 | 0.002043 | — | 0.791667 | 0.865741 |
| 1500 | logrange | historical | 216 | 0.222024 | 0.002843 | — | 0.759259 | 0.861111 |
| 1500 | logrange | raw_IV_mapped | 216 | 0.425783 | 0.004728 | — | 0.750000 | 0.888889 |
| 1500 | logrange | selected_ridge | 216 | 0.124800 | 0.002015 | — | 0.810185 | 0.861111 |
| 1500 | logrange | selected_tree | 216 | 0.104887 | 0.001905 | — | 0.824074 | 0.912037 |
| 1500 | suffix_logrv | GARCH | 216 | 0.941443 | 2.64404e-06 | 0.721841 | 0.777778 | 0.847222 |
| 1500 | suffix_logrv | Gaussian_EGARCH | 216 | 1.083358 | 2.6194e-06 | 1.173157 | 0.768519 | 0.856481 |
| 1500 | suffix_logrv | HAR | 216 | 0.804490 | 2.47395e-06 | 0.582933 | 0.791667 | 0.870370 |
| 1500 | suffix_logrv | Student_EGARCH | 216 | 1.180701 | 2.5984e-06 | 1.481784 | 0.782407 | 0.851852 |
| 1500 | suffix_logrv | control | 216 | 0.836634 | 2.47756e-06 | 0.589742 | 0.768519 | 0.856481 |
| 1500 | suffix_logrv | historical | 216 | 0.984890 | 2.80723e-06 | 0.692736 | 0.680556 | 0.824074 |
| 1500 | suffix_logrv | raw_IV_mapped | 216 | 0.958417 | 2.62575e-06 | 0.669409 | 0.745370 | 0.842593 |
| 1500 | suffix_logrv | selected_ridge | 216 | 0.859340 | 2.50695e-06 | 0.592020 | 0.782407 | 0.888889 |
| 1500 | suffix_logrv | selected_tree | 216 | 0.858024 | 2.48761e-06 | 0.591409 | 0.800926 | 0.879630 |
| previous_1815 | logrange | GARCH | 217 | 0.337904 | 0.003536 | — | 0.691244 | 0.751152 |
| previous_1815 | logrange | Gaussian_EGARCH | 217 | 0.519668 | 0.004258 | — | 0.686636 | 0.778802 |
| previous_1815 | logrange | HAR | 217 | 0.170130 | 0.002408 | — | 0.788018 | 0.880184 |
| previous_1815 | logrange | Student_EGARCH | 217 | 0.621184 | 0.004015 | — | 0.672811 | 0.778802 |
| previous_1815 | logrange | control | 217 | 0.187111 | 0.002490 | — | 0.774194 | 0.875576 |
| previous_1815 | logrange | historical | 217 | 0.222212 | 0.002838 | — | 0.760369 | 0.861751 |
| previous_1815 | logrange | raw_IV_mapped | 217 | 0.428241 | 0.004730 | — | 0.746544 | 0.889401 |
| previous_1815 | logrange | selected_ridge | 217 | 0.171793 | 0.002413 | — | 0.774194 | 0.875576 |
| previous_1815 | logrange | selected_tree | 217 | 0.175204 | 0.002434 | — | 0.792627 | 0.875576 |
| previous_1815 | logrv | GARCH | 217 | 0.453008 | 0.000018 | 0.274884 | 0.834101 | 0.926267 |
| previous_1815 | logrv | Gaussian_EGARCH | 217 | 0.619147 | 0.000018 | 0.518430 | 0.847926 | 0.912442 |
| previous_1815 | logrv | HAR | 217 | 0.336318 | 0.000016 | 0.178832 | 0.801843 | 0.866359 |
| previous_1815 | logrv | Student_EGARCH | 217 | 0.757635 | 0.000017 | 0.847675 | 0.866359 | 0.903226 |
| previous_1815 | logrv | control | 217 | 0.479960 | 0.000017 | 0.249418 | 0.783410 | 0.866359 |
| previous_1815 | logrv | historical | 217 | 0.525889 | 0.000020 | 0.318658 | 0.792627 | 0.880184 |
| previous_1815 | logrv | raw_IV_mapped | 217 | 0.449134 | 0.000018 | 0.224048 | 0.774194 | 0.866359 |
| previous_1815 | logrv | selected_ridge | 217 | 0.344785 | 0.000015 | 0.198743 | 0.801843 | 0.884793 |
| previous_1815 | logrv | selected_tree | 217 | 0.326960 | 0.000015 | 0.177197 | 0.811060 | 0.875576 |

At 08:55 selected_tree has log RVpoint loss 0.328731 against HAR 0.336319, but variance QLIKE 0.190995 is worse than HAR 0.178833. At 15:00,HARhas suffixlog RVloss 0.804490 against selected_tree 0.858024. A favorable mean point score is not a superior complete risk law. The stand-alone logrange heads are diagnostic and do not themselves enforce an observed high/low floor; only jointscenario laws do.

GARCH/Gaussian EGARCH/Student EGARCH are bounded monthly past-only refits with daily filtering. Risk-unit mapping uses only past observations, because a model of daily return variance does not directly forecast RTHRV 5 or range. Raw IV_mappedis explicitly target-calibrated on the past and is not relabeled the old protected raw IVlaw. Optimizer states/statuses and target mappings are retained.

## Exact V27 one-session reference

| state | proxy | n | qlike | clock | target |
| --- | --- | --- | --- | --- | --- |
| G_state_vol | next_tqv_vol | 265 | 0.430640 | native09:10 with08:55GIFT | origin session full tqv variance |
| G_state_vol | next_daily_abs | 265 | 1.427405 | native09:10 with08:55GIFT | origin session squared closeclose return |
| S_state_vol | next_tqv_vol | 265 | 0.495472 | native09:10 with08:55GIFT | origin session full tqv variance |
| S_state_vol | next_daily_abs | 265 | 1.504329 | native09:10 with08:55GIFT | origin session squared closeclose return |
| RE_vol | next_tqv_vol | 265 | 0.375325 | native09:10 with08:55GIFT | origin session full tqv variance |
| RE_vol | next_daily_abs | 265 | 1.375833 | native09:10 with08:55GIFT | origin session squared closeclose return |
| HAR_vol | next_tqv_vol | 265 | 0.400961 | native09:10 with08:55GIFT | origin session full tqv variance |
| HAR_vol | next_daily_abs | 265 | 1.361829 | native09:10 with08:55GIFT | origin session squared closeclose return |
| GIFT_vol | next_tqv_vol | 265 | 0.265910 | native09:10 with08:55GIFT | origin session full tqv variance |
| GIFT_vol | next_daily_abs | 265 | 1.284450 | native09:10 with08:55GIFT | origin session squared closeclose return |

The 0.265910 GIFTQLIKE and 0.430640 Gaussian reference use annualized gap²+RV5+officialclosingreconciliation² on the original origin-state sample. At 09:10 the origin session is still mostly future; this is the next session from the previous close, not sessioni+1 after the current day. It is not the same target as standalone RTHRV 5, dailyreturn², or 5/21 session risk. [Reproduction definitions/errors](replay/V27-risk.json).

[Coherent realized-vol/range/drawdown CRPS](evaluation/joint-leaderboard.csv) · [strict regular-minute sensitivity](evaluation/strict-minute-sensitivity.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
