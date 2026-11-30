# NIFTY V32 — Systematic forecast error autopsy

## Executive Summary

Raw-IV monthly uncertainty is severely undercovered; Gaussian coverage is closer to nominal but its variance level is high on average. Neither fact alone identifies a unique source of error.

| parent | clock | horizon | mean_variance_error | median_variance_error | cover 50 | cover 60 | cover 80 | cover 90 | cover 95 | width 80 | interval 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | 5 | 0.002896702 | -0.002110892 | 0.456273764 | 0.593155894 | 0.806083650 | 0.889733840 | 0.935361217 | 0.126482050 | 0.176000932 |
| Gaussian_EGARCH | 1500 | 21 | 0.002875018 | -0.001956464 | 0.442396313 | 0.566820276 | 0.797235023 | 0.912442396 | 0.967741935 | 0.104657072 | 0.136250038 |
| raw_IV | 1500 | 5 | -0.000156527 | -0.005144958 | 0.467680608 | 0.585551331 | 0.813688213 | 0.916349810 | 0.977186312 | 0.119696306 | 0.159690200 |
| raw_IV | 1500 | 21 | -0.001013374 | -0.002960273 | 0.198156682 | 0.304147465 | 0.493087558 | 0.645161290 | 0.755760369 | 0.069145914 | 0.216049665 |
| raw_IV | 1815 | 5 | -0.000074742 | -0.005057367 | 0.467924528 | 0.584905660 | 0.815094340 | 0.916981132 | 0.977358491 | 0.119634875 | 0.159326928 |
| raw_IV | 1815 | 21 | -0.001013374 | -0.002960273 | 0.198156682 | 0.304147465 | 0.493087558 | 0.645161290 | 0.755760369 | 0.069145914 | 0.216049665 |
| refreshed_Gaussian | 1815 | 5 | 0.002753573 | -0.001768535 | 0.464150943 | 0.554716981 | 0.796226415 | 0.879245283 | 0.924528302 | 0.122241925 | 0.180697908 |
| refreshed_Gaussian | 1815 | 21 | 0.003075355 | -0.001593955 | 0.442396313 | 0.534562212 | 0.806451613 | 0.912442396 | 0.963133641 | 0.102060603 | 0.134162710 |

![Coverage](figures/coverage.png)

The full autopsy was saved before new fitting. [Cohort and past-known risk tertiles](autopsy/cohort-risk.csv), [up/down cases](autopsy/side-cases.csv.gz), [side cohorts](autopsy/side-cohorts.csv), [randomized PIT bins](autopsy/randomized-PIT-histograms.csv), [component/endpoint/horizon dependence](autopsy/dependence-cases.csv.gz). PIT=F(y−)+seeded U×[F(y)−F(y−)], with reproducible randomness. Zero semivariance masses are explicitly retained; no naive continuous-law KS or independent-binomial coverage claim is made. Risk bins use only earlier 2025 observations. Dependence cross-moment errors are diagnostics, not extra proper scores.

[Research index](README.md).
