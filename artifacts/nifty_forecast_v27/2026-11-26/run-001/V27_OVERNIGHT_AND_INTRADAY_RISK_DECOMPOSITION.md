# V27 — Overnight And Intraday Risk Decomposition

**Overnight and regular-session risk behave very differently, and the most useful new information is overnight-specific, but separate component forecasts do not improve the protected close-to-close target.**

- **Persistence:** overnight variance is far less persistent than regular-session RV (log-ACF lag 1: 0.162 vs 0.559; lag 22: 0.071 vs 0.195).
- **GIFT is the decisive overnight input:** the 08:55 GIFT expected gap cuts next-session overnight-variance QLIKE from 2.076 to 0.690, an interval-supported gain.
- **No cross-component effect in either direction:** prior overnight variance does not help predict the next regular session, and prior intraday RV does not reliably predict the next gap.

## Persistence (log series unless noted)

| series | transform | acf1 | acf2 | acf5 | acf10 | acf22 |
|---|---|---|---|---|---|---|
| overnight_sq | log | 0.162 | 0.139 | 0.136 | 0.074 | 0.071 |
| rv_5m_ss | log | 0.559 | 0.512 | 0.383 | 0.313 | 0.195 |
| tqv_5m | log | 0.492 | 0.391 | 0.350 | 0.276 | 0.214 |
| daily_sq | log | 0.175 | 0.108 | 0.096 | 0.207 | 0.052 |
| bv_5m | log | 0.597 | 0.527 | 0.424 | 0.350 | 0.229 |
| jump_share | level | 0.113 | 0.058 | 0.120 | 0.048 | -0.013 |
| rs_neg | log | 0.432 | 0.388 | 0.315 | 0.244 | 0.165 |
| rs_pos | log | 0.487 | 0.448 | 0.338 | 0.262 | 0.202 |
| abs_gap | level | 0.168 | 0.061 | 0.076 | 0.011 | 0.072 |
| hhi_15m | level | 0.105 | 0.062 | 0.027 | 0.099 | 0.036 |

## Chronological one-step experiments (evaluation era, sessions from 2025-10-15; QLIKE on variance; gain = parent − model, block-21 95% interval)

Next-session regular RV at 09:10:
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| own_HAR | 265 | 0.160139 | 0.294681 | 0.000000 | 0.000000 | 0.000000 |
| +prior_overnight_HAR | 265 | 0.164170 | 0.298736 | -0.004031 | -0.016553 | 0.010993 |
| +gift_expected_gap | 265 | 0.158963 | 0.299019 | 0.001175 | -0.014182 | 0.026269 |
| +iv | 265 | 0.163296 | 0.299391 | -0.003157 | -0.014392 | 0.012513 |
| +foreign_sd | 265 | 0.162402 | 0.301557 | -0.002264 | -0.017694 | 0.020622 |
| +vix | 265 | 0.165360 | 0.275273 | -0.005222 | -0.019406 | 0.007359 |

Regular-session RV at the 09:15 open (gap known):
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| parent_0915_HAR+gift | 265 | 0.158963 | 0.299019 | 0.000000 | 0.000000 | 0.000000 |
| +actual_gap_known_at_open | 265 | 0.159706 | 0.298648 | -0.000743 | -0.005029 | 0.003975 |
| +actual_gap_only_no_gift | 265 | 0.161584 | 0.295935 | -0.002621 | -0.013228 | 0.006640 |

Next-session overnight variance at 09:10:
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| own_HAR | 265 | 2.076326 | 2.622144 | 0.000000 | 0.000000 | 0.000000 |
| +prior_intraday_HAR | 265 | 1.597409 | 2.519274 | 0.478918 | -0.016494 | 1.340584 |
| +gift_expected_gap | 265 | 0.690103 | 1.428479 | 1.386223 | 0.446246 | 2.844811 |
| +foreign_sd | 265 | 1.487798 | 2.464332 | 0.588529 | 0.014985 | 1.557034 |
| +vix | 265 | 1.866644 | 2.496188 | 0.209683 | -0.016167 | 0.487305 |
| +iv | 265 | 1.626809 | 2.528616 | 0.449518 | -0.003811 | 1.259740 |

Next-session total QV and next-session squared close-to-close return:
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| total_HAR | 265 | 0.404500 | 0.552991 | 0.000000 | 0.000000 | 0.000000 |
| component_HAR | 265 | 0.342645 | 0.508979 | 0.061854 | -0.014488 | 0.186802 |
| daily_sq_HAR | 265 | 0.429405 | 0.559461 | -0.024905 | -0.086350 | 0.036351 |
| total_HAR+gift | 265 | 0.222911 | 0.404241 | 0.181589 | 0.044760 | 0.367470 |

| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| daily_sq_HAR | 265 | 1.147480 | 2.986149 | 0.000000 | 0.000000 | 0.000000 |
| total_HF_HAR | 265 | 1.133395 | 2.960484 | 0.014085 | -0.020439 | 0.046723 |
| component_HAR | 265 | 1.145364 | 2.993393 | 0.002116 | -0.056360 | 0.056636 |
| component_HAR+gift | 265 | 1.059020 | 2.783855 | 0.088460 | 0.014579 | 0.157076 |

