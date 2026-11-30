# V27 — Realized Volatility Measurement

**Better present-volatility measurement did not translate into better forecasts of the protected future close-to-close volatility.** Within one log-HAR design, the 5-minute total-QV measure beats daily squared returns (monthly RV CRPS 0.028684 vs 0.030879). But every HAR built on any estimator stays far behind the daily-return Gaussian EGARCH (0.021846). The choice among reasonable estimators matters much less than model structure.

## Estimators (all in daily variance units; annualize ×252)

| estimator | definition | sampling | assumption / note |
|---|---|---|---|
| RV_k | Σ r²_k on the k-minute grid (k = 1, 2, 5, 10, 15, 30) | regular-session grid, partial edge intervals | consistent for quadratic variation without noise |
| RV_k,ss | mean over all k offsets | subsampled | lower variance than one offset |
| BV | (π/2)·n/(n−1)·Σ\|r_j\|\|r_j−1\| | 5-min and 1-min | jump-robust continuous variation |
| MedRV | Andersen–Dobrev–Schaumburg median of three | 5-min | jump-robust; downward small-sample bias |
| RS± | Σ r² 1(r ≷ 0) | 5-min | realized semivariances |
| RQ, TQ | (n/3)Σr⁴, tripower quarticity | 5-min | measurement-error / BNS denominator |
| RK | Parzen realized kernel, H ≈ 0.5·n^0.6 | 1-min | noise-robust under short-lived noise or staleness |
| Parkinson, Garman–Klass, Rogers–Satchell | official regular-session OHLC | daily | drift-free range assumptions |
| tqv | overnight² + RV5,ss + final² | — | total close-to-close quadratic-variation proxy |

## Signature and estimator agreement (464 regular sessions)

| estimator | frequency_min | subsampled | mean_annualized_vol | median_annualized_vol | ratio_to_rv5_ss | corr_log_with_rv5_ss | mean_offset_cv |
|---|---|---|---|---|---|---|---|
| rv_1m | 1.0000 | False | 0.1000 | 0.0858 | 0.9835 | 0.9725 | — |
| rv_2m | 2.0000 | False | 0.1006 | 0.0867 | 0.9952 | 0.9831 | 0.0533 |
| rv_2m_ss | 2.0000 | True | 0.1010 | 0.0871 | 1.0034 | 0.9875 | 0.0533 |
| rv_5m | 5.0000 | False | 0.1005 | 0.0860 | 0.9944 | 0.9856 | 0.1132 |
| rv_5m_ss | 5.0000 | True | 0.1008 | 0.0859 | 1.0000 | 1.0000 | 0.1132 |
| rv_10m | 10.0000 | False | 0.1011 | 0.0856 | 1.0050 | 0.9582 | 0.1538 |
| rv_10m_ss | 10.0000 | True | 0.1005 | 0.0862 | 0.9941 | 0.9894 | 0.1538 |
| rv_15m | 15.0000 | False | 0.1015 | 0.0841 | 1.0141 | 0.9372 | 0.1783 |
| rv_15m_ss | 15.0000 | True | 0.1008 | 0.0853 | 1.0005 | 0.9740 | 0.1783 |
| rv_30m | 30.0000 | False | 0.1011 | 0.0823 | 1.0066 | 0.8771 | 0.2363 |
| rv_30m_ss | 30.0000 | True | 0.1014 | 0.0843 | 1.0124 | 0.9344 | 0.2363 |
| bv_1m | — | False | 0.0930 | 0.0809 | 0.8520 | 0.9270 | — |
| bv_5m | — | False | 0.0923 | 0.0796 | 0.8389 | 0.9313 | — |
| medrv_5m | — | False | 0.0900 | 0.0771 | 0.7976 | 0.9183 | — |
| rk_1m_parzen | — | False | 0.1007 | 0.0858 | 0.9973 | 0.9747 | — |
| parkinson | — | False | 0.1008 | 0.0812 | 0.9991 | 0.7972 | — |
| garman_klass | — | False | 0.1001 | 0.0816 | 0.9857 | 0.8293 | — |
| rogers_satchell | — | False | 0.0992 | 0.0788 | 0.9694 | 0.7913 | — |
| regular_sq | — | False | 0.1025 | 0.0604 | 1.0336 | 0.2891 | — |

