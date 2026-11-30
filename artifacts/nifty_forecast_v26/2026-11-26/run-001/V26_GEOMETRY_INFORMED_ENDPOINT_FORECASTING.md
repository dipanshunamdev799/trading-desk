# V26 — Geometry Informed Endpoint Forecasting

## Executive Summary

Chronologically predicted geometry does not establish an endpoint improvement over the protected parents or the risk-only stack. Small favorable weekly point estimates remain visible: risk-only stacking has Brier 0.217366 versus parent 0.218097, but its 21/42-block family gain intervals[−0.007091,+0.008555]/[−0.005413,+0.006876] include zero. Monthly geometry stacks deteriorate. The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation, bootstrap or extra forecast row creates independent market evidence.

| horizon | model | brier | crps | auc | mae | rmse | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | stack_risk_only | 0.217366 | 0.010177 | 0.700999 | 0.014311 | 0.020330 | 0.815094 | 0.045234 |
| 5 | stack_geometry_magnitude | 0.217856 | 0.010073 | 0.705273 | 0.014151 | 0.019995 | 0.800000 | 0.044611 |
| 5 | V23_direction | 0.218097 | 0.010116 | 0.703540 | 0.014181 | 0.020064 | 0.822642 | 0.045790 |
| 5 | direct_sign_joint | 0.218097 | 0.010717 | 0.703540 | 0.014431 | 0.020081 | 0.818868 | 0.052661 |
| 5 | V24_distribution | 0.222114 | 0.010072 | 0.696754 | 0.014264 | 0.020008 | 0.803774 | 0.041841 |
| 5 | stack_geometry | 0.222578 | 0.010220 | 0.685984 | 0.014292 | 0.020355 | 0.815094 | 0.045697 |
| 5 | V25_direct75_VAR25 | 0.222953 | 0.010064 | 0.707496 | 0.014172 | 0.019741 | 0.833962 | 0.046195 |
| 21 | V23_sign | 0.210496 | 0.022751 | 0.790035 | 0.029107 | 0.042634 | 0.723502 | 0.071730 |
| 21 | V24_StudentGJR_sign_path | 0.210496 | 0.022693 | 0.790035 | 0.029027 | 0.042122 | 0.774194 | 0.088639 |
| 21 | direct_sign_joint | 0.210496 | 0.023359 | 0.790035 | 0.030818 | 0.043520 | 0.737327 | 0.087373 |
| 21 | V24_rolling | 0.212337 | 0.022705 | 0.779034 | 0.029059 | 0.042202 | 0.709677 | 0.071192 |
| 21 | stack_geometry_magnitude | 0.213156 | 0.022941 | 0.786799 | 0.029101 | 0.042622 | 0.737327 | 0.070645 |
| 21 | stack_geometry | 0.215965 | 0.023013 | 0.774072 | 0.029460 | 0.042971 | 0.700461 | 0.071056 |
| 21 | stack_risk_only | 0.217680 | 0.023021 | 0.740336 | 0.029567 | 0.043071 | 0.709677 | 0.072019 |


The second stage uses the saved geometry forecast made at each historical origin, not realized future efficiency, range, variance concentration or trend classes. Its first-stage inputs themselves use earlier fully matured donor windows and training-only transforms. Second-stage fits admit only the last 126 matured parent forecasts, require 34, and retain the identity parent during warm-up. Fixed Ridge 125, half-shrinkage, sign correction bounded±0.05 and log-width factor bounded[0.8,1.2] prevent a retrospective weight/penalty search. Sign and magnitude are separate arms; a width map around a nonzero parent median can also affect positive probability, so it is not described as a pure sign-invariant transformation.

The risk-only stack uses predicted RV/range/drawdown. Geometry adds predicted efficiency, normalized range, variance HHI and excursion imbalance. Weekly geometry-sign Brier 0.222578 is worse than parent;geometry-magnitude 0.217856 is a small favorable point but CRPS 0.010073 does not beat the V25 direct/VAR 0.010063532. Monthly geometry-sign 0.215965/0.023013 and geometry-magnitude 0.213156/0.022941 remain worse than the protected sign parent 0.210496/0.022751. Direct-sign path reweighting reproduces parent Brier by construction while worsening endpoint CRPS, weekly 0.010717/monthly 0.023359.

Endpoint-only stacks do not claim coherent new OHLC distributions. Their point gains are outside the four-armH10 geometry selector's null coverage; bounded V26 intervals do not remove accumulatedV1–V26 research exposure. The separate scheduled-structure track's monthly point gain is also retained, with its later-cohort reversal and wide intervals in report 12.

[Stack definitions and causal features](stack/contract.json) · [Complete stack laws](stack/laws.npz) · [All dated second-stage fits](stack/fitted-states.json) · [Increment beyond risk-only](analysis/stack-risk-incremental-intervals.csv) · [All endpoint family intervals](analysis/endpoint-family-intervals.csv.gz)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
