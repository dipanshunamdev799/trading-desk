# NIFTY V34 — Domestic sector leadership

No new primary candidate from this source family qualifies.

Past 60-session beta, shifted one date, removes contemporaneous NIFTY return measured at precisely the sector bar end. Native BANK/FINANCE/IT/AUTO observations are generally 25 minute bars; their invented 5/15 minute leads are absent. Genuine 5 minute constituent observations provide basket breadth/momentum, with at least 14 authentic names and the historical basket freeze/ISIN policies. Daily METAL/NEXT50/mid/small and other index carryover are a separate control, not claimed to be current intraday quotes. Sensex, current metal/mid/small index bars and unavailable intraday 5 minute sector leadership are data limitations. Pooled domestic return Brier 0.253306 does not improve control 0.253299.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | domestic | 0.253306 | 0.502315 | — | 0.001424 | 0.887153 |
| risk | domestic | — | — | 0.228776 | 2.77308e-06 | 0.886285 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | domestic_delay1 | 0.253744 | 0.500000 | — | 0.001423 |
| return | domestic_past_random | 0.253666 | 0.491319 | — | 0.001423 |
| return | domestic_previous_daily | 0.253758 | 0.491609 | — | 0.001424 |
| return | domestic_raw_contemporary | 0.253488 | 0.498553 | — | 0.001424 |
| risk | domestic_delay1 | — | — | 0.231350 | 2.7646e-06 |
| risk | domestic_past_random | — | — | 0.228709 | 2.76003e-06 |
| risk | domestic_previous_daily | — | — | 0.239596 | 2.80572e-06 |
| risk | domestic_raw_contemporary | — | — | 0.231061 | 2.76519e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | neutral | 0.251987 | -0.001987 | -0.007372 | -0.007544 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | neutral | 0.250252 | -0.000252 | -0.003615 | -0.003683 | 1.000000 | Failed hypothesis |
| return | 0925 | 30 | gap_conditional | 0.248970 | -0.000729 | -0.008803 | -0.009036 | 1.000000 | Failed hypothesis |
| return | 0925 | 60 | history | 0.250257 | -0.000415 | -0.004295 | -0.003236 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.254532 | -0.004532 | -0.010843 | -0.010179 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.259546 | -0.012338 | -0.030113 | -0.033151 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.253592 | -0.003592 | -0.008057 | -0.007444 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.260496 | -0.010496 | -0.017294 | -0.016553 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.255299 | -0.005299 | -0.012921 | -0.012183 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | reversal | 0.254793 | -0.006289 | -0.021224 | -0.023156 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.255507 | -0.007022 | -0.021661 | -0.020929 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.256178 | -0.006601 | -0.023263 | -0.021604 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.254637 | -0.005723 | -0.018787 | -0.018463 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.249307 | -0.008428 | -0.023385 | -0.023142 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.249611 | -0.001546 | -0.012700 | -0.012524 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.247936 | 0.001945 | -0.009301 | -0.008891 | 1.000000 | Small uncertain improvement |
| risk | 0925 | 0 | HAR | 0.179599 | -0.043671 | -0.077397 | -0.085388 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.177540 | -0.019089 | -0.041454 | -0.044323 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.135245 | -0.020268 | -0.045053 | -0.049694 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.117866 | -0.020956 | -0.042293 | -0.048638 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.228066 | -0.055172 | -0.102290 | -0.107938 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.195539 | -0.011157 | -0.027142 | -0.029753 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.186410 | -0.032808 | -0.063663 | -0.070192 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.141491 | -0.022081 | -0.043117 | -0.047761 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.204023 | -0.018543 | -0.050031 | -0.041791 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.457973 | -0.047139 | -0.276572 | -0.254605 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | domestic_past_random | 0.347136 | 0.000188 | -0.006062 | -0.005873 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 60 | domestic_past_random | 0.221097 | 0.000175 | -0.004100 | -0.004206 | 1.000000 | Small uncertain improvement |
| risk | 1400 | 0 | static | 0.283540 | -0.033598 | -0.070390 | -0.058064 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.318834 | -0.014592 | -0.043315 | -0.047300 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.281750 | -0.026455 | -0.084838 | -0.083616 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.184314 | -0.008800 | -0.053007 | -0.051433 | 1.000000 | Failed hypothesis |

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
