# NIFTY V34 — Daily direction accuracy decomposition

A6 makes 160 correct calls; A4 makes 156. Both are correct on 151 days; A6 alone is correct on 9 and A4 alone on 5.

The four net additional correct classifications are **1.8433 percentage points**. Relative to a 50% chance-accuracy benchmark, A4 retains **92.2330%** of A6's uplift; relative to the actually scored neutral always-up accuracy 109/217, it retains 47/51=**92.1569%**. A4 retains **94.0537%** of A6's Brier skill relative to 0.25. These are descriptive comparisons between specified recipes, not causal percentages of V33 accuracy attributable to GIFT.

| model | control | gain | accuracy_difference | early_gain | late_gain | low5 | high5 | low10 | high10 | low21 | high21 | low42 | high42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A6_exact_V33 | A4_gap_historical_RTH | 0.003657 | 0.018433 | 0.003448 | 0.003916 | -0.004599 | 0.012407 | -0.003816 | 0.010999 | -0.002718 | 0.011157 | -0.002451 | 0.010097 |
| A7_joint | A4_gap_historical_RTH | 0.002316 | 0.013825 | 0.002037 | 0.002661 | -0.004010 | 0.008623 | -0.002542 | 0.007719 | -0.002585 | 0.007079 | -0.001672 | 0.005677 |

The 32 factorial interventions change A7 opening sign, opening magnitude, RTH location, residual gap/RTH dependence and other-price inputs. Off-state choices are explicit and not unique; Shapley values sum to this defined A7 all-on versus all-off contrast. They do not decompose A6 causally. The negative RTH-location contribution and uncertain other-price contribution are retained.

| component | Brier_contribution | accuracy_contribution | low21 | high21 |
| --- | --- | --- | --- | --- |
| gap_regular_dependence | 0.003530 | 0.074501 | 0.000856 | 0.006272 |
| opening_magnitude | 0.006285 | 0.011905 | -0.000463 | 0.014453 |
| opening_sign | 0.051051 | 0.170123 | 0.030035 | 0.072659 |
| other_price | 0.000731 | 0.000768 | -0.002102 | 0.003453 |
| regular_location | -0.001207 | 0.009985 | -0.007522 | 0.004670 |

[Daily attribution counts](decomposition/attribution.json) · [All paired block intervals](decomposition/paired-evidence.csv) · [32interventions per date](decomposition/factorial.csv.gz) · [Per-date Shapley values](decomposition/Shapley.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
