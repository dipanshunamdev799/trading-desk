# NIFTY V34 — Daily and intraday future risk

HAR remains the strong compact reference; additional features do not qualify as a replacement.

The primary intraday target is strictly future one-minute close-grid quadratic variation, normalized by deterministic duration/375. Its response is logvariance; empirical residual expectation correction gives Evariance for proper QLIKE. A new head predicts only the prequential HAR log-variance error, with at least 40 mature parent-error dates. Static residual calibration, historical time-of-day, current prefix variance rate, past ATR and past IV are explicit comparators. No observed prefix variance is credited as future risk.

| model | qlike | crps | cover80 | cover90 | width90 |
| --- | --- | --- | --- | --- | --- |
| ATR | 0.383236 | 3.37988e-06 | 0.820023 | 0.905961 | 0.000022 |
| HAR | 0.219028 | 2.64421e-06 | 0.806134 | 0.902199 | 0.000013 |
| IV | 0.384019 | 3.28437e-06 | 0.819734 | 0.914641 | 0.000020 |
| MTF | 0.232536 | 2.79384e-06 | 0.780382 | 0.880787 | 0.000014 |
| TOD | 0.439462 | 3.80371e-06 | 0.743634 | 0.862558 | 0.000016 |
| combination | 0.226667 | 2.75049e-06 | 0.774884 | 0.884549 | 0.000013 |
| context | 0.217710 | 2.71897e-06 | 0.790799 | 0.890336 | 0.000014 |
| control | 0.228305 | 2.75993e-06 | 0.786169 | 0.888021 | 0.000013 |
| derivatives | 0.221474 | 2.72151e-06 | 0.786169 | 0.886574 | 0.000013 |
| domestic | 0.228776 | 2.77308e-06 | 0.783565 | 0.886285 | 0.000013 |
| global | 0.232907 | 2.80516e-06 | 0.787326 | 0.884838 | 0.000013 |
| memory_equal | 0.229497 | 2.77453e-06 | 0.778067 | 0.879630 | 0.000013 |
| memory_exponential | 0.229476 | 2.77373e-06 | 0.780382 | 0.885706 | 0.000013 |
| memory_linear | 0.231540 | 2.77922e-06 | 0.775752 | 0.883970 | 0.000013 |
| memory_reliability | 0.229516 | 2.7731e-06 | 0.780382 | 0.879919 | 0.000013 |
| memory_volnorm | 0.229176 | 2.77099e-06 | 0.780671 | 0.881366 | 0.000013 |
| prefix_rate | 0.461865 | 0.000019 | 0.703125 | 0.793981 | 0.000093 |
| static | 0.229844 | 2.72336e-06 | 0.798900 | 0.895255 | 0.000012 |
| structure | 0.225652 | 2.73565e-06 | 0.783275 | 0.884838 | 0.000013 |
| surprise | 0.228612 | 2.76276e-06 | 0.779803 | 0.883970 | 0.000013 |

The selected risk combination (structure and volatility-normalized 7 session memory) has pooled QLIKE 0.226667, worse than HAR 0.219028. Context reaches 0.217710, a 0.001318 advantage versus HAR, below the 0.01 practical minimum; its strongest individual gains have 21/42 block lower bounds below zero. New premarket daily heads are separately measured on the original daily **RTH subsampledRV5** target:

| model | qlike | protected_HAR_qlike | crps | cover80 | cover90 |
| --- | --- | --- | --- | --- | --- |
| equal | 0.205474 | 0.178833 | 0.000015 | 0.783410 | 0.880184 |
| exponential | 0.201578 | 0.178833 | 0.000015 | 0.788018 | 0.880184 |
| linear | 0.207559 | 0.178833 | 0.000015 | 0.788018 | 0.880184 |
| reliability | 0.206394 | 0.178833 | 0.000015 | 0.783410 | 0.870968 |
| risk_price_GIFT_IV | 0.200569 | 0.178833 | 0.000015 | 0.797235 | 0.884793 |
| volnorm | 0.204309 | 0.178833 | 0.000015 | 0.783410 | 0.875576 |

The protected V33 daily HAR QLIKE 0.178833 beats every new daily head (0.200569–0.207559). V27's GIFT-informed total-QV0.265910 on 265 origins is a different outcome including its own overnight/closing decomposition; it must not be pooled with daily RTHRV5 or intraday QV1. The exact V27 reference remains in its own table.

Coherent future paths give the following strictly future functional scores:

| target | model | qlike | crps | mean_ae | cover80 | cover90 |
| --- | --- | --- | --- | --- | --- | --- |
| drawdown | HAR_paths | — | 0.000802 | 0.001098 | 0.825810 | 0.920718 |
| drawdown | historical_paths | — | 0.000893 | 0.001228 | 0.773438 | 0.879630 |
| drawdown | return_HAR_paths | — | 0.000811 | 0.001104 | 0.823206 | 0.916377 |
| range | HAR_paths | — | 0.000923 | 0.001201 | 0.853299 | 0.932581 |
| range | historical_paths | — | 0.001120 | 0.001492 | 0.750579 | 0.864583 |
| range | return_HAR_paths | — | 0.000922 | 0.001200 | 0.852720 | 0.931134 |
| risk | HAR_paths | 0.219560 | 2.8383e-06 | 3.47133e-06 | 0.895833 | 0.961227 |
| risk | historical_paths | 0.431349 | 3.82653e-06 | 4.90552e-06 | 0.745660 | 0.860822 |
| risk | return_HAR_paths | 0.219421 | 2.83818e-06 | 3.47144e-06 | 0.896412 | 0.961227 |
| rv5_offset | HAR_paths | 0.333262 | 3.14973e-06 | 4.07296e-06 | 0.870949 | 0.945312 |
| rv5_offset | historical_paths | 0.553867 | 4.04555e-06 | 5.26435e-06 | 0.754340 | 0.865451 |
| rv5_offset | return_HAR_paths | 0.332728 | 3.14906e-06 | 4.0734e-06 | 0.872685 | 0.944155 |
| upward | HAR_paths | — | 0.000835 | 0.001109 | 0.817998 | 0.907697 |
| upward | historical_paths | — | 0.000955 | 0.001281 | 0.752894 | 0.856771 |
| upward | return_HAR_paths | — | 0.000827 | 0.001106 | 0.819155 | 0.911169 |

Five-offset RV5 uses only future cash closes, rescales each available offset by H/(5 times its increment count), and excludes the official-close reconciliation. It is a sensitivity target, not a reproduction of V27 totalQV. Coherent HAR-path 80% risk coverage is 89.58% and 90% coverage 96.12%, so interval calibration remains imperfect despite better mean risk loss. These paths are not a qualified replacement. The path laws preserve endpoints/extrema, derive nonnegative realized risk from their own increments and keep the unobserved elapsed minute separate. All 10,368 laws and 1,327,104 scenario support atoms are reconstructable; they are not extra observations.

[Actual future-risk sensitivity](paths/actual-risk-sensitivity.csv) · [Joint recipes](paths/recipes.json) · [Coherence checks](paths/coherence.csv.gz) · [Daily-risk laws](secondary/daily-risk-laws.npz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
