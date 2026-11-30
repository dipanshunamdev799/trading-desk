# NIFTY V34 — Multi-timeframe technical research

No new primary candidate from this source family qualifies.

Completed 1/5/15/30/60 minute log-price EMA/SMA5/20 slopes, acceleration, distance, MACD12/26, RSI14, ATR14, compression and extrema are retained. The bounded 12-input primary head is compared with raw returns 1/5/15/30/60 minutes, past daily 1/5/21 returns, gap and risk. It encodes known price history; no independent information source is invented. A separate fixed secondary head also tests Wilder-style 14 period ADX on all five frames, candle bodies/wicks and declining recent variation; it has no primary rank. Every candle is complete and has its 60-second guard; no partial higher-timeframe candle is filled. Pooled return Brier 0.253864 worsens control 0.253299; its development nomination does not hold in confirmation.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | MTF | 0.253864 | 0.501447 | — | 0.001425 | 0.885995 |
| risk | MTF | — | — | 0.232536 | 2.79384e-06 | 0.880787 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | ADX_candles | 0.254070 | 0.489005 | — | 0.001423 |
| return | MTF_delay1 | 0.254192 | 0.489583 | — | 0.001425 |
| return | MTF_past_random | 0.253268 | 0.486690 | — | 0.001423 |
| risk | ADX_candles | — | — | 0.221371 | 2.72511e-06 |
| risk | MTF_delay1 | — | — | 0.225141 | 2.77798e-06 |
| risk | MTF_past_random | — | — | 0.229005 | 2.75934e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | neutral | 0.251656 | -0.001656 | -0.007846 | -0.007786 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | neutral | 0.250012 | -0.000012 | -0.003802 | -0.004539 | 1.000000 | Failed hypothesis |
| return | 0925 | 30 | gap_conditional | 0.247161 | 0.001079 | -0.005154 | -0.005042 | 1.000000 | Small uncertain improvement |
| return | 0925 | 60 | history | 0.251711 | -0.001869 | -0.005749 | -0.005615 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.256880 | -0.006880 | -0.013962 | -0.013156 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.259858 | -0.012650 | -0.030700 | -0.033787 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.254390 | -0.004390 | -0.009733 | -0.008755 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.258244 | -0.008244 | -0.016388 | -0.015365 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.251604 | -0.001604 | -0.008563 | -0.007726 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | MTF_past_random | 0.250388 | -0.001923 | -0.006392 | -0.006221 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.255542 | -0.007058 | -0.019328 | -0.019722 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.259172 | -0.009595 | -0.028621 | -0.026841 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.253312 | -0.004399 | -0.016773 | -0.015093 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.250189 | -0.009311 | -0.021350 | -0.020433 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.256247 | -0.008181 | -0.023239 | -0.023393 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.255459 | -0.005578 | -0.017475 | -0.015464 | 1.000000 | Failed hypothesis |
| risk | 0925 | 0 | HAR | 0.179627 | -0.043699 | -0.076697 | -0.085950 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.180967 | -0.022516 | -0.046184 | -0.048768 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.139443 | -0.024465 | -0.050192 | -0.056278 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.120665 | -0.023755 | -0.045471 | -0.052617 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.232967 | -0.060073 | -0.101556 | -0.107345 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.205343 | -0.020962 | -0.049251 | -0.049589 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.194029 | -0.040427 | -0.075576 | -0.081028 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.147382 | -0.027971 | -0.051112 | -0.056019 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.211251 | -0.025771 | -0.061048 | -0.049812 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.465193 | -0.054359 | -0.292263 | -0.273888 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | MTF_delay1 | 0.351448 | -0.012850 | -0.024721 | -0.025361 | 1.000000 | Failed hypothesis |
| risk | 1230 | 60 | MTF_delay1 | 0.226070 | -0.012233 | -0.023176 | -0.024356 | 1.000000 | Failed hypothesis |
| risk | 1400 | 0 | static | 0.284099 | -0.034158 | -0.067498 | -0.055902 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.317552 | -0.013310 | -0.041521 | -0.039953 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.279465 | -0.024170 | -0.080963 | -0.077907 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.185081 | -0.009567 | -0.052629 | -0.049995 | 1.000000 | Failed hypothesis |

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
