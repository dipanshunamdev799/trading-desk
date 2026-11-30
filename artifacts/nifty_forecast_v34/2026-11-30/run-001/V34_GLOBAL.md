# NIFTY V34 — Global and commodity interactions

No new primary candidate from this source family qualifies.

Current information is joined by availability, market calendar, original publication guards and DST. Raw Asian/foreign bars are read as-of; freshness cap is 90 minutes and change is versus a prior 12 hour anchor. Completed US/Asia/Europe/VIX days are separately as-of joined. Disagreement, oil/rupee, gold/equity and surprise interactions are fixed features. Authentic European intraday opening bars are unavailable; a prior completed European day is not a current European open. Original GIFT vendor-alias/basis and incomplete exact-expiry mapping limitations are preserved; no complete contract map is invented. The current-day GIFT input is the locked 08:55 opening forecast, not an invented fresh observation at every cash clock. Pooled global return Brier 0.254863 and risk QLIKE 0.232907 both trail the respective control/HAR. Conditional subsets remain exploratory, not a repeated V33 global search.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | global | 0.254863 | 0.489583 | — | 0.001431 | 0.886863 |
| risk | global | — | — | 0.232907 | 2.80516e-06 | 0.884838 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | global_delay1 | 0.253203 | 0.482928 | — | 0.001420 |
| return | global_past_random | 0.253347 | 0.493924 | — | 0.001424 |
| risk | global_delay1 | — | — | 0.229413 | 2.74497e-06 |
| risk | global_past_random | — | — | 0.232767 | 2.78439e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | neutral | 0.254786 | -0.004786 | -0.010994 | -0.009862 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | neutral | 0.251117 | -0.001117 | -0.004141 | -0.004401 | 1.000000 | Failed hypothesis |
| return | 0925 | 30 | gap_conditional | 0.248765 | -0.000524 | -0.010084 | -0.009881 | 1.000000 | Failed hypothesis |
| return | 0925 | 60 | history | 0.250956 | -0.001114 | -0.004159 | -0.003083 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.256695 | -0.006695 | -0.015347 | -0.014654 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.254482 | -0.007273 | -0.026972 | -0.029499 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.254482 | -0.004482 | -0.009850 | -0.008302 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.257971 | -0.007971 | -0.014823 | -0.014461 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.255930 | -0.005930 | -0.013970 | -0.013540 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | global_delay1 | 0.254381 | -0.007342 | -0.018121 | -0.016859 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.255750 | -0.007265 | -0.020528 | -0.022994 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.262367 | -0.012790 | -0.028419 | -0.026369 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.256798 | -0.007885 | -0.020174 | -0.019326 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.250115 | -0.009237 | -0.021409 | -0.020627 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.258725 | -0.010659 | -0.022169 | -0.023431 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.254491 | -0.004610 | -0.014444 | -0.012928 | 1.000000 | Failed hypothesis |
| risk | 0925 | 0 | HAR | 0.185252 | -0.049325 | -0.085945 | -0.097332 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.176547 | -0.018096 | -0.038730 | -0.041114 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.132757 | -0.017780 | -0.039160 | -0.044364 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.114465 | -0.017555 | -0.035692 | -0.040579 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.234664 | -0.061770 | -0.116340 | -0.124634 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.196679 | -0.012297 | -0.029873 | -0.032754 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.186249 | -0.032647 | -0.064107 | -0.072028 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.143794 | -0.024383 | -0.050855 | -0.058053 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.211322 | -0.025842 | -0.054205 | -0.046945 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.478345 | -0.067511 | -0.340461 | -0.319481 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | control | 0.362782 | -0.013811 | -0.035833 | -0.034204 | 1.000000 | Failed hypothesis |
| risk | 1230 | 60 | control | 0.232134 | -0.009999 | -0.021802 | -0.021940 | 1.000000 | Failed hypothesis |
| risk | 1400 | 0 | static | 0.284849 | -0.034907 | -0.061949 | -0.053468 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.318261 | -0.014019 | -0.041266 | -0.041198 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.280619 | -0.025325 | -0.087466 | -0.082212 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.187793 | -0.012279 | -0.058708 | -0.054919 | 1.000000 | Failed hypothesis |

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
