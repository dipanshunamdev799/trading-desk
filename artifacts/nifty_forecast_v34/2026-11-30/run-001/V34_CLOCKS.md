# NIFTY V34 — Forecast-clock leaderboard

A later daily nowcast can know more of the day without predicting the remaining unknown sign.

All 11 clocks and every horizon that fits inside the real session are retained. The four primary clocks were fixed before 2026 scoring; the remaining clocks are exploratory. Each comparison uses the same target definition and dates. Full-day direction after observing the gap/prefix is not equated with fixed future or remaining-session prediction.

| clock | model | brier | correct | crps | logloss |
| --- | --- | --- | --- | --- | --- |
| 0925 | combination | 0.248854 | 0.537037 | 0.003610 | 0.690989 |
| 0925 | control | 0.251833 | 0.495370 | 0.003609 | 0.696887 |
| 0940 | combination | 0.250941 | 0.513889 | 0.003397 | 0.695050 |
| 0940 | control | 0.250990 | 0.513889 | 0.003387 | 0.695106 |
| 1005 | combination | 0.247919 | 0.541667 | 0.003195 | 0.689087 |
| 1005 | control | 0.247548 | 0.523148 | 0.003190 | 0.688191 |
| 1020 | combination | 0.255474 | 0.490741 | 0.003094 | 0.704610 |
| 1020 | control | 0.255026 | 0.486111 | 0.003075 | 0.703275 |
| 1100 | combination | 0.251034 | 0.513889 | 0.003115 | 0.695420 |
| 1100 | control | 0.251033 | 0.504630 | 0.003120 | 0.695137 |
| 1130 | combination | 0.254068 | 0.490741 | 0.002916 | 0.701519 |
| 1130 | control | 0.251945 | 0.462963 | 0.002908 | 0.697016 |
| 1230 | combination | 0.255107 | 0.500000 | 0.002417 | 0.703708 |
| 1230 | control | 0.251765 | 0.486111 | 0.002391 | 0.696664 |
| 1330 | combination | 0.260914 | 0.462963 | 0.002166 | 0.715333 |
| 1330 | control | 0.251510 | 0.527778 | 0.002137 | 0.696170 |
| 1400 | combination | 0.256320 | 0.509259 | 0.001855 | 0.706190 |
| 1400 | control | 0.254442 | 0.481481 | 0.001838 | 0.702210 |
| 1430 | combination | 0.265054 | 0.449074 | 0.001538 | 0.723885 |
| 1430 | control | 0.260752 | 0.416667 | 0.001519 | 0.714941 |
| 1500 | combination | 0.264174 | 0.435185 | 0.001139 | 0.722341 |
| 1500 | control | 0.261086 | 0.439815 | 0.001131 | 0.715489 |

The original V33 at 15:00 full-day selected sign accuracy 94.91% was a nowcast containing its known prefix; the original buffered 14:59-to-official-close best-single result 56.48% had Brier 0.250286. V34 does not relabel that old 31 minute buffered target as a 30 minute strictly future target. The new buffered and elapsed-minute models are separately fitted:

| target | model | brier | correct | crps | logloss |
| --- | --- | --- | --- | --- | --- |
| buffered | buffered | 0.252652 | 0.489873 | 0.001436 | 0.698508 |
| next_reported_minute | next_reported_minute | 0.256098 | 0.509259 | 0.000176 | 0.706881 |

The elapsed minute is historical physical market movement awaiting the publication buffer. It is not an additional strictly future forecasting success. Special-session actual schedules (2025-10-21 and 2026-11-08) are retained separately; no ordinary morning candles are invented.

[Complete clock/horizon scores](evidence/all-clock-leaderboard.csv) · [Target geometry](database/cases.csv.gz) · [Minute support](database/minute-support.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