The signature curve is flat (1-min RV/5-min RV = 0.984), so the noise-robust kernel adds nothing measurable. Offset dispersion grows with interval (CV 0.24 at 30 min). BV/RV ≈ 0.84 is the expected jump-sensitive gap (Report 8). Range estimators match RV in mean but are much noisier day-to-day (log correlation ≈ 0.8). The squared regular-session return alone correlates only 0.29 with RV.

## Does measurement choice change the ORIGINAL target forecast?

Same log-HAR (D/W/M), overnight² and final² always included; only the regular-session estimator changes:

| horizon | rv_crps | variance_qlike | rv_mae | expand25_brier | measure |
|---|---|---|---|---|---|
| 5 | 0.029115 | 0.356194 | 0.040887 | 0.156465 | bv_5m |
| 5 | 0.029187 | 0.357414 | 0.041040 | 0.156308 | medrv_5m |
| 5 | 0.029686 | 0.362987 | 0.042280 | 0.159714 | rk_1m_parzen |
| 5 | 0.029503 | 0.360486 | 0.041855 | 0.159215 | rv_10m |
| 5 | 0.029645 | 0.363322 | 0.042157 | 0.159564 | rv_10m_ss |
| 5 | 0.029497 | 0.355346 | 0.041996 | 0.157929 | rv_15m |
| 5 | 0.029696 | 0.363015 | 0.042281 | 0.159695 | rv_15m_ss |
| 5 | 0.029727 | 0.367572 | 0.042066 | 0.159788 | rv_1m |
| 5 | 0.029752 | 0.368617 | 0.042132 | 0.159688 | rv_2m |
| 5 | 0.029720 | 0.368259 | 0.042074 | 0.159786 | rv_2m_ss |
| 5 | 0.029613 | 0.362682 | 0.042006 | 0.156873 | rv_30m |
| 5 | 0.029647 | 0.359713 | 0.042246 | 0.158912 | rv_30m_ss |
| 5 | 0.029466 | 0.361226 | 0.041725 | 0.158420 | rv_5m |
| 5 | 0.029641 | 0.364858 | 0.042050 | 0.159541 | rv_5m_ss |
| 21 | 0.028742 | 0.313072 | 0.039396 | 0.238633 | bv_5m |
| 21 | 0.028793 | 0.312972 | 0.039412 | 0.238148 | medrv_5m |
| 21 | 0.028691 | 0.308132 | 0.039679 | 0.233810 | rk_1m_parzen |
| 21 | 0.028568 | 0.309475 | 0.039302 | 0.233930 | rv_10m |
| 21 | 0.028702 | 0.309062 | 0.039637 | 0.234170 | rv_10m_ss |
| 21 | 0.028440 | 0.299004 | 0.039536 | 0.229998 | rv_15m |
| 21 | 0.028675 | 0.307876 | 0.039628 | 0.233521 | rv_15m_ss |
| 21 | 0.028849 | 0.316198 | 0.039474 | 0.234638 | rv_1m |
| 21 | 0.028843 | 0.315649 | 0.039473 | 0.235829 | rv_2m |
| 21 | 0.028788 | 0.314337 | 0.039444 | 0.235281 | rv_2m_ss |
| 21 | 0.028981 | 0.316194 | 0.040123 | 0.239614 | rv_30m |
| 21 | 0.028582 | 0.309524 | 0.039391 | 0.234258 | rv_30m_ss |
| 21 | 0.028722 | 0.310653 | 0.039524 | 0.236650 | rv_5m |
| 21 | 0.028684 | 0.308743 | 0.039503 | 0.233834 | rv_5m_ss |

Original target, labels and evaluation are unchanged throughout. Auxiliary targets (future regular RV, future overnight variance, future tqv) are reported separately in [auxiliary cases](models/auxiliary-target-cases.csv.gz) and are never compared with the protected benchmark.
