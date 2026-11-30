# V26 — Joint Market Path Distributions

## Executive Summary

Coherent complete-law construction prevents incompatible endpoint/risk claims, but does not itself create forecasting gains. V26 produced 7,230 original-horizon joint/endpoint laws across 15 fixed arms and 9,276 genuinely chronological first-stage geometry forecasts. The historical path models do not beat the strongest protected full-path references broadly. The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation, bootstrap or extra forecast row creates independent market evidence.

| horizon | model | range_crps | rv_mae | drawdown_crps | normalized_range_crps | efficiency_crps | joint_variogram |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | conservative_path_mixture | 0.006274 | 0.039966 | 0.006085 | 0.303328 | 0.166201 | 0.148548 |
| 5 | direct_sign_joint | 0.008265 | 0.051480 | 0.006398 | 0.299537 | 0.171852 | 0.174162 |
| 5 | geometry_tilt | 0.008249 | 0.051403 | 0.006923 | 0.298285 | 0.171599 | 0.184450 |
| 5 | historical_raw | 0.007656 | 0.049052 | 0.006432 | 0.297873 | 0.170195 | 0.152649 |
| 5 | independent_days | 0.008735 | 0.056303 | 0.007030 | 0.294944 | 0.167813 | 0.186977 |
| 5 | independent_scale_shape | 0.008400 | 0.051119 | 0.006885 | 0.298070 | 0.170967 | 0.185023 |
| 5 | temporally_shuffled | 0.008148 | 0.051501 | 0.006894 | 0.296402 | 0.170967 | 0.184982 |
| 5 | unconditional_joint | 0.008417 | 0.052995 | 0.007007 | 0.297873 | 0.170195 | 0.187019 |
| 5 | zero_gjr_control | 0.006212 | 0.040896 | 0.006038 | 0.307495 | 0.164969 | 0.146593 |
| 21 | conservative_path_mixture | 0.013950 | 0.035186 | 0.014048 | 0.240388 | 0.096649 | 0.149390 |
| 21 | direct_sign_joint | 0.018835 | 0.050771 | 0.016577 | 0.241820 | 0.097571 | 0.174145 |
| 21 | geometry_tilt | 0.017862 | 0.048921 | 0.015855 | 0.241452 | 0.099498 | 0.183061 |
| 21 | historical_raw | 0.016859 | 0.041868 | 0.014960 | 0.244440 | 0.100511 | 0.163756 |
| 21 | independent_days | 0.019381 | 0.050909 | 0.016733 | 0.238974 | 0.096421 | 0.178293 |
| 21 | independent_scale_shape | 0.017997 | 0.048969 | 0.015891 | 0.244474 | 0.100420 | 0.182976 |
| 21 | temporally_shuffled | 0.018379 | 0.049002 | 0.016273 | 0.247697 | 0.100420 | 0.190212 |
| 21 | unconditional_joint | 0.018206 | 0.049799 | 0.015990 | 0.244440 | 0.100511 | 0.185540 |
| 21 | zero_gjr_control | 0.014096 | 0.037332 | 0.014241 | 0.241617 | 0.096525 | 0.146567 |


Each conditional historical law retrieves at most 252 fully matured path starts, with at least 34 required. Six conditioning families, geometry tilting, independent scale/shape, fixed future scale, independent days and temporal shuffling retain exact specifications. Each sampled law has 1,024 common-random scenarios. The direct-sign law reweights the same complete support to the protected parent's positive probability when feasible; its matching Brier is inherited mechanically, not new direction discovery. The conservative mixture combines 75%zero-GJR and 25%geometry-tilt full paths, retaining 2,048 scenarios with their actual mixture weights. CRPS is computed from the mixed law, not averaged from component scores.

Complete OHLC supports are saved for unconditional joint, geometry tilt and independent scale/shape; every other support is reconstructible from dated donor indices, origin anchors, permutations, fits, seed and full-support hash. All endpoint, range, drawdown, volatility, efficiency and barrier outcomes of a joint claim use exactly that support and weights. H-specific historical retrievals are coherent within each horizon; separate 5/21 retrievals are not falsely claimed toshare one 21-session prefix. The V25 sequential controls retain their original shared-prefix construction.

The joint variogram score uses a fixed six-variable vector scaled by eligible origin risk. It is a proper but not strictly identifying dependence score; it is interpreted alongside marginal CRPS/calibration rather than as unique proof of the joint distribution. Future realized volatility is used only to normalize completed donor geometry and define outcome diagnostics. No recipient's future scale or actual future market-state path enters a forecast.

[Full-support contract](primary/contract.json) · [Every endpoint law](primary/laws.npz) · [Every path recipe](primary/path-recipes.json.gz) · [Chronological states](models/fitted-states.json.gz) · [Joint/path leaderboards](analysis/leaderboards/12-joint-market-paths.csv)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
