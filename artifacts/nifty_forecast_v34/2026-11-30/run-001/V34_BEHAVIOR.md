# NIFTY V34 — Remaining-session and future-interval behavior

Range expansion/contraction probabilities are more useful than a new general directional class.

These labels overlap rather than forming a forced partition. A trend interval has |logreturn|/logrange≥0.65 and |arithmeticreturn|≥0.25%. Range-bound means |logreturn|/logrange≤0.25. Reversal means the first-half close move and second-half move have opposite signs, with first-half absolute arithmetic move≥0.25%. Expansion/narrow labels use a prior-only rolling range reference. All definitions apply to the genuinely future interval, including the separately specified remaining-to-official-close target; none is a current regime input.

Fixed date-weighted logistic (penalty 85,10IRLS steps) and depth 2 multioutput tree compare base versus the union of development-nominated return/risk sources. No hyperparameter or confirmation winner search is used. The classifications are secondary and do not inherit the 416-cell family ranks.

| event | model | actual | probability | brier | logloss |
| --- | --- | --- | --- | --- | --- |
| expansion | history | 0.216435 | 0.186299 | 0.172599 | 0.532853 |
| expansion | logit_base | 0.216435 | 0.209460 | 0.158886 | 0.492272 |
| expansion | logit_rich | 0.216435 | 0.211700 | 0.156405 | 0.487139 |
| expansion | tree_base | 0.216435 | 0.217257 | 0.170048 | 0.524203 |
| expansion | tree_rich | 0.216435 | 0.200938 | 0.164159 | 0.505990 |
| magnitude25 | history | 0.238426 | 0.202976 | 0.151822 | 0.468913 |
| magnitude25 | logit_base | 0.238426 | 0.210830 | 0.160178 | 0.488566 |
| magnitude25 | logit_rich | 0.238426 | 0.211154 | 0.160300 | 0.488993 |
| magnitude25 | tree_base | 0.238426 | 0.175858 | 0.160155 | 0.495254 |
| magnitude25 | tree_rich | 0.238426 | 0.166235 | 0.161386 | 0.498528 |
| magnitude50 | history | 0.087674 | 0.063987 | 0.067380 | 0.237738 |
| magnitude50 | logit_base | 0.087674 | 0.065906 | 0.076890 | 0.276672 |
| magnitude50 | logit_rich | 0.087674 | 0.066557 | 0.076503 | 0.274981 |
| magnitude50 | tree_base | 0.087674 | 0.049345 | 0.072340 | 0.246984 |
| magnitude50 | tree_rich | 0.087674 | 0.045952 | 0.072740 | 0.249182 |
| magnitude75 | history | 0.039931 | 0.024480 | 0.034945 | 0.149159 |
| magnitude75 | logit_base | 0.039931 | 0.026567 | 0.038093 | 0.163780 |
| magnitude75 | logit_rich | 0.039931 | 0.026646 | 0.038005 | 0.162657 |
| magnitude75 | tree_base | 0.039931 | 0.015591 | 0.036680 | 0.145057 |
| magnitude75 | tree_rich | 0.039931 | 0.014745 | 0.036891 | 0.145940 |
| narrow | history | 0.224248 | 0.254592 | 0.176180 | 0.537908 |
| narrow | logit_base | 0.224248 | 0.263588 | 0.161220 | 0.497501 |
| narrow | logit_rich | 0.224248 | 0.266928 | 0.162540 | 0.497680 |
| narrow | tree_base | 0.224248 | 0.237383 | 0.174124 | 0.533319 |
| narrow | tree_rich | 0.224248 | 0.251409 | 0.169024 | 0.517876 |
| range_bound | history | 0.263021 | 0.268079 | 0.194738 | 0.578363 |
| range_bound | logit_base | 0.263021 | 0.266448 | 0.194125 | 0.576888 |
| range_bound | logit_rich | 0.263021 | 0.269027 | 0.194151 | 0.576968 |
| range_bound | tree_base | 0.263021 | 0.257773 | 0.193688 | 0.575814 |
| range_bound | tree_rich | 0.263021 | 0.259931 | 0.193993 | 0.576616 |
| reversal | history | 0.068287 | 0.058706 | 0.059021 | 0.221499 |
| reversal | logit_base | 0.068287 | 0.063614 | 0.062087 | 0.236964 |
| reversal | logit_rich | 0.068287 | 0.064239 | 0.062017 | 0.236622 |
| reversal | tree_base | 0.068287 | 0.049243 | 0.060302 | 0.225183 |
| reversal | tree_rich | 0.068287 | 0.046064 | 0.060452 | 0.227093 |
| trend | history | 0.152488 | 0.131546 | 0.122896 | 0.402382 |
| trend | logit_base | 0.152488 | 0.137727 | 0.124656 | 0.408461 |
| trend | logit_rich | 0.152488 | 0.137523 | 0.124576 | 0.408333 |
| trend | tree_base | 0.152488 | 0.120283 | 0.124979 | 0.413150 |
| trend | tree_rich | 0.152488 | 0.114264 | 0.125477 | 0.414544 |

Expansion Brier improves 0.172599→0.158886 with base state→0.156405 with rich state. Base-versus-history improvement 0.013713 has 21 block interval [0.005454,0.023033] and 42 block [0.004187,0.024588]. Narrow-range Brier improves 0.176180→0.161220 with base state; richer inputs worsen it to 0.162540. Trend, reversal and large-move classifiers generally fail to beat the appropriate history control. These are secondary scale-mechanism leads, not qualified primary models.

![Behavior probabilities](figures/behavior-probabilities.png)

| event | n_dates | gain | early_gain | late_gain | low21 | high21 | low42 | high42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expansion | 216 | 0.002482 | 0.003915 | 0.000691 | 0.000241 | 0.004865 | 0.000554 | 0.004274 |
| magnitude25 | 216 | -0.000123 | 0.000617 | -0.001047 | -0.001622 | 0.001205 | -0.001510 | 0.001032 |
| magnitude50 | 216 | 0.000387 | 0.000790 | -0.000116 | -0.000101 | 0.000934 | -0.000041 | 0.000938 |
| magnitude75 | 216 | 0.000088 | 0.000182 | -0.000030 | -0.000013 | 0.000192 | -0.000015 | 0.000207 |
| narrow | 216 | -0.001320 | 0.005237 | -0.009516 | -0.010443 | 0.004401 | -0.009901 | 0.004169 |
| range_bound | 216 | -0.000026 | -0.000024 | -0.000028 | -0.000479 | 0.000411 | -0.000337 | 0.000264 |
| reversal | 216 | 0.000069 | 0.000265 | -0.000175 | -0.000119 | 0.000255 | -0.000136 | 0.000269 |
| trend | 216 | 0.000080 | 0.000281 | -0.000172 | -0.000541 | 0.000592 | -0.000445 | 0.000510 |

[All class scores](secondary/classifications.csv.gz) · [Paired date uncertainty](evidence/behavior-paired-uncertainty.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
