# V27 — Intraday Volatility Concentration

**NIFTY variance is heavily front-loaded: the first 15 minutes carry 19.4% of one-minute RV in 4% of the session, the first hour 36.1%.** At a same-clock 10:15 decision, first-hour variation improves the forecast of the remaining session's RV. Prior-session concentration measures add essentially nothing to next-day or multi-day forecasts, and morning concentration does not predict weekly volatility.

## Seasonality (regular sessions; uniform benchmark = share of clock time)

| block | mean_share_of_RV | uniform_time_share | concentration_ratio |
|---|---|---|---|
| first15 | 0.1937 | 0.0400 | 4.8414 |
| first30 | 0.2644 | 0.0800 | 3.3055 |
| first60 | 0.3609 | 0.1600 | 2.2554 |
| midday | 0.2024 | 0.3200 | 0.6326 |
| last60 | 0.1603 | 0.1600 | 1.0020 |
| last30 | 0.0877 | 0.0800 | 1.0958 |
| morning | 0.6043 | 0.5013 | 1.2054 |
| afternoon | 0.3957 | 0.4987 | 0.7935 |

Mean 15-minute-block HHI is 0.1038 against 0.04 for uniform variation. The full minute profile is in [minute-variance-profile.csv](database/minute-variance-profile.csv) and ![profile](figures/signature-and-profile.png). Seasonal ratios used in forecasts are estimated from earlier sessions only. Muhurat sessions are excluded from block measures, and their concentration features carry the prior regular session forward.

## Same-clock post-open experiment (10:15 IST, regular sessions)

Target: log RV from 10:15 to 15:30 of the same session. Parent: prior-close HF HAR + the realized opening gap (known at 09:15), issued at the same 10:15 clock. Candidates add the completed first-hour RV.
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| parent_1015_no_firsthour | 268 | 0.172173 | 0.305450 | 0.000000 | 0.000000 | 0.000000 |
| +first_hour_RV | 268 | 0.152977 | 0.260430 | 0.019196 | 0.006339 | 0.032622 |
| first_hour_x_past_seasonal_ratio_only | 268 | 0.166463 | 0.274577 | 0.005711 | -0.026087 | 0.032965 |

Next-five-session close-to-close variance, decided at 10:15:
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| parent_1015_no_firsthour | 263 | 0.353000 | 0.805526 | 0.000000 | 0.000000 | 0.000000 |
| +first_hour_RV | 263 | 0.354057 | 0.802696 | -0.001057 | -0.016720 | 0.011449 |
| +first_hour_share | 263 | 0.354057 | 0.802696 | -0.001057 | -0.015901 | 0.011564 |

## Prior-session concentration at the native 09:10 clock

Next-session total QV:
| model | n | qlike | sq_log_error | qlike_gain_vs_parent | gain_lower95 | gain_upper95 |
|---|---|---|---|---|---|---|
| total_HAR | 268 | 0.405124 | 0.558024 | 0.000000 | 0.000000 | 0.000000 |
| +prior_first60_share | 268 | 0.407366 | 0.561178 | -0.002242 | -0.006470 | 0.001250 |
| +prior_last60_log | 268 | 0.375917 | 0.528809 | 0.029207 | 0.001781 | 0.062855 |
| +prior_hhi15 | 268 | 0.404031 | 0.556128 | 0.001093 | -0.012712 | 0.012572 |
| +all_three | 268 | 0.379671 | 0.524550 | 0.025453 | -0.030144 | 0.078761 |

Protected 5/21-session target:
| model | n | rv_mae | rv_crps | variance_qlike | expand25_brier |
|---|---|---|---|---|---|
| HAR_tqv5 | 265 | 0.042050 | 0.029641 | 0.364858 | 0.159541 |
| HAR_tqv5_conc | 265 | 0.047843 | 0.034378 | 0.389681 | 0.162610 |
| HAR_tqv5_morning | 265 | 0.044185 | 0.030937 | 0.380990 | 0.166241 |
| HAR_tqv5_lasthour | 265 | 0.042850 | 0.030131 | 0.377312 | 0.165333 |

| model | n | rv_mae | rv_crps | variance_qlike | expand25_brier |
|---|---|---|---|---|---|
| HAR_tqv5 | 217 | 0.039503 | 0.028684 | 0.308743 | 0.233834 |
| HAR_tqv5_conc | 217 | 0.041778 | 0.030313 | 0.343224 | 0.244697 |
| HAR_tqv5_morning | 217 | 0.040198 | 0.028962 | 0.311216 | 0.234961 |
| HAR_tqv5_lasthour | 217 | 0.041383 | 0.029990 | 0.332711 | 0.244662 |

Answers:
- *Does unusually concentrated morning volatility predict subsequent daily or weekly volatility?* No.
- *Does closing-hour variation predict next-session risk?* Marginally: the last-hour log RV improves next-session total-QV QLIKE, with an interval just above zero. It does not carry over to the 5/21-session targets.
- *Is there information beyond total accumulated variance?* Only intraday within the same session. A post-open forecast is never compared with a prior-close forecast here; each comparison uses a parent at the same clock.
