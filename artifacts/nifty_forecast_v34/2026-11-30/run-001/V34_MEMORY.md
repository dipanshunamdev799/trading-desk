# NIFTY V34 — Seven-session market memory

No new primary candidate from this source family qualifies.

Eight memory series cover gap forecast error, GIFT/cash basis change, RTH return, close location, logRV5, positive/negative semivariance ratio, FII futures change and completed US return. Five weights are fixed: equal, linear 1..7, exponential 0.5 per extra lag, inverse preceding 21-sessionSD and inverse preceding 21-session absolute persistence-forecast error. Gap-error reliability uses the original opening forecast error. Every source and normalizer precedes the decision, and 1/5/21 session controls use the same raw source series. No averaging across incompatible futures expiry aliases occurs. All five seven-session return heads worsen pooled control Brier; the development-selected linear scheme is 0.254590. V33’s strict 171-date GIFT-only risk gains still lose to matched HAR 0.263601; they are not revived as directional discoveries.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | memory_linear | 0.254590 | 0.506076 | — | 0.001428 | 0.884549 |
| risk | memory_linear | — | — | 0.231540 | 2.77922e-06 | 0.883970 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | memory_window1 | 0.253540 | 0.495370 | — | 0.001424 |
| return | memory_window21 | 0.255068 | 0.500289 | — | 0.001429 |
| return | memory_window5 | 0.253433 | 0.495370 | — | 0.001425 |
| risk | memory_window1 | — | — | 0.226011 | 2.76037e-06 |
| risk | memory_window21 | — | — | 0.223065 | 2.77051e-06 |
| risk | memory_window5 | — | — | 0.232914 | 2.79091e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | memory_window21 | 0.250387 | -0.000946 | -0.006528 | -0.007371 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | memory_window1 | 0.250031 | -0.000087 | -0.003989 | -0.004790 | 1.000000 | Failed hypothesis |
| return | 0925 | 30 | gap_conditional | 0.251132 | -0.002892 | -0.010067 | -0.010850 | 1.000000 | Failed hypothesis |
| return | 0925 | 60 | history | 0.253077 | -0.003235 | -0.007733 | -0.008460 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.254496 | -0.004496 | -0.012917 | -0.011670 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.257322 | -0.010113 | -0.028358 | -0.031372 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.254810 | -0.004810 | -0.009967 | -0.009285 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.261375 | -0.011375 | -0.021669 | -0.019513 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.254996 | -0.004996 | -0.014782 | -0.012740 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | memory_window5 | 0.253489 | -0.005119 | -0.009523 | -0.009984 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.254708 | -0.006224 | -0.020747 | -0.019435 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.257999 | -0.008422 | -0.031384 | -0.030066 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.257251 | -0.008337 | -0.023712 | -0.019757 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.251990 | -0.011112 | -0.025353 | -0.026602 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.255537 | -0.007472 | -0.018244 | -0.019381 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.254846 | -0.004965 | -0.016301 | -0.014359 | 1.000000 | Failed hypothesis |
| risk | 0925 | 0 | HAR | 0.182732 | -0.046804 | -0.080972 | -0.087612 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.179675 | -0.021224 | -0.045207 | -0.048227 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.136361 | -0.021384 | -0.046946 | -0.053051 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.118996 | -0.022086 | -0.044211 | -0.050026 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.228041 | -0.055147 | -0.097152 | -0.103946 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.200243 | -0.015861 | -0.035415 | -0.035101 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.193020 | -0.039418 | -0.070242 | -0.076549 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.146435 | -0.027025 | -0.049220 | -0.052891 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.208821 | -0.023341 | -0.053218 | -0.045421 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.463046 | -0.052212 | -0.288866 | -0.271350 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | memory_window1 | 0.349340 | -0.011693 | -0.037272 | -0.035271 | 1.000000 | Failed hypothesis |
| risk | 1230 | 60 | memory_window1 | 0.224606 | -0.009357 | -0.024787 | -0.024093 | 1.000000 | Failed hypothesis |
| risk | 1400 | 0 | static | 0.285669 | -0.035727 | -0.066549 | -0.055199 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.320182 | -0.015940 | -0.041098 | -0.038938 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.281683 | -0.026389 | -0.085556 | -0.081600 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.185797 | -0.010282 | -0.054511 | -0.052545 | 1.000000 | Failed hypothesis |

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
