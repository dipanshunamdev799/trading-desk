# NIFTY V34 — Complete model comparison

Every bounded head, simple baseline, secondary control, failed experiment and null-selection result remains in the archive.

| target | model | brier | correct | qlike | crps | cover80 | cover90 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| return | MTF | 0.253864 | 0.501447 | — | 0.001425 | 0.778067 | 0.885995 |
| return | combination | 0.254358 | 0.504919 | — | 0.001428 | 0.776620 | 0.883970 |
| return | context | 0.254297 | 0.486400 | — | 0.001423 | 0.777199 | 0.887731 |
| return | control | 0.253299 | 0.491609 | — | 0.001423 | 0.775752 | 0.887731 |
| return | derivatives | 0.254116 | 0.493056 | — | 0.001425 | 0.775752 | 0.884259 |
| return | domestic | 0.253306 | 0.502315 | — | 0.001424 | 0.778646 | 0.887153 |
| return | gap_conditional | 0.251710 | 0.506076 | — | 0.001451 | 0.731771 | 0.834201 |
| return | global | 0.254863 | 0.489583 | — | 0.001431 | 0.777778 | 0.886863 |
| return | history | 0.251816 | 0.479745 | — | 0.001448 | 0.737269 | 0.839410 |
| return | memory_equal | 0.254483 | 0.493345 | — | 0.001427 | 0.776042 | 0.886574 |
| return | memory_exponential | 0.254150 | 0.503183 | — | 0.001426 | 0.777488 | 0.886285 |
| return | memory_linear | 0.254590 | 0.506076 | — | 0.001428 | 0.776620 | 0.884549 |
| return | memory_reliability | 0.254682 | 0.495370 | — | 0.001427 | 0.775752 | 0.885995 |
| return | memory_volnorm | 0.254757 | 0.492766 | — | 0.001427 | 0.775752 | 0.886285 |
| return | momentum | 0.260873 | 0.486400 | — | 0.001472 | 0.725116 | 0.829861 |
| return | neutral | 0.250000 | 0.504919 | — | 0.001443 | 0.741898 | 0.841725 |
| return | reversal | 0.256427 | 0.504340 | — | 0.001463 | 0.729456 | 0.840278 |
| return | structure | 0.253400 | 0.491898 | — | 0.001424 | 0.776910 | 0.885417 |
| return | surprise | 0.253700 | 0.503472 | — | 0.001423 | 0.774884 | 0.886285 |
| risk | ATR | — | — | 0.383236 | 3.37988e-06 | 0.820023 | 0.905961 |
| risk | HAR | — | — | 0.219028 | 2.64421e-06 | 0.806134 | 0.902199 |
| risk | IV | — | — | 0.384019 | 3.28437e-06 | 0.819734 | 0.914641 |
| risk | MTF | — | — | 0.232536 | 2.79384e-06 | 0.780382 | 0.880787 |
| risk | TOD | — | — | 0.439462 | 3.80371e-06 | 0.743634 | 0.862558 |
| risk | combination | — | — | 0.226667 | 2.75049e-06 | 0.774884 | 0.884549 |
| risk | context | — | — | 0.217710 | 2.71897e-06 | 0.790799 | 0.890336 |
| risk | control | — | — | 0.228305 | 2.75993e-06 | 0.786169 | 0.888021 |
| risk | derivatives | — | — | 0.221474 | 2.72151e-06 | 0.786169 | 0.886574 |
| risk | domestic | — | — | 0.228776 | 2.77308e-06 | 0.783565 | 0.886285 |
| risk | global | — | — | 0.232907 | 2.80516e-06 | 0.787326 | 0.884838 |
| risk | memory_equal | — | — | 0.229497 | 2.77453e-06 | 0.778067 | 0.879630 |
| risk | memory_exponential | — | — | 0.229476 | 2.77373e-06 | 0.780382 | 0.885706 |
| risk | memory_linear | — | — | 0.231540 | 2.77922e-06 | 0.775752 | 0.883970 |
| risk | memory_reliability | — | — | 0.229516 | 2.7731e-06 | 0.780382 | 0.879919 |
| risk | memory_volnorm | — | — | 0.229176 | 2.77099e-06 | 0.780671 | 0.881366 |
| risk | prefix_rate | — | — | 0.461865 | 0.000019 | 0.703125 | 0.793981 |
| risk | static | — | — | 0.229844 | 2.72336e-06 | 0.798900 | 0.895255 |
| risk | structure | — | — | 0.225652 | 2.73565e-06 | 0.783275 | 0.884838 |
| risk | surprise | — | — | 0.228612 | 2.76276e-06 | 0.779803 | 0.883970 |

Primary models are date-weighted nested ridge empirical laws and prequential HAR risk-offset laws. Fixed historical/conditional empirical laws, symmetric neutral laws, momentum/reversal, raw-price, HAR, static calibration, time-of-day, prefix-rate, ATR and mapped-IV competitors are retained. Secondary diversity uses fixed logistic and shallow trees, not a large neural network justified by minute-row counts. Extra structural/daily/strike classifiers do not inherit a primary p-value.

There are **1,846 scored new source/combination cells** across the primary and exploratory clock/horizon map; **416**are primary. The compact actual recipe inventory contains **832,652 explicit 160-atom laws**, plus **40,110 exact parent-fallback scored rows**. These are **872,762 actual primary/control score rows** and **270,666 simple-law rows**. There are **138,240 secondary classifier score rows**, **35,104 intraday strike rows**, **1,302 new daily-risk laws**, and **10,368 joint path laws**. Counts represent forecasts/support, not observed independent samples.

[Every per-cell comparison](evidence/complete-model-comparison.csv) · [Primary recipe inventory](evidence/primary-law-inventory.csv) · [Forecast law recipes](laws/) · [All cell gates](evidence/primary-and-secondary-cells.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
