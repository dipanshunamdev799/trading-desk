# NIFTY V34 — Corrected F&O intelligence

No new primary candidate from this source family qualifies.

Only authentic prior-EOD next-live option expiry records become available next session 08:15. Expiry must be at least the forecast date. Current buffered-mark strike distance, DTE, OI/volume ratios, concentration and interactions are eligible; expired contract data are never relabeled current live information. Futures front-volume/OI-change variables remain their original lagged EOD context and are not asserted to be the current live futures contract. There is no authentic historical intraday option-chain, Greeks, dealer inventory or signed institutional-flow panel, so those hypotheses are data-limited. Prior-EOD information remains a valid, separate test. Pooled return Brier 0.254116 worsens the raw-price control; risk QLIKE 0.221474 trails HAR 0.219028.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | derivatives | 0.254116 | 0.493056 | — | 0.001425 | 0.884259 |
| risk | derivatives | — | — | 0.221474 | 2.72151e-06 | 0.886574 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | derivatives_delay1 | 0.254657 | 0.479456 | — | 0.001426 |
| return | derivatives_past_random | 0.254343 | 0.491898 | — | 0.001425 |
| risk | derivatives_delay1 | — | — | 0.224891 | 2.72006e-06 |
| risk | derivatives_past_random | — | — | 0.225793 | 2.74074e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | neutral | 0.252243 | -0.002243 | -0.008389 | -0.008592 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | neutral | 0.248683 | 0.001317 | -0.002532 | -0.002976 | 1.000000 | Small uncertain improvement |
| return | 0925 | 30 | gap_conditional | 0.248769 | -0.000528 | -0.008307 | -0.008568 | 1.000000 | Failed hypothesis |
| return | 0925 | 60 | history | 0.250131 | -0.000289 | -0.003670 | -0.003439 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.254311 | -0.004311 | -0.010083 | -0.009377 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.259872 | -0.012663 | -0.031819 | -0.034974 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.256498 | -0.006498 | -0.012462 | -0.013200 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.260878 | -0.010878 | -0.019253 | -0.018666 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.253818 | -0.003818 | -0.011977 | -0.012337 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | reversal | 0.251241 | -0.002738 | -0.018659 | -0.019909 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.254406 | -0.005922 | -0.019967 | -0.019928 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.257209 | -0.007631 | -0.025602 | -0.022668 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.256677 | -0.007764 | -0.021079 | -0.018444 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.250717 | -0.009839 | -0.024830 | -0.024047 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.256683 | -0.008617 | -0.022822 | -0.023435 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.253729 | -0.003847 | -0.014326 | -0.013451 | 1.000000 | Failed hypothesis |
| risk | 0925 | 0 | HAR | 0.168620 | -0.032692 | -0.057192 | -0.062021 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.168293 | -0.009842 | -0.026210 | -0.027527 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.127347 | -0.012370 | -0.030729 | -0.034703 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.110234 | -0.013324 | -0.029224 | -0.034284 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.212353 | -0.039459 | -0.069534 | -0.071063 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.189887 | -0.005506 | -0.020803 | -0.020372 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.177969 | -0.024367 | -0.044542 | -0.047784 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.132941 | -0.013530 | -0.027795 | -0.027045 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.200260 | -0.014780 | -0.044203 | -0.040027 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.453933 | -0.043099 | -0.270307 | -0.251667 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | derivatives_past_random | 0.342787 | 0.002372 | -0.007512 | -0.006783 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 60 | derivatives_past_random | 0.215285 | 0.002883 | -0.004737 | -0.003604 | 1.000000 | Small uncertain improvement |
| risk | 1400 | 0 | static | 0.276708 | -0.026766 | -0.059911 | -0.050578 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.315013 | -0.010771 | -0.031591 | -0.029001 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.273800 | -0.018506 | -0.067814 | -0.066477 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.178157 | -0.002643 | -0.042791 | -0.042978 | 1.000000 | Failed hypothesis |

New issue-to-end strike touch tests on 216 dates use actual next-live OI peaks, actual random chain strikes and round levels. Outward levels may be retested; these events are not represented as never-before-hit survival. Different level kinds have different distance and event-rate populations; their raw scores cannot be compared as if interchangeable.

| kind | model | brier | logloss | actual | probability |
| --- | --- | --- | --- | --- | --- |
| OI_peak | distance_HAR_IV | 0.027845 | 0.126096 | 0.029266 | 0.043618 |
| OI_peak | plus_correct_OI | 0.027709 | 0.124315 | 0.029266 | 0.042340 |
| chain_random | distance_HAR_IV | 0.009276 | 0.054529 | 0.009320 | 0.018122 |
| chain_random | plus_correct_OI | 0.009273 | 0.054457 | 0.009320 | 0.018065 |
| round_number | distance_HAR_IV | 0.101652 | 0.335492 | 0.138043 | 0.146395 |
| round_number | plus_correct_OI | 0.101677 | 0.335581 | 0.138043 | 0.146042 |

| event | model | control | n_dates | gain | early_gain | late_gain | ESS | low5 | high5 | low10 | high10 | low21 | high21 | low42 | high42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OI_peak | plus_correct_OI | distance_HAR_IV | 216 | 0.000136 | 0.000049 | 0.000244 | 212.647379 | 0.000011 | 0.000257 | 0.000036 | 0.000236 | 0.000040 | 0.000237 | 0.000045 | 0.000242 |
| chain_random | plus_correct_OI | distance_HAR_IV | 216 | 2.69289e-06 | 4.6385e-06 | 2.60888e-07 | 216.000000 | -9.68418e-07 | 6.68562e-06 | -5.00513e-07 | 5.97644e-06 | 1.06243e-07 | 5.66938e-06 | 6.62501e-08 | 5.73596e-06 |
| round_number | plus_correct_OI | distance_HAR_IV | 216 | -0.000025 | 0.000249 | -0.000368 | 177.596350 | -0.000567 | 0.000546 | -0.000603 | 0.000573 | -0.000559 | 0.000605 | -0.000579 | 0.000587 |

The OI-peak gain 0.000135638 is small despite positive unadjusted date-block intervals; it is below the primary directional 0.0025 threshold and was not run through a separately registered barrier-selection null family. It is a small secondary improvement, not a qualified candidate. V33 corrected daily 423-event gain 0.000672 is a different target/sample and remains preserved.

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
