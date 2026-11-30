# NIFTY V34 — Feature-family contribution and removal

The nominated richer return combination is worse in confirmation; more inputs do not establish complementary information.

Development nominated return groups **MTF and memory_linear**, and risk groups **structure and memory_volnorm**. These exact sets were frozen before 2026 primary scoring. The five memory schemes and each of the 12 source heads were fixed in advance; confirmation did not replace a losing nomination with a new winner.

| target | model | brier | qlike | crps |
| --- | --- | --- | --- | --- |
| return | MTF | 0.253864 | — | 0.001425 |
| return | combination | 0.254358 | — | 0.001428 |
| return | context | 0.254297 | — | 0.001423 |
| return | control | 0.253299 | — | 0.001423 |
| return | derivatives | 0.254116 | — | 0.001425 |
| return | domestic | 0.253306 | — | 0.001424 |
| return | global | 0.254863 | — | 0.001431 |
| return | memory_equal | 0.254483 | — | 0.001427 |
| return | memory_exponential | 0.254150 | — | 0.001426 |
| return | memory_linear | 0.254590 | — | 0.001428 |
| return | memory_reliability | 0.254682 | — | 0.001427 |
| return | memory_volnorm | 0.254757 | — | 0.001427 |
| return | structure | 0.253400 | — | 0.001424 |
| return | surprise | 0.253700 | — | 0.001423 |
| risk | HAR | — | 0.219028 | 2.64421e-06 |
| risk | MTF | — | 0.232536 | 2.79384e-06 |
| risk | combination | — | 0.226667 | 2.75049e-06 |
| risk | context | — | 0.217710 | 2.71897e-06 |
| risk | control | — | 0.228305 | 2.75993e-06 |
| risk | derivatives | — | 0.221474 | 2.72151e-06 |
| risk | domestic | — | 0.228776 | 2.77308e-06 |
| risk | global | — | 0.232907 | 2.80516e-06 |
| risk | memory_equal | — | 0.229497 | 2.77453e-06 |
| risk | memory_exponential | — | 0.229476 | 2.77373e-06 |
| risk | memory_linear | — | 0.231540 | 2.77922e-06 |
| risk | memory_reliability | — | 0.229516 | 2.7731e-06 |
| risk | memory_volnorm | — | 0.229176 | 2.77099e-06 |
| risk | structure | — | 0.225652 | 2.73565e-06 |
| risk | surprise | — | 0.228612 | 2.76276e-06 |

Every primary source is checked against its relevant strong comparator: MTF/raw returns and delayed/random indicators; structure/distance-only, random levels and proper calendar-week levels; domestic/raw contemporaneous sectors and daily carryover plus delay/random lead; OI/price-IV-HAR-distance plus delayed/random OI; memory/1,5,21 sessions; combination/source removal. The strongest eligible control in the per-cell gate is selected conservatively from these controls after scoring, so the candidate must beat all relevant simple alternatives in point loss. The null rank still refers to the fixed registered raw-price parent; the extra gate cannot create a candidate success.

| target | model | brier | qlike | crps |
| --- | --- | --- | --- | --- |
| return | return_remove_MTF | 0.254590 | — | 0.001428 |
| return | return_remove_memory_linear | 0.253864 | — | 0.001425 |
| risk | risk_remove_memory_volnorm | — | 0.225652 | 2.73565e-06 |
| risk | risk_remove_structure | — | 0.229176 | 2.77099e-06 |

[Development screen](models/development-development.csv) · [Frozen candidate registration](candidate-registration.json) · [All source-control scores](secondary/controls.csv.gz) · [Conditional mechanisms](evidence/conditional-source-results.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
