# NIFTY V29 — Selective forecasting

## Executive Summary

The retained forecasts do not become consistently better as nominal coverage falls. Informational abstention is not qualified by these results.

![Actual coverage and retained quality](figures/selective-quality.png)

| horizon | clock | nominal_coverage | total | retained | actual_coverage | brier | crps | brier_gain_vs_all | low 21 | high 21 |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | 0.600000 | 263 | 208 | 0.790875 | 0.255265 | 0.010003 | -0.015038 | -0.027846 | -0.002022 |
| 5 | 0925 | 0.800000 | 263 | 245 | 0.931559 | 0.246056 | 0.010170 | -0.005829 | -0.011624 | -0.000341 |
| 5 | 0925 | 1.000000 | 263 | 263 | 1.000000 | 0.240227 | 0.010441 | 0.000000 | 0.000000 | 0.000000 |
| 5 | 1020 | 0.600000 | 263 | 218 | 0.828897 | 0.251524 | 0.010340 | -0.010027 | -0.020612 | -0.001079 |
| 5 | 1020 | 0.800000 | 263 | 249 | 0.946768 | 0.244073 | 0.010422 | -0.002575 | -0.006662 | 0.000592 |
| 5 | 1020 | 1.000000 | 263 | 263 | 1.000000 | 0.241497 | 0.010473 | 0.000000 | 0.000000 | 0.000000 |
| 5 | 1230 | 0.600000 | 263 | 242 | 0.920152 | 0.232729 | 0.010217 | -0.001441 | -0.005984 | 0.006136 |
| 5 | 1230 | 0.800000 | 263 | 262 | 0.996198 | 0.230743 | 0.010175 | 0.000545 | 0.000000 | 0.001804 |
| 5 | 1230 | 1.000000 | 263 | 263 | 1.000000 | 0.231289 | 0.010170 | 0.000000 | 0.000000 | 0.000000 |
| 5 | 1500 | 0.600000 | 263 | 237 | 0.901141 | 0.239422 | 0.010268 | -0.004663 | -0.009580 | 0.001788 |
| 5 | 1500 | 0.800000 | 263 | 260 | 0.988593 | 0.233759 | 0.010285 | 0.001000 | -0.001883 | 0.005228 |
| 5 | 1500 | 1.000000 | 263 | 263 | 1.000000 | 0.234759 | 0.010262 | 0.000000 | 0.000000 | 0.000000 |
| 5 | preauction_0855 | 0.600000 | 265 | 223 | 0.841509 | 0.246578 | 0.010045 | -0.008465 | -0.020237 | -0.000061 |
| 5 | preauction_0855 | 0.800000 | 265 | 256 | 0.966038 | 0.240556 | 0.010286 | -0.002443 | -0.007272 | 0.000507 |
| 5 | preauction_0855 | 1.000000 | 265 | 265 | 1.000000 | 0.238113 | 0.010309 | 0.000000 | 0.000000 | 0.000000 |
| 21 | 0925 | 0.600000 | 217 | 181 | 0.834101 | 0.284130 | 0.025719 | -0.008347 | -0.026518 | 0.002173 |
| 21 | 0925 | 0.800000 | 217 | 196 | 0.903226 | 0.282017 | 0.025960 | -0.006234 | -0.016943 | 0.000319 |
| 21 | 0925 | 1.000000 | 217 | 217 | 1.000000 | 0.275783 | 0.026183 | 0.000000 | 0.000000 | 0.000000 |
| 21 | 1020 | 0.600000 | 217 | 181 | 0.834101 | 0.294536 | 0.025872 | -0.012911 | -0.036619 | -0.001170 |
| 21 | 1020 | 0.800000 | 217 | 193 | 0.889401 | 0.287493 | 0.026172 | -0.005868 | -0.020124 | 0.002212 |
| 21 | 1020 | 1.000000 | 217 | 217 | 1.000000 | 0.281625 | 0.026105 | 0.000000 | 0.000000 | 0.000000 |
| 21 | 1230 | 0.600000 | 217 | 165 | 0.760369 | 0.291195 | 0.024004 | -0.021202 | -0.060423 | -0.001786 |
| 21 | 1230 | 0.800000 | 217 | 177 | 0.815668 | 0.287706 | 0.023813 | -0.017714 | -0.046894 | -0.001503 |
| 21 | 1230 | 1.000000 | 217 | 217 | 1.000000 | 0.269992 | 0.025573 | 0.000000 | 0.000000 | 0.000000 |
| 21 | 1500 | 0.600000 | 217 | 179 | 0.824885 | 0.289981 | 0.024472 | -0.019606 | -0.047071 | -0.003486 |
| 21 | 1500 | 0.800000 | 217 | 186 | 0.857143 | 0.284317 | 0.024733 | -0.013942 | -0.035492 | -0.000984 |
| 21 | 1500 | 1.000000 | 217 | 217 | 1.000000 | 0.270375 | 0.025639 | 0.000000 | 0.000000 | 0.000000 |
| 21 | preauction_0855 | 0.600000 | 217 | 163 | 0.751152 | 0.250000 | 0.029297 | 0.000000 | 0.000000 | 0.000000 |
| 21 | preauction_0855 | 0.800000 | 217 | 184 | 0.847926 | 0.250000 | 0.027540 | 0.000000 | 0.000000 | 0.000000 |
| 21 | preauction_0855 | 1.000000 | 217 | 217 | 1.000000 | 0.250000 | 0.025543 | 0.000000 | 0.000000 | 0.000000 |

Nominal coverage is not actual coverage. Thresholds come only from previous fully matured out-of-sample risk predictions; until 40 such predictions exist, the system retains all forecasts and flags warm-up. Drift can also change realized coverage. For example, weekly 09:25 nominal 60% retains 208/263=79.09% and worsens Brier 0.240227→0.255265. Monthly 12:30 nominal 60% retains 165/217=76.04% and worsens 0.269992→0.291195. Removing only a few difficult points at some 80% settings cannot be advertised as a general selective advantage.

Every 100/90/80/70/60% threshold, actual coverage, confidence-only comparator, earlier/later subset, calibration and distribution score is saved. Bootstrap intervals resample dates and recompute the retained/all ratio, rather than pretending retained cases are a random fixed sample. [All coverage results](comparison/selective-metrics.csv), [all retention decisions](selective/cases.csv.gz), [99 refit/threshold/reselection worlds](validation/selective-refit-nulls.csv). This is an informational diagnostic, never a trading/deployment gate.

[Research index](README.md).
