# NIFTY V35 — Future market behavior

Future trend, range-bound behavior and reversal retain the exact V34 definitions. Trend requires absolute endpoint log return/log-range ≥0.65 and absolute arithmetic return ≥0.25%. Range-bound means efficiency ≤0.25. Reversal means the path midpoint move and subsequent midpoint-to-end move have opposite signs, with midpoint absolute arithmetic displacement ≥0.25%; it does not require the final sign to oppose the first-half sign. The exact actual labels are asserted before comparison. These events overlap and are not an exclusive regime partition.

| event | model | brier | n_rows | n_dates |
| --- | --- | --- | --- | --- |
| range_bound | HAR_empirical_behavior | 0.195404 | 3456 | 216 |
| range_bound | V34_history | 0.194738 | 3456 | 216 |
| range_bound | V34_logit_base | 0.194125 | 3456 | 216 |
| range_bound | V34_logit_rich | 0.194151 | 3456 | 216 |
| range_bound | V34_tree_base | 0.193688 | 3456 | 216 |
| range_bound | V34_tree_rich | 0.193993 | 3456 | 216 |
| reversal | HAR_empirical_behavior | 0.058078 | 3456 | 216 |
| reversal | V34_history | 0.059021 | 3456 | 216 |
| reversal | V34_logit_base | 0.062087 | 3456 | 216 |
| reversal | V34_logit_rich | 0.062017 | 3456 | 216 |
| reversal | V34_tree_base | 0.060302 | 3456 | 216 |
| reversal | V34_tree_rich | 0.060452 | 3456 | 216 |
| trend | HAR_empirical_behavior | 0.121725 | 3456 | 216 |
| trend | V34_history | 0.122896 | 3456 | 216 |
| trend | V34_logit_base | 0.124656 | 3456 | 216 |
| trend | V34_logit_rich | 0.124576 | 3456 | 216 |
| trend | V34_tree_base | 0.124979 | 3456 | 216 |
| trend | V34_tree_rich | 0.125477 | 3456 | 216 |

HAR-derived behavior probabilities give trend Brier **0.121725**, better than history **0.122896** and rich logistic **0.124576**; reversal **0.058078**, better than history **0.059021** and rich logistic **0.062017**. For range-bound behavior HAR **0.195404** loses to the shallow base tree **0.193688**. Differences are small secondary comparisons with no new primary rank. Predicting that a large trend is possible does not identify its sign.

Opening-range diagnostics begin only once the first 15 cash minutes are actually available and the current buffered mark is already strictly outside that known high/low. The future endpoint must remain beyond the same boundary for continuation; failure is its complement. Known-prefix movement is used as a condition, never scored as a future success. The mean HAR Brier is **0.128556** for downside breaks (740 forecasts/100 dates) and **0.134185** for upside breaks (792 forecasts/95 dates). These are differently selected populations and cannot establish a directional advantage by comparison with each other. The exact future buffered-mark law includes the unreported minute separately.

[behavior.csv.gz](../scores/behavior.csv.gz) · [behavior-summary.csv](../evidence/behavior-summary.csv) · [opening-range-continuation.csv.gz](../scores/opening-range-continuation.csv.gz) · [opening-range-summary.csv](../evidence/opening-range-summary.csv) · [behavior-definitions.json](../secondary/behavior-definitions.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
