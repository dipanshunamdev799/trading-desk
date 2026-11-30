# NIFTY V32 — Parameter, state and donor uncertainty

## Executive Summary

These six-origin past-only diagnostics test a bounded uncertainty approximation; they are not calibrated posterior probabilities or extra primary candidates.

| horizon | model | n | rv_crps | cover 80 | width 80 | interval 80 | state_log_sd |
|---|---|---|---|---|---|---|---|
| 5 | combined | 6 | 0.022629056 | 0.833333333 | 0.125295171 | 0.143629208 | 0.071538214 |
| 5 | donor_only | 6 | 0.023343788 | 0.833333333 | 0.124325318 | 0.146400345 | 0.071538214 |
| 5 | fixed | 6 | 0.023343788 | 0.833333333 | 0.124325318 | 0.146400345 | 0.071538214 |
| 5 | parameter_only | 6 | 0.022633668 | 0.833333333 | 0.125922275 | 0.145401223 | 0.071538214 |
| 5 | state_only | 6 | 0.023349674 | 0.833333333 | 0.125053061 | 0.145488317 | 0.071538214 |
| 21 | combined | 6 | 0.016072113 | 0.833333333 | 0.094834413 | 0.100096083 | 0.071538214 |
| 21 | donor_only | 6 | 0.018182929 | 0.833333333 | 0.098824284 | 0.101117335 | 0.071538214 |
| 21 | fixed | 6 | 0.018182929 | 0.833333333 | 0.098824284 | 0.101117335 | 0.071538214 |
| 21 | parameter_only | 6 | 0.016008468 | 0.833333333 | 0.094534386 | 0.099457574 | 0.071538214 |
| 21 | state_only | 6 | 0.018245473 | 0.833333333 | 0.098459209 | 0.100399151 | 0.071538214 |

Six monthly origins were predeclared at indices 0/43/86/130/173/216. Three 42-session circular-block EGARCH refits per origin give 18 bounded parameter alternatives: mu±0.2, beta±0.015, alpha/leverage±0.04; latent log-state spread is capped 0.25. State-only, parameter-only and combined mixtures retain comparable innovations/donors. Donor-only changes are separate; in this simulator donors affect OHLC geometry rather than daily close innovations, so unchanged close-RV scores are an expected construction result. [All bootstrap parameters/training dates](uncertainty/bootstrap-fits.json), [all cases](uncertainty/cases.csv), [limits](uncertainty/definition.json). Parameter mixtures also change the distribution level and parameter center; they are not a pure mean-matched addition of uncertainty. Three refits and six dates cannot establish general reliability or a complete uncertainty decomposition.

[Research index](README.md).
