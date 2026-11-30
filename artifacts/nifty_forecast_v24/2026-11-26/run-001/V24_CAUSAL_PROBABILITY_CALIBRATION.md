# V24 — Causal Probability Calibration

The registered simple causal controls do not explain most of V23’s monthly improvement. Intercept-only calibration changes monthly Brier from 0.223819 to 0.223708; the shape law reaches0.210496. This result is conditional on these fixed penalties and memories. It does not rule out every possible future calibration design.

At every origin the fit uses at most 126 already matured parent forecasts, minimum 30; otherwise the parent is retained. The model is logit(q)=logit(p)+a+b·logit(p)+z·γ. Fixed mean-loss L2 penalties are0.10 for a,0.50 for deviation b, and 1.0 for standardized conditional effects. Training-only medians/scales, four-standard-deviation clipping, all coefficients, bootstrap counts and eligibility dates are archived. There is no tuning sweep.

## Monthly controls

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| neutral_sign | 217 | 11 | 0.250000 | 0.024092 | 0.693147 | 0.474654 | 0.494349 | 0.500000 |
| expanding_frequency | 217 | 11 | 0.291293 | 0.025680 | 0.779654 | 0.437788 | 0.500000 | 0.293572 |
| rolling_frequency | 217 | 11 | 0.312338 | 0.026148 | 0.825930 | 0.281106 | 0.309405 | 0.292537 |
| beta_binomial_frequency | 217 | 11 | 0.301804 | 0.025812 | 0.801481 | 0.281106 | 0.309405 | 0.292537 |
| nonoverlap_beta_frequency | 217 | 11 | 0.265575 | 0.024717 | 0.724530 | 0.437788 | 0.500000 | 0.232312 |
| fixed_neutral_shrink | 217 | 11 | 0.222577 | 0.023171 | 0.638591 | 0.576037 | 0.615962 | 0.759965 |
| fixed_frequency_shrink | 217 | 11 | 0.230633 | 0.023454 | 0.655583 | 0.562212 | 0.601337 | 0.725410 |
| calibration_intercept | 217 | 11 | 0.223708 | 0.023086 | 0.644099 | 0.626728 | 0.645902 | 0.722304 |
| calibration_slope | 217 | 11 | 0.226043 | 0.023174 | 0.656361 | 0.626728 | 0.645902 | 0.722649 |
| conditional_calibration | 217 | 11 | 0.229959 | 0.023455 | 0.670120 | 0.599078 | 0.622476 | 0.711001 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.605351 | 0.709677 | 0.732485 | 0.790035 |

## Weekly controls

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 265 | 53 | 0.220248 | 0.010090 | 0.631442 | 0.641509 | 0.640564 | 0.701923 |
| neutral_sign | 265 | 53 | 0.250000 | 0.010415 | 0.693147 | 0.456604 | 0.466967 | 0.500000 |
| expanding_frequency | 265 | 53 | 0.252285 | 0.010514 | 0.697728 | 0.509434 | 0.496362 | 0.423857 |
| rolling_frequency | 265 | 53 | 0.255914 | 0.010694 | 0.705236 | 0.501887 | 0.489605 | 0.462924 |
| beta_binomial_frequency | 265 | 53 | 0.254422 | 0.010644 | 0.702139 | 0.501887 | 0.489605 | 0.462924 |
| nonoverlap_beta_frequency | 265 | 53 | 0.250420 | 0.010492 | 0.694010 | 0.520755 | 0.486804 | 0.434887 |
| fixed_neutral_shrink | 265 | 53 | 0.222867 | 0.010096 | 0.637472 | 0.641509 | 0.640564 | 0.701923 |
| fixed_frequency_shrink | 265 | 53 | 0.223321 | 0.010134 | 0.638513 | 0.641509 | 0.638773 | 0.697014 |
| calibration_intercept | 265 | 53 | 0.222262 | 0.010202 | 0.636548 | 0.664151 | 0.655463 | 0.676686 |
| calibration_slope | 265 | 53 | 0.222161 | 0.010202 | 0.636304 | 0.664151 | 0.656358 | 0.676686 |
| conditional_calibration | 265 | 53 | 0.221398 | 0.010168 | 0.634908 | 0.652830 | 0.648013 | 0.683790 |
| v23_shape | 265 | 53 | 0.226389 | 0.010250 | 0.645268 | 0.649057 | 0.649111 | 0.682606 |

Expanding/rolling historical sign frequencies, Beta(10,10), a disjoint-phase Beta control and fixed 20% shrinkages use matured2025+ market outcomes only. The unconditional historical frequency performs poorly in this changing sample. A whole-sample average probability correction appears only in hindsight-diagnostics.csv and cannot be issued.

The exact binned Brier decomposition saves reliability−resolution+uncertainty plus a within-bin variance/covariance remainder. Retaining that remainder avoids falsely presenting the usual three-term binned approximation as an exact identity for continuous probabilities. Small bin counts and overlap limit interpretation.

Evidence: [calibration-fit-parameters.csv.gz](calibration-fit-parameters.csv.gz) · [complete-calibration-fitted-states.json.gz](complete-calibration-fitted-states.json.gz) · [complete-calibration-state-verification.json](complete-calibration-state-verification.json) · [training-receipts.jsonl.gz](training-receipts.jsonl.gz) · [hindsight-diagnostics.csv](hindsight-diagnostics.csv).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
