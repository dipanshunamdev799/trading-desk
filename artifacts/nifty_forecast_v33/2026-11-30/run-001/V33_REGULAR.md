# NIFTY V33 — D2 regular-session direction

No qualified premarket prediction of the regular-session sign is established.

D2 is C/O−1. At 08:55,realized O is absent from every input; joint scenarios simulate O and C together. Premarket historical gap/GIFT can condition a regular-session law, but the realized same-day gap cannot.

| model | n | brier | log_loss | correct | balanced_accuracy | auc | base_positive_rate | crps | mae | rmse | cover80 | width80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| price | 217 | 0.249407 | 0.692095 | 0.525346 | 0.524172 | 0.537341 | 0.493088 | 0.003874 | 0.005329 | 0.007045 | 0.764977 | 0.016001 |
| neutral | 217 | 0.250000 | 0.693147 | 0.493088 | 0.500000 | 0.500000 | 0.493088 | 0.003875 | 0.005306 | 0.006962 | 0.732719 | 0.014425 |
| gap_conditional | 217 | 0.250091 | 0.693150 | 0.520737 | 0.518352 | 0.515973 | 0.493088 | 0.003873 | 0.005329 | 0.007026 | 0.769585 | 0.015915 |
| historical | 217 | 0.251042 | 0.695236 | 0.506912 | 0.500000 | 0.442184 | 0.493088 | 0.003894 | 0.005336 | 0.006990 | 0.732719 | 0.014400 |
| GARCH | 217 | 0.251198 | 0.695547 | 0.465438 | 0.461512 | 0.457519 | 0.493088 | 0.003853 | 0.005332 | 0.006989 | 0.774194 | 0.016774 |
| Gaussian_EGARCH | 217 | 0.251295 | 0.695741 | 0.474654 | 0.470858 | 0.450807 | 0.493088 | 0.003847 | 0.005332 | 0.006990 | 0.801843 | 0.017515 |
| Student_EGARCH | 217 | 0.251406 | 0.695965 | 0.470046 | 0.466185 | 0.457944 | 0.493088 | 0.003848 | 0.005332 | 0.006990 | 0.792627 | 0.016597 |
| Gaussian | 217 | 0.251469 | 0.696088 | 0.479263 | 0.475021 | 0.432795 | 0.493088 | 0.003881 | 0.005332 | 0.006990 | 0.751152 | 0.015611 |
| Student | 217 | 0.252033 | 0.697220 | 0.470046 | 0.465675 | 0.413551 | 0.493088 | 0.003892 | 0.005332 | 0.006990 | 0.728111 | 0.014296 |
| control | 217 | 0.252205 | 0.698386 | 0.511521 | 0.511427 | 0.534027 | 0.493088 | 0.003904 | 0.005358 | 0.007090 | 0.755760 | 0.015937 |
| equal_pool | 217 | 0.252923 | 0.699485 | 0.488479 | 0.488573 | 0.526338 | 0.493088 | 0.003916 | 0.005354 | 0.007117 | 0.751152 | 0.016595 |
| best_single | 217 | 0.255992 | 0.706301 | 0.497696 | 0.498173 | 0.508369 | 0.493088 | 0.003951 | 0.005409 | 0.007191 | 0.755760 | 0.016259 |
| selected_ridge | 217 | 0.257696 | 0.709627 | 0.520737 | 0.521155 | 0.515166 | 0.493088 | 0.003981 | 0.005471 | 0.007223 | 0.764977 | 0.016724 |
| reversal | 217 | 0.260120 | 0.715401 | 0.525346 | 0.525446 | 0.524342 | 0.493088 | 0.003998 | 0.005426 | 0.007248 | 0.737327 | 0.014406 |
| selected_tree | 217 | 0.262654 | 0.719505 | 0.502304 | 0.503229 | 0.483432 | 0.493088 | 0.003995 | 0.005552 | 0.007244 | 0.764977 | 0.016685 |
| momentum | 217 | 0.276419 | 0.755717 | 0.479263 | 0.479609 | 0.476211 | 0.493088 | 0.004136 | 0.005660 | 0.007363 | 0.718894 | 0.014405 |

The simple price model scores 52.53% accuracy with 0.249407 Brier on 217 days; neutral Brier is 0.250000. This small point difference does not satisfy the practical/uncertainty/strong-parent gates. A historical always-positive neutral classification has 49.31% accuracy because of the class balance; its balanced accuracy is 50%. There is no permission to interpret 52.53% as a tradable win rate.

After opening, observed gap/prefix may become legitimate inputs, but the target changes to the unknown buffered mark-to-close suffix in the remaining-session report. Reusing the known opening direction as a prediction of C/O would be incorrect.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
