# NIFTY V35 — Future-risk timing and first passage

H4 tests timing with the **same original HAR expected total remaining cash QV**, rather than benefiting from a different risk total. Future bands are nonoverlapping 0–5, 5–15, 15–30, 30–60, 60–120 and 120–session-end minutes, truncated at the actual end; inactive bands have zero contribution. Their raw QV sums exactly to the future QV1 label.

| model | allocation_score | mean_absolute_share_error | n_dates |
| --- | --- | --- | --- |
| HAR | 0.040020 | 0.049819 | 216 |
| conditional | 0.040307 | 0.050120 | 216 |
| flat | 0.045442 | 0.053290 | 216 |
| recent5 | 0.050497 | 0.054843 | 216 |
| seasonal | 0.040463 | 0.049509 | 216 |
| volstate | 0.040128 | 0.049875 | 216 |

The conditional allocation score is **0.040306715** versus HAR **0.040019820**: gain **−0.000286895** versus required **+0.001**. The later gain is **−0.00134547**, two of four quarters are positive, both long-block intervals cross zero, adjusted rank 1. No qualified improvement in "when" is established. Seasonal/flat/recent-five/current-state allocations remain explicit controls.

Every allocation scenario preserves its cash endpoint, official endpoint, parent p(up), expected arithmetic endpoint return and **its own total cash QV**, not merely the expected total. Band innovation allocations respect a constant-drift feasibility floor; desired allocations are projected, with original unprojected HAR kept as a comparator. The archive records no fallback, no negative variance and maximum allocation variance error below 1e−10.

A dedicated secondary table measures actual band ranges and their own shifted past-21 same-clock/band/minutes medians. It includes both expansion and continued-contraction probabilities. This proper band target is separate from the explicitly labeled duration-scaled whole-range proxy retained in the earlier path diagnostic.

| model | band | expansion_brier | contraction_brier | range_crps | qlike | n_dates |
| --- | --- | --- | --- | --- | --- | --- |
| HAR_original | 0 | 0.144864 | 0.164260 | 0.000278 | 0.602027 | 216 |
| HAR_original | 1 | 0.142652 | 0.161349 | 0.000348 | 0.282468 | 216 |
| HAR_original | 2 | 0.138555 | 0.164178 | 0.000413 | 0.282148 | 216 |
| HAR_original | 3 | 0.146151 | 0.152899 | 0.000569 | 0.176982 | 216 |
| HAR_original | 4 | 0.148914 | 0.171261 | 0.000781 | 0.291662 | 216 |
| HAR_original | 5 | 0.157343 | 0.184033 | 0.001565 | 0.266641 | 216 |
| allocation_conditional | 0 | 0.178500 | 0.185894 | 0.000334 | 10.529604 | 216 |
| allocation_conditional | 1 | 0.140118 | 0.153907 | 0.000343 | 0.261717 | 216 |
| allocation_conditional | 2 | 0.136959 | 0.158148 | 0.000407 | 0.293897 | 216 |
| allocation_conditional | 3 | 0.148584 | 0.164011 | 0.000589 | 0.180678 | 216 |
| allocation_conditional | 4 | 0.153898 | 0.175202 | 0.000798 | 0.289320 | 216 |
| allocation_conditional | 5 | 0.160170 | 0.179642 | 0.001555 | 0.256009 | 216 |

First-passage probabilities use the first authentic future cash minute that touches either ±0.25%, ±0.5% or ±0.75% from the issue-time initial price. No-hit cases are right-censored at H+1; same-minute opposite-side touches remain unresolved rather than receiving an invented order. Censored mass plus all first-hit band masses equals one. Band and cumulative Brier tables preserve all event/date counts; 864 forecasts share 216 dates. They do not establish exact subminute move timing or an execution strategy.

![Fixed-budget timing comparison](../figures/timing-fixed-budget.png)

[timing-allocation.csv.gz](../scores/timing-allocation.csv.gz) · [nonoverlap-band-labels.csv.gz](../database/nonoverlap-band-labels.csv.gz) · [nonoverlap-band-range.csv.gz](../scores/nonoverlap-band-range.csv.gz) · [first-passage-summary.csv](../evidence/first-passage-summary.csv) · [first-passage-cumulative-summary.csv](../evidence/first-passage-cumulative-summary.csv) · [first-passage.csv.gz](../database/first-passage.csv.gz) · [band-receipt.json](../secondary/band-receipt.json) · [timing-path-coherence.csv.gz](../audit/timing-path-coherence.csv.gz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
