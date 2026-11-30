# V24 — Probability Estimation Uncertainty

Each eligible origin refits32 slope/intercept calibrators using circular blocks of max(5,h) training cases. Their predicted probabilities define a complete parameter-mixture law on the parent’s conditional sign supports. This separates estimation uncertainty in sign mass from the predictive return dispersion already present inside each law.

| horizon | active origins | mean parameter sd | maximum parameter sd | average uncertainty share |
| --- | --- | --- | --- | --- |
| 5 | 231 | 0.050880 | 0.098397 | 0.476339 |
| 21 | 167 | 0.060387 | 0.122726 | 0.465622 |

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| calibration_intercept | 217 | 11 | 0.223708 | 0.023086 | 0.644099 | 0.626728 | 0.645902 | 0.722304 |
| calibration_slope | 217 | 11 | 0.226043 | 0.023174 | 0.656361 | 0.626728 | 0.645902 | 0.722649 |
| parameter_averaged_probability | 217 | 11 | 0.227625 | 0.023225 | 0.659916 | 0.622120 | 0.641803 | 0.723512 |
| fixed_parameter_frequency_shrink | 217 | 11 | 0.230349 | 0.023389 | 0.656232 | 0.622120 | 0.642968 | 0.712381 |
| uncertainty_frequency_shrink | 217 | 11 | 0.240345 | 0.023752 | 0.674281 | 0.594470 | 0.624202 | 0.681665 |
| v23_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.790035 |

The uncertainty rule is fixed: mix the parameter-averaged sign mass with the causal Beta frequency at min(0.5,sd/(0.05+sd)). A fixed 25% share is a matched control. More estimated uncertainty is not interpreted as new directional information. In this sample the uncertainty rule often reaches its cap and does not establish an advantage.

Saved10,000+ bootstrap parameter states include exact training counts, coefficient vectors and original probabilities; the replay receipt reports the verified total. Bootstrap10–90% spread is uncertainty conditional on the inherited laws, training design and penalty, not a credible interval covering source revisions, all model choices or rare regime changes.

Numerical simulation sensitivity is studied separately by splitting the same 1024 saved paths into two 512-path halves while preserving the intended sign mass. The V23 independent1024/4096 two-seed comparisons are copied unchanged for a larger-budget reference. Neither exercise increases the number of market outcomes.

Evidence: [parameter-mixture-uncertainty.csv.gz](parameter-mixture-uncertainty.csv.gz) · [complete-calibration-state-verification.json](complete-calibration-state-verification.json) · [monte-carlo-sensitivity-summary.csv](monte-carlo-sensitivity-summary.csv) · [reproduced-v23-parameter-and-source-uncertainty-summary.csv](reproduced-v23-parameter-and-source-uncertainty-summary.csv) · [reproduced-v23-larger-simulation-path-summary.csv](reproduced-v23-larger-simulation-path-summary.csv).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
