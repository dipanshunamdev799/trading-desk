# V24 — Multihorizon Probability Calibration

The six-horizon comparison does not support a universal shared calibration correction. In this fixed Student-t/GJR path panel, independent calibration improves the 5-session Brier point estimate but worsens1,10,15 and 21 sessions. Shared intercept and a regularized log-horizon effect also fail to provide a consistent improvement.

| horizon | model | n | disjoint n | brier | crps | log loss |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | independent_horizon | 217 | 217 | 0.253917 | 0.004903 | 0.701049 |
| 1 | regularized_horizon | 217 | 217 | 0.257227 | 0.004942 | 0.707936 |
| 1 | shared_intercept | 217 | 217 | 0.259448 | 0.004958 | 0.712563 |
| 1 | unchanged | 217 | 217 | 0.250747 | 0.004884 | 0.694642 |
| 3 | independent_horizon | 217 | 73 | 0.250098 | 0.008278 | 0.693398 |
| 3 | regularized_horizon | 217 | 73 | 0.253064 | 0.008324 | 0.699447 |
| 3 | shared_intercept | 217 | 73 | 0.253521 | 0.008333 | 0.700404 |
| 3 | unchanged | 217 | 73 | 0.251054 | 0.008280 | 0.695258 |
| 5 | independent_horizon | 217 | 44 | 0.248116 | 0.010298 | 0.689499 |
| 5 | regularized_horizon | 217 | 44 | 0.251129 | 0.010322 | 0.695555 |
| 5 | shared_intercept | 217 | 44 | 0.251113 | 0.010322 | 0.695522 |
| 5 | unchanged | 217 | 44 | 0.253258 | 0.010320 | 0.699670 |
| 10 | independent_horizon | 217 | 22 | 0.256268 | 0.015169 | 0.706551 |
| 10 | regularized_horizon | 217 | 22 | 0.258057 | 0.015208 | 0.709645 |
| 10 | shared_intercept | 217 | 22 | 0.257196 | 0.015183 | 0.707843 |
| 10 | unchanged | 217 | 22 | 0.254131 | 0.015036 | 0.701419 |
| 15 | independent_horizon | 217 | 15 | 0.258039 | 0.019637 | 0.709582 |
| 15 | regularized_horizon | 217 | 15 | 0.262982 | 0.019798 | 0.719594 |
| 15 | shared_intercept | 217 | 15 | 0.261802 | 0.019745 | 0.717099 |
| 15 | unchanged | 217 | 15 | 0.254623 | 0.019348 | 0.702407 |
| 21 | independent_horizon | 217 | 11 | 0.268351 | 0.025293 | 0.730253 |
| 21 | regularized_horizon | 217 | 11 | 0.268958 | 0.025376 | 0.731569 |
| 21 | shared_intercept | 217 | 11 | 0.266983 | 0.025310 | 0.727467 |
| 21 | unchanged | 217 | 11 | 0.255351 | 0.024817 | 0.703870 |

This is a secondary comparison on the same 217 original monthly origins. Its5-session row is not the original 265-origin weekly population. Outcomes are genuinely observed path prefixes of 1,3,5,10,15 and 21 sessions. A training label enters only after its own horizon matures; shorter labels can therefore be eligible before longer ones at the same date.

Shared fitting gives each training date total weight one, divided across its eligible horizons, preventing a date from being counted six times at full weight. Independent fits, shared intercept and the regularized log-horizon design use the same fixed penalties as the primary study. Complete joint training-pair indices, weights and parameter states are saved.

Independent marginal calibration does not identify a coherent joint law. These rows explicitly have joint_claim=false. The separate complete-path reweighting study induces all six marginals from one support and one weight vector; its prefix probabilities are saved as genuinely joint outputs.

Evidence: [multihorizon-calibration-cases.csv.gz](multihorizon-calibration-cases.csv.gz) · [multihorizon-complete-fitted-states.json.gz](multihorizon-complete-fitted-states.json.gz) · [multihorizon-paired-intervals.csv](multihorizon-paired-intervals.csv) · [coherent-joint-prefix-marginals.csv.gz](coherent-joint-prefix-marginals.csv.gz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
