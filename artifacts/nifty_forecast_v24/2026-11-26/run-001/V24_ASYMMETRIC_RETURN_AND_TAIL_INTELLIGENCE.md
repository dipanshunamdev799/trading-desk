# V24 — Asymmetric Return And Tail Intelligence

Tail and asymmetry comparisons retain distinct upside/downside event scores, lower/upper quantile losses, interval misses, expected lower/upper10% returns and downside/upside semivariance. Good positive-return probability does not guarantee a good downside tail, and a better CRPS alone does not guarantee symmetric coverage.

| model | tail down brier | tail up brier | interval80 | lower miss | upper miss | coverage80 | width80 | mae |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 0.124501 | 0.068095 | 0.172783 | 0.230415 | 0.055300 | 0.714286 | 0.071940 | 0.029737 |
| v23_shape | 0.123172 | 0.077664 | 0.171275 | 0.188940 | 0.105991 | 0.705069 | 0.071099 | 0.029248 |
| v23_sign_mass | 0.124167 | 0.068741 | 0.166529 | 0.221198 | 0.055300 | 0.723502 | 0.071730 | 0.029107 |
| shape_rolling_median_idr | 0.123422 | 0.073319 | 0.165176 | 0.188940 | 0.101382 | 0.709677 | 0.071192 | 0.029059 |
| shape_symmetric_median_idr | 0.125095 | 0.068857 | 0.173075 | 0.230415 | 0.055300 | 0.714286 | 0.071961 | 0.029749 |
| shape_gaussian_median_idr | 0.126375 | 0.067499 | 0.173084 | 0.230415 | 0.055300 | 0.714286 | 0.071962 | 0.029732 |
| shape_student_t_median_idr | 0.124922 | 0.068072 | 0.173084 | 0.230415 | 0.055300 | 0.714286 | 0.071962 | 0.029747 |
| minimum_distortion_sign_mean | 0.125883 | 0.067966 | 0.173780 | 0.239631 | 0.046083 | 0.714286 | 0.074285 | 0.029737 |

The primary tail events are below−2%/above+2% weekly and below−5%/above+5% monthly, with strict inequality matching the exact law scorer. Weighted expected shortfall integrates exactly10% of the support mass, taking a fractional boundary atom when necessary. It is a predictive tail mean, not a conditional estimate fitted to the evaluation losers.

Gaussian and Student controls are specified in log-return shape before the declared constraint map. Historical tails are finite because the observed sample is finite. No claim of calibrated unseen crash severity follows from good central performance. Original IV/GJR risk forecasts remain protected and are assessed separately from these endpoint distribution transformations.

All results have only 11 disjoint monthly windows. Endpoint-tail scores and path-touch scores refer to different events and are not treated as interchangeable. Changes in expected shortfall without independent rare-event evidence remain descriptive.

Evidence: [complete-law-shape-forensics.csv.gz](complete-law-shape-forensics.csv.gz) · [law-geometry-associations.csv.gz](law-geometry-associations.csv.gz) · [paired-family-intervals.csv.gz](paired-family-intervals.csv.gz) · [path-model-comparison.csv](path-model-comparison.csv).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
