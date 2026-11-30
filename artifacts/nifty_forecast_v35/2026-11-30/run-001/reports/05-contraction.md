# NIFTY V35 — Future range contraction

H2 retains future log-range below 0.75 times the preceding-21 same-clock/horizon median. There are **775 contraction events /3,456 forecasts (22.4248%)**. Expansion and contraction are disjoint, but do not exhaust all outcomes.

| model | event_frequency | mean_probability | brier | logloss | auc | precision | recall | false_positive_frequency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HAR_static | 0.224248 | 0.274513 | 0.153472 | 0.483509 | 0.749003 | 0.530655 | 0.323871 | 0.064236 |
| conditional | 0.224248 | 0.283301 | 0.159318 | 0.496594 | 0.736104 | 0.497227 | 0.347097 | 0.078704 |
| direction | 0.224248 | 0.264644 | 0.151808 | 0.480798 | 0.749485 | 0.556962 | 0.283871 | 0.050637 |
| V34_logit_base | 0.224248 | 0.263588 | 0.161220 | 0.497501 | 0.732672 | 0.187500 | 0.003871 | 0.003762 |
| V34_logit_rich | 0.224248 | 0.266928 | 0.162540 | 0.497680 | 0.724969 | 0.297297 | 0.056774 | 0.030093 |
| V34_history | 0.224248 | 0.254592 | 0.176180 | 0.537908 | 0.485391 | 0.000000 | 0.000000 | 0.000000 |
| HAR_empirical | 0.224248 | 0.357099 | 0.165923 | 0.503353 | 0.763893 | 0.466819 | 0.526452 | 0.134838 |

The conditional model scores **0.159317605**, worse than static HAR probability calibration **0.153472453** and the bounded eight-feature price/state calibration **0.151807683**. The latter model's code name is `direction`, but its jointly fitted contraction output is a contraction forecast; its direction output remains a different target. The strongest-parent loss difference is **−0.007509923**, later-cohort gain is negative, none of four quarters is positive and adjusted rank is 1. H2 fails.

The raw HAR probability **0.165923384** underperforms the best calibrated controls even though it improves on V34 historical frequency **0.176180**. This is why volatility scaling, calibration and genuinely additional predictors are compared separately. The new conditional expansion/contraction probabilities have no sum-above-one violations on the confirmation population; a saved audit checks all selected actual event models.

[primary-final.csv](../evidence/primary-final.csv) · [event-disjointness.csv](../audit/event-disjointness.csv) · [event-calibration.csv](../evidence/event-calibration.csv) · [event-primary.csv.gz](../scores/event-primary.csv.gz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
