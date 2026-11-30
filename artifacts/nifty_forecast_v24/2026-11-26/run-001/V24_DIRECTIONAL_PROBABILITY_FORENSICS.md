# V24 — Directional Probability Forensics

Monthly probability bias is substantial: the V21 parent averages0.579178 positive probability against an exposed realized rate0.437788. V23 shape replacement lowers the forecast average to 0.549138. It also changes dates differently. These are diagnostics of the existing law, not permission to use the full-sample rate in an earlier forecast.

| model | probability | positive rate | probability bias | probability sd | diagnostic intercept | diagnostic slope | auc | brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 0.579178 | 0.437788 | 0.141390 | 0.184978 | -0.721093 | 1.131528 | 0.759965 | 0.223819 |
| v23_shape | 0.549138 | 0.437788 | 0.111350 | 0.196618 | -0.674195 | 1.384771 | 0.790035 | 0.210496 |
| v23_sign_mass | 0.549138 | 0.437788 | 0.111350 | 0.196618 | -0.674195 | 1.384771 | 0.790035 | 0.210496 |
| calibration_intercept | 0.514916 | 0.437788 | 0.077128 | 0.189143 | -0.334391 | 0.844751 | 0.722304 | 0.223708 |
| calibration_slope | 0.522126 | 0.437788 | 0.084338 | 0.206301 | -0.346003 | 0.709210 | 0.722649 | 0.226043 |
| conditional_calibration | 0.529930 | 0.437788 | 0.092142 | 0.225283 | -0.351531 | 0.604531 | 0.711001 | 0.229959 |
| shape_rolling_median_idr | 0.555117 | 0.437788 | 0.117329 | 0.209858 | -0.670289 | 1.236817 | 0.779034 | 0.212337 |

Diagnostic intercept/slope are fitted to the whole displayed evaluation sample with a tiny fixed ridge and are never fed back into a forecast. Ranking treats probabilities equal to 12 decimal places as ties so summation order cannot create spurious AUC differences between mathematically identical sign laws.

## Exact attribution

| scope | n | parent p | corrected p | actual p | gain | average probability gain | date specific gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| combined | 217 | 0.579178 | 0.549138 | 0.437788 | 0.013323 | 0.007592 | 0.005731 |
| early | 141 | 0.547484 | 0.522586 | 0.453901 | 0.005046 | 0.004040 | 0.001006 |
| later | 76 | 0.637978 | 0.598399 | 0.407895 | 0.028678 | 0.016646 | 0.012031 |

For e=p−y and d=p_new−p, Brier improvement equals −2E[e]E[d]−E[d]²−2Cov(e,d)−Var(d). The first two terms are the average-shift contribution; the rest is the date-specific contribution. They are0.007592 and 0.005731, about 57% and 43% of 0.013323. This algebra uses realized outcomes for attribution and is not a causal forecast or proof of new information.

Full law forensics record arithmetic mean/variance, log mean/median/variance/skewness, sign/zero masses, conditional positive and negative magnitudes, interdecile width, expected lower/upper10% returns and semivariances for every recovered/new law. The identity E[R] = p_pos × E[R|R>0] + p_neg × E[R|R<0] is checked. Higher positive mass need not imply higher mean: conditional loss and gain magnitudes differ.

Evidence: [complete-law-shape-forensics.csv.gz](complete-law-shape-forensics.csv.gz) · [law-geometry-associations.csv.gz](law-geometry-associations.csv.gz) · [probability-correction-attribution.csv](probability-correction-attribution.csv) · [brier-reliability-resolution.csv](brier-reliability-resolution.csv) · [reliability-bins.csv.gz](reliability-bins.csv.gz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
