# NIFTY V35 — Volatility compression and persistence

Recent quiet trading does not imply an imminent breakout in this sample. Known-prefix 15-minute QV rate is divided by its shifted preceding-21 same-clock median. A ratio ≤0.75 is compressed; ≥1.5 is expanded; the rest is middle. These fixed descriptive states are available at issue time and are distinct from future T6/T7 outcomes. They are not selected using the future realized range.

| state | event | n_cases | n_dates | actual_frequency | HAR_brier | conditional_brier | mean_future_arithmetic_range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| compressed | expansion | 1184 | 146 | 0.094595 | 0.083713 | 0.085802 | 0.003273 |
| compressed | contraction | 1184 | 146 | 0.375000 | 0.222483 | 0.224528 | 0.003273 |
| expanded | expansion | 1216 | 143 | 0.351151 | 0.225447 | 0.213907 | 0.004513 |
| expanded | contraction | 1216 | 143 | 0.087171 | 0.105560 | 0.089099 | 0.004513 |
| middle | expansion | 1056 | 162 | 0.197917 | 0.146902 | 0.149716 | 0.003670 |
| middle | contraction | 1056 | 162 | 0.213068 | 0.172018 | 0.167060 | 0.003670 |

Compressed cases have **9.4595%** future expansion and **37.5000%** contraction; already expanded cases have **35.1151%** expansion and **8.7171%** contraction. Mean future arithmetic ranges are **0.3273%**, **0.4513%** and **0.3670%** for compressed, expanded and middle states respectively. These are overlapping clock/horizon cases across 146/143/162 distinct dates, not three disjoint date cohorts or causal effects.

The model uses time-normalized rates over 15/60 minutes, their ratio, Bollinger width, Donchian width, dwell within an ATR-scaled band, distance from extrema and opening-range/ATR. Prefix positive/negative variation and jump proxies are separately retained. There is no assumption that every statistical jump proxy identifies an actual economic jump.

Removing the compression block worsens expansion Brier from **0.150405** to **0.154324**, while removing context improves it to **0.149935**. Compression therefore contributes to this fitted historical expansion model, but H1 still fails the strongest-control, practical and uncertainty gates. In compressed cases the full conditional expansion Brier **0.085802** is slightly worse than HAR **0.083713**. State dependence is not an automatically reliable trading rule.

[clock-additions.csv.gz](../database/clock-additions.csv.gz) · [definitions.json](../database/definitions.json) · [compression-states.csv](../evidence/compression-states.csv) · [movement-source-summary.csv](../evidence/movement-source-summary.csv) · [future-prefix-poison.csv](../audit/future-prefix-poison.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