Answers to the registered questions:
- *Is overnight risk more persistent?* No, it is less persistent.
- *Does overnight variation predict intraday volatility?* Not beyond intraday's own history.
- *Does intraday volatility predict the next overnight risk?* The point estimate is positive, but the interval includes zero.
- *Does GIFT improve same-day volatility beyond its opening-price information?* For the regular session, no. Once the actual gap is known at 09:15, neither GIFT nor the gap adds to the regular-session RV forecast. GIFT's value is the gap itself.
- *Do global conditions act mainly overnight?* Yes, directionally. Offshore dispersion (`foreign_sd`) improves the overnight forecast (lower bound +0.015) but not the regular-session forecast.
- *Does forecasting components improve total close-to-close risk?* At one day, GIFT-augmented components help the squared-return target (gain +0.088, interval above zero). At the protected 5/21-session horizons they do not, as the table below shows.

## Protected target: component vs undivided HF models

| model | n | rv_mae | rv_crps | variance_qlike | rv_cover80 | expand25_brier |
|---|---|---|---|---|---|---|
| HAR_tqv5 | 265 | 0.042050 | 0.029641 | 0.364858 | 0.796226 | 0.159541 |
| HAR_comp | 265 | 0.042592 | 0.030238 | 0.393511 | 0.769811 | 0.167449 |
| COMP_two_equation | 265 | 0.042455 | 0.030260 | 0.392130 | 0.739623 | 0.166224 |
| HAR_tqv5_gift | 265 | 0.040122 | 0.028411 | 0.335425 | 0.777358 | 0.152126 |
| HAR_intraday_only | 265 | 0.041476 | 0.029077 | 0.351403 | 0.784906 | 0.161577 |
| Gaussian_EGARCH | 265 | 0.038528 | 0.026916 | 0.362260 | 0.800000 | 0.172050 |

| model | n | rv_mae | rv_crps | variance_qlike | rv_cover80 | expand25_brier |
|---|---|---|---|---|---|---|
| HAR_tqv5 | 217 | 0.039503 | 0.028684 | 0.308743 | 0.622120 | 0.233834 |
| HAR_comp | 217 | 0.040550 | 0.029756 | 0.354446 | 0.640553 | 0.250665 |
| COMP_two_equation | 217 | 0.040044 | 0.030617 | 0.405452 | 0.654378 | 0.248736 |
| HAR_tqv5_gift | 217 | 0.042210 | 0.031833 | 0.375561 | 0.539171 | 0.270053 |
| HAR_intraday_only | 217 | 0.039397 | 0.029231 | 0.340331 | 0.658986 | 0.242710 |
| Gaussian_EGARCH | 217 | 0.032533 | 0.021846 | 0.170057 | 0.806452 | 0.151577 |

The GIFT signal concerns a single overnight gap with little persistence, so it barely moves 5- or 21-session variance. Placing it in a persistent state recursion is actively harmful (Report 13, arm P07). The randomized overnight/intraday split null is in Report 14.

## Auxiliary targets (labelled separately; not comparable with the protected benchmark)

| horizon | target | model | rv_mae | rv_crps | variance_qlike |
|---|---|---|---|---|---|
| 5 | overnight | HAR_comp | 0.033995 | 0.025592 | 0.868098 |
| 5 | overnight | HAR_dailysq | 0.037728 | 0.027358 | 1.201632 |
| 5 | overnight | HAR_tqv5 | 0.034642 | 0.025684 | 0.896552 |
| 5 | regular | HAR_comp | 0.018735 | 0.013936 | 0.139512 |
| 5 | regular | HAR_dailysq | 0.019126 | 0.014155 | 0.162093 |
| 5 | regular | HAR_tqv5 | 0.020077 | 0.014797 | 0.161984 |
| 5 | tqv | HAR_comp | 0.031798 | 0.023823 | 0.244759 |
| 5 | tqv | HAR_dailysq | 0.034374 | 0.025410 | 0.346965 |
| 5 | tqv | HAR_tqv5 | 0.033403 | 0.025001 | 0.287857 |
| 21 | overnight | HAR_comp | 0.038562 | 0.029640 | 1.056089 |
| 21 | overnight | HAR_dailysq | 0.043986 | 0.031650 | 1.008406 |
| 21 | overnight | HAR_tqv5 | 0.038585 | 0.029099 | 0.924928 |
| 21 | regular | HAR_comp | 0.021236 | 0.016138 | 0.204561 |
| 21 | regular | HAR_dailysq | 0.021971 | 0.015889 | 0.176714 |
| 21 | regular | HAR_tqv5 | 0.021274 | 0.015629 | 0.186073 |
| 21 | tqv | HAR_comp | 0.040527 | 0.030674 | 0.429799 |
| 21 | tqv | HAR_dailysq | 0.042719 | 0.031574 | 0.395004 |
| 21 | tqv | HAR_tqv5 | 0.040288 | 0.029860 | 0.382656 |
