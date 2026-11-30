# V24 — Threshold Probability Intelligence

Seven ordered exceedance probabilities are calibrated at fixed and risk-scaled thresholds. Each active event uses its own prior-only intercept correction when both outcome classes have at least 10 examples. Equal-weight decreasing PAVA repairs crossings. This makes one monotone CDF at the chosen cuts, not seven unrelated directional bets.

Weekly fixed cuts are−3%,−2%,−1%,0,+1%,+2%,+3%; monthly cuts are−10%,−5%,−3%,0,+3%,+5%,+10%. Scaled cuts are−1.5,−1,−0.5,0,0.5,1,1.5 times the original horizon IV/GJR scale, floored at 0.2%. Each training event uses its own origin’s threshold, not today’s threshold applied retrospectively.

| horizon | threshold number | n | mean threshold | parent brier | brier | mean probability | observed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 0 | 265 | -0.030000 | 0.041047 | 0.041047 | 0.939915 | 0.962264 |
| 5 | 1 | 265 | -0.020000 | 0.116314 | 0.120944 | 0.862224 | 0.860377 |
| 5 | 2 | 265 | -0.010000 | 0.172252 | 0.175946 | 0.724500 | 0.724528 |
| 5 | 3 | 265 | 0.000000 | 0.220248 | 0.222262 | 0.460700 | 0.441509 |
| 5 | 4 | 265 | 0.010000 | 0.166803 | 0.169408 | 0.262314 | 0.237736 |
| 5 | 5 | 265 | 0.020000 | 0.093640 | 0.095159 | 0.146749 | 0.124528 |
| 5 | 6 | 265 | 0.030000 | 0.068298 | 0.068642 | 0.076810 | 0.086792 |
| 21 | 0 | 217 | -0.100000 | 0.036140 | 0.036140 | 0.990016 | 0.963134 |
| 21 | 1 | 217 | -0.050000 | 0.124501 | 0.132495 | 0.910089 | 0.866359 |
| 21 | 2 | 217 | -0.030000 | 0.220356 | 0.221365 | 0.820004 | 0.709677 |
| 21 | 3 | 217 | 0.000000 | 0.223819 | 0.227356 | 0.519339 | 0.437788 |
| 21 | 4 | 217 | 0.030000 | 0.103254 | 0.102315 | 0.191019 | 0.152074 |
| 21 | 5 | 217 | 0.050000 | 0.068095 | 0.068095 | 0.078422 | 0.082949 |
| 21 | 6 | 217 | 0.100000 | 0.026837 | 0.026837 | 0.015293 | 0.027650 |

| model | brier | crps | log loss | mae | coverage80 | width80 | tail down brier | tail up brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 0.223819 | 0.023184 | 0.646636 | 0.029737 | 0.714286 | 0.071940 | 0.124501 | 0.068095 |
| threshold_fixed_1point_bins | 0.227356 | 0.024102 | 0.651695 | 0.029967 | 0.760369 | 0.091060 | 0.132495 | 0.068095 |
| threshold_fixed_4point_bins | 0.227356 | 0.023382 | 0.651695 | 0.029967 | 0.769585 | 0.088917 | 0.132495 | 0.068095 |
| threshold_scaled_1point_bins | 0.227356 | 0.023901 | 0.651695 | 0.030446 | 0.751152 | 0.098492 | 0.133901 | 0.070029 |
| threshold_scaled_4point_bins | 0.227356 | 0.023446 | 0.651695 | 0.030446 | 0.755760 | 0.093806 | 0.133333 | 0.068357 |

A threshold vector alone does not identify within-bin shape or tails. Both one-midpoint and four-midpoint finite bin constructions are retained. Outer bounds use the parent support, matured historical extrema and minimum spacing; no future evaluation extreme is used. These new atoms and bounded-tail assumptions are explicit. Both constructions match the same ordered threshold probabilities, but their quantiles and CRPS differ. The event calibration does not deliver a convincing full-law winner.

Evidence: [threshold-cases.csv.gz](threshold-cases.csv.gz) · [threshold-score-summary.csv](threshold-score-summary.csv) · [complete-calibration-fitted-states.json.gz](complete-calibration-fitted-states.json.gz) · [probability-laws.npz](probability-laws.npz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
