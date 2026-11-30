# V27 — Continuous And Jump Sensitive Risk

**Separating continuous (bipower) variation from the jump-sensitive residual RV − BV does not improve volatility forecasts at any horizon tested, and large-move flags carry no incremental forecasting information.** Downside/upside semivariance splits help one-day forecasts but not the protected multi-session targets.

## How much "jump-sensitive" variation is there?

Mean (median) share (RV − BV)⁺/RV at 5 minutes: 0.145 (0.105). The BNS ratio statistic exceeds the 0.1% critical value on 13.8% of sessions, and a 5-minute move above 5 bipower-standard-deviations occurs on 22.0%. These frequencies are far too high to be economic jumps. They reflect finite sampling (75 returns), volatility clustering inside the day and the strong opening burst (Report 7). No session is labelled a confirmed jump. The jump share is almost serially uncorrelated (lag-1 ACF 0.113), while log BV is the most persistent series measured (0.597).

## One-step chronological tests (next-session total QV, evaluation era)

| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| total_HAR | 270 | 0.405596 | 0.562583 | 0.000000 | 0.000000 | 0.000000 |
| continuous_HAR | 270 | 0.410389 | 0.558775 | -0.004793 | -0.018261 | 0.008192 |
| continuous_HAR+jump_share | 270 | 0.418110 | 0.564533 | -0.012514 | -0.040022 | 0.007892 |
| total_HAR+BNS_flag | 270 | 0.408747 | 0.564067 | -0.003151 | -0.018043 | 0.007024 |
| total_HAR+big_5min_move_flag | 270 | 0.410069 | 0.567790 | -0.004473 | -0.013399 | 0.003813 |
| semivariance_split_D | 270 | 0.369640 | 0.515741 | 0.035956 | 0.004967 | 0.073312 |
| medrv_HAR | 270 | 0.420366 | 0.563505 | -0.014770 | -0.042600 | 0.006525 |

## Protected 5/21-session target

| model | n | rv_mae | rv_crps | variance_qlike | expand25_brier | expand50_brier |
|---|---|---|---|---|---|---|
| HAR_tqv5 | 265 | 0.042050 | 0.029641 | 0.364858 | 0.159541 | 0.115075 |
| HAR_CJ | 265 | 0.040713 | 0.029096 | 0.370508 | 0.167276 | 0.111388 |
| HAR_RQ | 265 | 0.042818 | 0.030345 | 0.373503 | 0.163759 | 0.118412 |
| HAR_RS | 265 | 0.041532 | 0.029503 | 0.376370 | 0.167767 | 0.120739 |
| HAR_RS_sym | 265 | 0.042163 | 0.029611 | 0.367977 | 0.163778 | 0.117421 |
| HAR_tqv_freq_bv_5m | 265 | 0.040887 | 0.029115 | 0.356194 | 0.156465 | 0.111286 |
| HAR_tqv_freq_medrv_5m | 265 | 0.041040 | 0.029187 | 0.357414 | 0.156308 | 0.110989 |
| RealEGARCH_tqv5 | 265 | 0.040050 | 0.028688 | 0.376912 | 0.171844 | 0.122596 |
| RealEGARCH_bv | 265 | 0.040166 | 0.028867 | 0.385029 | 0.172700 | 0.122226 |

| model | n | rv_mae | rv_crps | variance_qlike | expand25_brier | expand50_brier |
|---|---|---|---|---|---|---|
| HAR_tqv5 | 217 | 0.039503 | 0.028684 | 0.308743 | 0.233834 | 0.194842 |
| HAR_CJ | 217 | 0.039898 | 0.029701 | 0.365141 | 0.263729 | 0.216930 |
| HAR_RQ | 217 | 0.040188 | 0.029097 | 0.314995 | 0.233023 | 0.196039 |
| HAR_RS | 217 | 0.038959 | 0.028076 | 0.297681 | 0.227535 | 0.194875 |
| HAR_RS_sym | 217 | 0.039033 | 0.028226 | 0.300561 | 0.230363 | 0.197051 |
| HAR_tqv_freq_bv_5m | 217 | 0.039396 | 0.028742 | 0.313072 | 0.238633 | 0.200605 |
| HAR_tqv_freq_medrv_5m | 217 | 0.039412 | 0.028793 | 0.312972 | 0.238148 | 0.199693 |
| RealEGARCH_tqv5 | 217 | 0.035726 | 0.028135 | 0.319511 | 0.199684 | 0.158176 |
| RealEGARCH_bv | 217 | 0.036491 | 0.028646 | 0.333351 | 0.200372 | 0.157976 |

Answers:
- *Is persistent continuous variation more useful than isolated large movements?* The continuous component is more persistent, but replacing total RV with it does not improve forecasts.
- *Do large-movement proxies predict expansion?* No (BNS and big-move flags: negative point gains).
- *Does separating components improve EGARCH or realized-GARCH updates?* No: Realized EGARCH with the BV measure is not better than with total QV.
- *Does downside variation behave differently?* At one day, the four-way signed split (RS−, RS+, negative and positive gaps) improves next-session QLIKE (+0.036, interval above zero). At the protected horizons HAR_RS's small advantage over HAR_tqv5 is not interval-supported (Report 14), and a symmetric control with the same parameter count (HAR_RS_sym) is shown for comparison.
