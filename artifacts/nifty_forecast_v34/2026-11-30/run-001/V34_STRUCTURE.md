# NIFTY V34 — Support, resistance and breakout

No new primary candidate from this source family qualifies.

Features use prior-day extrema/close/pivot, rolling preceding 5-session extrema, completed 15/30 minute opening ranges and 5 minute swings confirmed by two subsequent complete candles. Break uses a prior 5 minute mark crossing; rejection uses a known 5 minute high above and the buffered mark below; near means within 0.1 prior daily ATR. The primary week fields are rolling 5 sessions, not a previous calendar week; a separately named completed-calendar-week control is supplied. Random historical levels and round 100-point distances control generic distance/risk effects. A secondary dwell/retest head measures the fraction of last 30 known minute closes within 0.1ATR (min 15 observed), and a retest at least 5 minutes after a known outward crossing; no future confirmation is used. A fitted level is not asserted to cause a turn.

| target | model | brier | correct | qlike | crps | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| return | structure | 0.253400 | 0.491898 | — | 0.001424 | 0.885417 |
| risk | structure | — | — | 0.225652 | 2.73565e-06 | 0.884838 |

Matched source-delay, randomization and simple controls:

| target | model | brier | correct | qlike | crps |
| --- | --- | --- | --- | --- | --- |
| return | calendar_week_structure | 0.253358 | 0.492766 | — | 0.001423 |
| return | structure_delay1 | 0.254097 | 0.481192 | — | 0.001423 |
| return | structure_distance_only | 0.253037 | 0.493634 | — | 0.001422 |
| return | structure_dwell_retest | 0.253408 | 0.491898 | — | 0.001423 |
| return | structure_past_random | 0.252895 | 0.500868 | — | 0.001423 |
| return | structure_random_levels | 0.254009 | 0.482350 | — | 0.001425 |
| risk | calendar_week_structure | — | — | 0.225682 | 2.73199e-06 |
| risk | structure_delay1 | — | — | 0.229134 | 2.75538e-06 |
| risk | structure_distance_only | — | — | 0.225138 | 2.73243e-06 |
| risk | structure_dwell_retest | — | — | 0.229616 | 2.75755e-06 |
| risk | structure_past_random | — | — | 0.228564 | 2.76052e-06 |
| risk | structure_random_levels | — | — | 0.226302 | 2.74578e-06 |

Registered cell results, including failures:

| target | clock | horizon | strongest_control | candidate_loss | gain | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| return | 0925 | 0 | neutral | 0.251427 | -0.001427 | -0.006731 | -0.007156 | 1.000000 | Failed hypothesis |
| return | 0925 | 15 | neutral | 0.249693 | 0.000307 | -0.003152 | -0.003212 | 1.000000 | Small uncertain improvement |
| return | 0925 | 30 | gap_conditional | 0.247571 | 0.000670 | -0.006005 | -0.005880 | 1.000000 | Small uncertain improvement |
| return | 0925 | 60 | history | 0.250324 | -0.000482 | -0.004149 | -0.003716 | 1.000000 | Failed hypothesis |
| return | 1020 | 0 | neutral | 0.256264 | -0.006264 | -0.013648 | -0.013141 | 1.000000 | Failed hypothesis |
| return | 1020 | 15 | momentum | 0.258591 | -0.011383 | -0.030036 | -0.032885 | 1.000000 | Failed hypothesis |
| return | 1020 | 30 | neutral | 0.254462 | -0.004462 | -0.009278 | -0.008696 | 1.000000 | Failed hypothesis |
| return | 1020 | 60 | neutral | 0.260189 | -0.010189 | -0.017151 | -0.016288 | 1.000000 | Failed hypothesis |
| return | 1230 | 0 | neutral | 0.253222 | -0.003222 | -0.010223 | -0.010315 | 1.000000 | Failed hypothesis |
| return | 1230 | 15 | reversal | 0.249808 | -0.001304 | -0.014314 | -0.014160 | 1.000000 | Failed hypothesis |
| return | 1230 | 30 | reversal | 0.250916 | -0.002432 | -0.014076 | -0.014160 | 1.000000 | Failed hypothesis |
| return | 1230 | 60 | momentum | 0.254995 | -0.005418 | -0.022747 | -0.020034 | 1.000000 | Failed hypothesis |
| return | 1400 | 0 | reversal | 0.255097 | -0.006184 | -0.017856 | -0.016593 | 1.000000 | Failed hypothesis |
| return | 1400 | 15 | reversal | 0.251712 | -0.010834 | -0.023048 | -0.022561 | 1.000000 | Failed hypothesis |
| return | 1400 | 30 | gap_conditional | 0.255620 | -0.007554 | -0.020355 | -0.021601 | 1.000000 | Failed hypothesis |
| return | 1400 | 60 | history | 0.254514 | -0.004632 | -0.014547 | -0.014416 | 1.000000 | Failed hypothesis |
| risk | 0925 | 0 | HAR | 0.178545 | -0.042617 | -0.075518 | -0.084300 | 1.000000 | Failed hypothesis |
| risk | 0925 | 15 | HAR | 0.170955 | -0.012505 | -0.032806 | -0.034954 | 1.000000 | Failed hypothesis |
| risk | 0925 | 30 | HAR | 0.128661 | -0.013683 | -0.037663 | -0.041771 | 1.000000 | Failed hypothesis |
| risk | 0925 | 60 | HAR | 0.112673 | -0.015763 | -0.036845 | -0.043102 | 1.000000 | Failed hypothesis |
| risk | 1020 | 0 | HAR | 0.229513 | -0.056619 | -0.111224 | -0.116965 | 1.000000 | Failed hypothesis |
| risk | 1020 | 15 | HAR | 0.190810 | -0.006428 | -0.023411 | -0.023684 | 1.000000 | Failed hypothesis |
| risk | 1020 | 30 | HAR | 0.180372 | -0.026770 | -0.059527 | -0.066054 | 1.000000 | Failed hypothesis |
| risk | 1020 | 60 | HAR | 0.135755 | -0.016345 | -0.040181 | -0.044753 | 1.000000 | Failed hypothesis |
| risk | 1230 | 0 | static | 0.207899 | -0.022419 | -0.060080 | -0.054168 | 1.000000 | Failed hypothesis |
| risk | 1230 | 15 | prefix_rate | 0.461642 | -0.050808 | -0.306307 | -0.278521 | 1.000000 | Failed hypothesis |
| risk | 1230 | 30 | structure_random_levels | 0.345940 | -0.002429 | -0.020661 | -0.019066 | 1.000000 | Failed hypothesis |
| risk | 1230 | 60 | calendar_week_structure | 0.218351 | -0.000552 | -0.010560 | -0.009718 | 1.000000 | Failed hypothesis |
| risk | 1400 | 0 | static | 0.285308 | -0.035366 | -0.081241 | -0.068076 | 1.000000 | Failed hypothesis |
| risk | 1400 | 15 | HAR | 0.307819 | -0.003577 | -0.034925 | -0.034909 | 1.000000 | Failed hypothesis |
| risk | 1400 | 30 | prefix_rate | 0.275082 | -0.019788 | -0.078014 | -0.075689 | 1.000000 | Failed hypothesis |
| risk | 1400 | 60 | prefix_rate | 0.181099 | -0.005585 | -0.050274 | -0.050009 | 1.000000 | Failed hypothesis |

[Complete source support](evidence/source-feature-support.csv) · [All primary and exploratory cells](evidence/primary-and-secondary-cells.csv) · [Source control fits](secondary/) · [Conditional summaries](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
