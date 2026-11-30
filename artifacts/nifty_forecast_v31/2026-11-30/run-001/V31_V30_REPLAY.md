# NIFTY V31 — Exact V30 asymmetry replay

## Executive Summary

Original V30 asymmetric RV, upside/downside and endpoint CRPS replay to maximum absolute error 8.19 e-16; all 265 refreshed Gaussian path hashes match.

The replay uses original 1024-scenario supports, saved fitted amplitudes, sign-cell weights and clocks. It records parent/transformed means, positive probabilities, all four joint 5/21 sign cells, annualized total/up/down variance, endpoint skewness, ±2%/±5% tail probabilities and 5/50/95% quantiles. [Full per-origin properties](replay/asymmetry-properties.csv), [score checks](replay/score-checks.csv). V30 scales positive and negative daily increments differently, then restores joint sign masses; neither arithmetic means nor expected total variance are thereby fixed.

| parent | clock | quantity | mean_change | mean_abs_change | max_abs_change | min_change | max_change |
|---|---|---|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | cell 0 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1500 | cell 1 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1500 | cell 2 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1500 | cell 3 | 0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1500 | mean 5 | -0.000032516 | 0.000077496 | 0.000649697 | -0.000649697 | 0.000471860 |
| Gaussian_EGARCH | 1500 | variance 21 | -0.000066557 | 0.000139893 | 0.001091338 | -0.001091338 | 0.000805883 |
| Gaussian_EGARCH | 1500 | mean 21 | -0.000159325 | 0.000394107 | 0.002287524 | -0.002287524 | 0.002186738 |
| Gaussian_EGARCH | 1815 | cell 0 | 0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1815 | cell 1 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1815 | cell 2 | 0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1815 | cell 3 | 0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| Gaussian_EGARCH | 1815 | mean 5 | -0.000022857 | 0.000064900 | 0.000562882 | -0.000287107 | 0.000562882 |
| Gaussian_EGARCH | 1815 | variance 21 | -0.000038506 | 0.000108162 | 0.000823127 | -0.000587582 | 0.000823127 |
| Gaussian_EGARCH | 1815 | mean 21 | -0.000102520 | 0.000337377 | 0.002191396 | -0.001295019 | 0.002191396 |
| raw_IV | 1500 | cell 0 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1500 | cell 1 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1500 | cell 2 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1500 | cell 3 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1500 | mean 5 | -0.000031269 | 0.000075851 | 0.000564338 | -0.000564338 | 0.000373954 |
| raw_IV | 1500 | variance 21 | 0.000002088 | 0.000006737 | 0.000117652 | -0.000063661 | 0.000117652 |
| raw_IV | 1500 | mean 21 | -0.000208002 | 0.000416008 | 0.002495182 | -0.002312904 | 0.002495182 |
| raw_IV | 1815 | cell 0 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1815 | cell 1 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1815 | cell 2 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1815 | cell 3 | -0.000000000 | 0.000000000 | 0.000000000 | -0.000000000 | 0.000000000 |
| raw_IV | 1815 | mean 5 | -0.000020427 | 0.000061419 | 0.000537545 | -0.000537545 | 0.000432871 |
| raw_IV | 1815 | variance 21 | 0.000001166 | 0.000004953 | 0.000050121 | -0.000046599 | 0.000050121 |
| raw_IV | 1815 | mean 21 | -0.000138681 | 0.000346970 | 0.002676502 | -0.001997901 | 0.002676502 |

[Research index](README.md).
