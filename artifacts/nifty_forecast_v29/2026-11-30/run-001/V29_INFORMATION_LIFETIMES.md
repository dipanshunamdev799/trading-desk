# NIFTY V29 — Information lifetimes

## Executive Summary

No stable directional half-life can be estimated. Some gap gains against weak auxiliary controls survive individual block intervals, but they include already observed movement and do not establish a protected directional edge.

![Lifetime curves](figures/information-lifetimes.png)

The figure uses the same 217 origins across all plotted horizons. The table below retains each original horizon population; [matched-cohort metrics](comparison/lifetime-matched-cohort-metrics.csv) provide the composition control.

| horizon | kind | model | n | parent_mean | candidate_mean | gain | later_gain | low 21 | high 21 | positive_phase_fraction |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | cumulative | GIFT | 263 | 0.273495 | 0.268595 | 0.004900 | 0.005495 | -0.003620 | 0.012178 | 0.600000 |
| 5 | cumulative | IV | 263 | 0.273495 | 0.277440 | -0.003945 | 0.001103 | -0.012066 | 0.001932 | 0.000000 |
| 5 | cumulative | gap | 263 | 0.273495 | 0.260796 | 0.012699 | 0.017488 | 0.004864 | 0.020170 | 0.800000 |
| 5 | cumulative | prefix_risk | 263 | 0.273495 | 0.277481 | -0.003987 | -0.000211 | -0.013430 | 0.004372 | 0.400000 |
| 5 | cumulative | trend | 263 | 0.273495 | 0.271174 | 0.002321 | 0.008721 | -0.003837 | 0.008235 | 0.400000 |
| 5 | excluding_first | GIFT | 263 | 0.265530 | 0.267859 | -0.002329 | -0.002271 | -0.005285 | 0.000229 | 0.200000 |
| 5 | excluding_first | IV | 263 | 0.265530 | 0.268230 | -0.002699 | 0.001201 | -0.011881 | 0.004112 | 0.200000 |
| 5 | excluding_first | gap | 263 | 0.265530 | 0.264744 | 0.000787 | 0.001375 | -0.002192 | 0.003924 | 0.400000 |
| 5 | excluding_first | prefix_risk | 263 | 0.265530 | 0.267439 | -0.001908 | 0.004075 | -0.010893 | 0.007094 | 0.600000 |
| 5 | excluding_first | trend | 263 | 0.265530 | 0.267918 | -0.002388 | -0.003824 | -0.004963 | -0.000372 | 0.200000 |
| 21 | cumulative | GIFT | 217 | 0.356466 | 0.357417 | -0.000951 | 0.001802 | -0.005756 | 0.003261 | 0.476190 |
| 21 | cumulative | IV | 217 | 0.356466 | 0.351656 | 0.004809 | 0.002231 | -0.004659 | 0.015345 | 0.666667 |
| 21 | cumulative | gap | 217 | 0.356466 | 0.351914 | 0.004551 | 0.006564 | 0.001236 | 0.007706 | 0.523810 |
| 21 | cumulative | prefix_risk | 217 | 0.356466 | 0.362681 | -0.006215 | -0.005875 | -0.024444 | 0.013720 | 0.523810 |
| 21 | cumulative | trend | 217 | 0.356466 | 0.352751 | 0.003714 | 0.012728 | -0.002544 | 0.008999 | 0.523810 |
| 21 | excluding_first | GIFT | 217 | 0.344605 | 0.345567 | -0.000962 | -0.002216 | -0.003834 | 0.001633 | 0.523810 |
| 21 | excluding_first | IV | 217 | 0.344605 | 0.343350 | 0.001255 | 0.001255 | -0.008260 | 0.011384 | 0.666667 |
| 21 | excluding_first | gap | 217 | 0.344605 | 0.345203 | -0.000599 | -0.000147 | -0.002488 | 0.000899 | 0.428571 |
| 21 | excluding_first | prefix_risk | 217 | 0.344605 | 0.346483 | -0.001878 | -0.002638 | -0.025552 | 0.021508 | 0.476190 |
| 21 | excluding_first | trend | 217 | 0.344605 | 0.346912 | -0.002308 | -0.005133 | -0.005099 | 0.000086 | 0.380952 |

The signal curves cover 1/2/3/5/10/15/21 sessions, cumulative, excludingfirst and incremental bands 1,2,3,4–5,6–10,11–15,16–21. Auxiliary logit/frequency parents are weak, with weekly/monthly cumulative Brier about 0.273/0.356; beating them is not superiority to V23. Excluding today is essential: the observed gap is literally part of the original cumulative target. No fitted exponential decay constant or precise half-life is manufactured.

Direction and volatility are different targets. Auxiliary risk uses QLIKE(actualvariance/predictedmeanvariance); protected path QLIKE uses(actualRV/E[RV])². The functionals and populations must not be exchanged. [Complete curves](comparison/lifetime-metrics.csv), [all paired intervals/phases](comparison/lifetime-intervals.csv), [full casebook](lifetimes/cases.csv.gz), [99 primary5/21 lifetime refits](validation/lifetime-refit-nulls.csv). Shorter and many incremental curves remain exploratory beyond those primary nulls. Volume/VWAP lifetime is unavailable.

The large CSV string-parser defect was independently reproduced and corrected before final summaries; raw cases/fits were unchanged. [Engineering receipt](verification/csv-parser-defect.json).

[Research index](README.md).
