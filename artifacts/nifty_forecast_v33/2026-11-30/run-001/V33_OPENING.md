# NIFTY V33 — D1 opening-gap prediction

Opening direction is the strongest daily directional relationship, and much of it was already established by V16/V17.

D1 is O/Cprev−1. Current official O is unknown at every premarket clock. The new 08:55 control uses recent completed cash returns/risk and current eligible GIFT/basis/error history. Missing current GIFT is explicitly imputed from training and cannot be called a live fresh GIFT quote.

| model | n | brier | log_loss | correct | balanced_accuracy | auc | base_positive_rate | crps | mae | rmse | cover80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| best_single | 217 | 0.085639 | 0.292399 | 0.903226 | 0.903330 | 0.959098 | 0.497696 | 0.001514 | 0.001992 | 0.003484 | 0.843318 | 0.006481 |
| control | 217 | 0.085639 | 0.292399 | 0.903226 | 0.903330 | 0.959098 | 0.497696 | 0.001514 | 0.001992 | 0.003484 | 0.843318 | 0.006481 |
| selected_ridge | 217 | 0.085639 | 0.292399 | 0.903226 | 0.903330 | 0.959098 | 0.497696 | 0.001514 | 0.001992 | 0.003484 | 0.843318 | 0.006481 |
| equal_pool | 217 | 0.085639 | 0.292399 | 0.903226 | 0.903330 | 0.959098 | 0.497696 | 0.001514 | 0.001992 | 0.003484 | 0.843318 | 0.006481 |
| latestGIFT | 210 | 0.086147 | 0.292091 | 0.909524 | 0.909561 | 0.947433 | 0.495238 | 0.001488 | 0.002024 | 0.002799 | 0.742857 | 0.005572 |
| basisGIFT | 210 | 0.086595 | 0.293351 | 0.900000 | 0.900127 | 0.947977 | 0.495238 | 0.001482 | 0.002013 | 0.002791 | 0.747619 | 0.005573 |
| selected_tree | 217 | 0.101908 | 0.337425 | 0.889401 | 0.889696 | 0.956380 | 0.497696 | 0.001825 | 0.002365 | 0.004202 | 0.774194 | 0.006721 |
| neutral | 217 | 0.250000 | 0.693147 | 0.497696 | 0.500000 | 0.500000 | 0.497696 | 0.003490 | 0.004467 | 0.007229 | 0.682028 | 0.009327 |
| Gaussian | 217 | 0.250983 | 0.695115 | 0.497696 | 0.500000 | 0.450858 | 0.497696 | 0.003506 | 0.004487 | 0.007248 | 0.866359 | 0.016076 |
| Gaussian_EGARCH | 217 | 0.251073 | 0.695298 | 0.497696 | 0.500000 | 0.465766 | 0.497696 | 0.003452 | 0.004487 | 0.007248 | 0.866359 | 0.018085 |
| Student_EGARCH | 217 | 0.251114 | 0.695386 | 0.497696 | 0.500000 | 0.477786 | 0.497696 | 0.003422 | 0.004487 | 0.007247 | 0.847926 | 0.017126 |
| GARCH | 217 | 0.251132 | 0.695415 | 0.497696 | 0.500000 | 0.450773 | 0.497696 | 0.003453 | 0.004487 | 0.007247 | 0.875576 | 0.017317 |
| Student | 217 | 0.251542 | 0.696237 | 0.497696 | 0.500000 | 0.438328 | 0.497696 | 0.003465 | 0.004487 | 0.007248 | 0.838710 | 0.014722 |
| historical | 217 | 0.254767 | 0.702758 | 0.479263 | 0.481439 | 0.446398 | 0.497696 | 0.003512 | 0.004492 | 0.007247 | 0.672811 | 0.009205 |
| price | 217 | 0.265273 | 0.729687 | 0.497696 | 0.499235 | 0.483265 | 0.497696 | 0.003534 | 0.004609 | 0.007376 | 0.746544 | 0.011100 |
| momentum | 217 | 0.286757 | 0.803422 | 0.552995 | 0.553007 | 0.524975 | 0.497696 | 0.003757 | 0.004793 | 0.007509 | 0.645161 | 0.009203 |
| reversal | 217 | 0.305859 | 0.836680 | 0.447005 | 0.446993 | 0.472222 | 0.497696 | 0.003745 | 0.004795 | 0.007565 | 0.640553 | 0.009203 |

The control has 217 confirmation origins; latest GIFT has 210 because of its stricter requirement for an observed current signal and 40 eligible historical errors. Compare only matched dates in [paired contrasts](evaluation/paired-comparisons.csv). The 90.32% control accuracy and 90.95% latest GIFTaccuracy therefore do not rank the two on identical samples. The old 88.71% record uses 248 different archived dates/recipe and is not a prospective before/after improvement.

The exact old score is 0.100841452503, not a rounded approximation. The V16 double-precision residual quantile recipe reproduces it; stored float 32 atoms are not substituted for the original double calculation. [Exact old forecasts/laws](replay/V16-opening.csv), [V17reference](replay/V17-opening.csv). The selected_ridge/best_single/equal_pool are identical to the control for this head because development nominated no new opening group. A tree on the same controls remains a distinct candidate, not added GIFT 7 information.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
