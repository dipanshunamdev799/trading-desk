# NIFTY V29 — Conditional reliability

## Executive Summary

Added OOD, disagreement and recent-calibration inputs do not establish a stable reliable-error warning. Weekly aggregate error-prediction gains reverse in the later cohort; monthly intraday additions worsen Brier-error prediction.

| horizon | clock | n | parent_mean | candidate_mean | gain | later_gain | low 21 | high 21 | low 42 | high 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | 219 | 0.035173 | 0.033445 | 0.001727 | -0.004498 | -0.002709 | 0.006729 | -0.003720 | 0.007580 |
| 5 | 1020 | 219 | 0.035331 | 0.033040 | 0.002291 | -0.003281 | -0.002215 | 0.007106 | -0.002983 | 0.007842 |
| 5 | 1230 | 219 | 0.037388 | 0.034741 | 0.002646 | -0.001503 | -0.003008 | 0.007672 | -0.003355 | 0.008191 |
| 5 | 1500 | 219 | 0.037739 | 0.035204 | 0.002535 | -0.001050 | -0.002739 | 0.007377 | -0.003171 | 0.007769 |
| 5 | preauction_0855 | 221 | 0.027054 | 0.026440 | 0.000614 | -0.002391 | -0.002271 | 0.003337 | -0.002498 | 0.003702 |
| 21 | 0925 | 157 | 0.028672 | 0.038665 | -0.009993 | -0.017764 | -0.020484 | -0.002043 | -0.020658 | -0.001160 |
| 21 | 1020 | 157 | 0.046164 | 0.058367 | -0.012204 | -0.026632 | -0.031565 | 0.000585 | -0.031999 | 0.001141 |
| 21 | 1230 | 157 | 0.058442 | 0.067808 | -0.009366 | -0.022091 | -0.026324 | 0.002634 | -0.026473 | 0.003238 |
| 21 | 1500 | 157 | 0.046121 | 0.054686 | -0.008565 | -0.017719 | -0.023291 | 0.001550 | -0.023794 | 0.002066 |
| 21 | preauction_0855 | 157 | 0.002702 | 0.001878 | 0.000824 | -0.000828 | -0.000712 | 0.002771 | -0.000761 | 0.002978 |

The benchmark already contains p,p(1−p),interval width. The challenger adds training-standardized input unfamiliarity, family spread, clock spread and recent 20-matured calibration errors. It predicts future realizedBrier/CRPS losses; sounding confident is not counted as useful by definition.

Atp=.5, Brier is identically .25 for either outcome. Thus the 08:55 monthly parent’s Brier-error target is constant: a penalized regression’s apparent improvement cannot establish useful reliability when the exact algebraic control has zero error. [Simple error controls](reliability/simple-error-controls.csv), [control note](verification/reliability-control-note.json). OOD is a distance proxy, not a probability that a forecast is wrong.

[Chronological conditional bins](comparison/conditional-reliability.csv), [fixed-bin reliability diagrams](comparison/reliability-diagrams.csv), [calibration coefficients/ECE](comparison/endpoint-metrics.csv), [all error forecasts](reliability/cases.csv.gz), [99 error-model refits](validation/reliability-refit-nulls.csv). Conditional bins use training quantiles; retrospective reliability diagrams are labeled diagnostics. No trustworthy confidence scale is established.

[Research index](README.md).
