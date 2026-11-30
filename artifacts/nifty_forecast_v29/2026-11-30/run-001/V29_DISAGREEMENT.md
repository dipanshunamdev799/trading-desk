# NIFTY V29 — Disagreement and pooling

## Executive Summary

Consensus and family disagreement are replay controls, not a new discovery. Meaningfully different model families can share the same market data and errors.

| horizon | model | n | brier | crps | log_loss | correct | ECE 5 | cover 80 |
|---|---|---|---|---|---|---|---|---|
| 5 | chronological_pool | 263 | 0.237277 | 0.010324 | 0.666168 | 0.589354 | 0.082201 | 0.775665 |
| 5 | equal_family_pool | 263 | 0.236991 | 0.010313 | 0.665930 | 0.600760 | 0.077731 | 0.783270 |
| 5 | median_family_pool | 263 | 0.236403 | 0.010364 | 0.663992 | 0.589354 | 0.077673 | 0.768061 |
| 5 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.089264 | 0.764259 |
| 21 | chronological_pool | 217 | 0.245851 | 0.025411 | 0.684813 | 0.483871 | 0.080336 | 0.686636 |
| 21 | equal_family_pool | 217 | 0.250269 | 0.024953 | 0.693812 | 0.539171 | 0.086667 | 0.737327 |
| 21 | median_family_pool | 217 | 0.249224 | 0.024730 | 0.691469 | 0.516129 | 0.143072 | 0.737327 |
| 21 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.062212 | 0.700461 |

The four 08:55 families are V17 domestic clock_structural, V21 corporate anchor_asymmetry, V21 aggregate-positioning and V22 offshore direct_factor_only. Equal-law mixture, median-quantile law, fixed parent and chronological nonnegative constrained pooling are compared. No large adaptive ensemble is built. A fixed permutation of family names is mathematically invariant; the 99 temporal-block worlds separately test whether the correctly dated family outputs matter, refitting pool weights.

[Family probabilities/spread](disagreement/family-probabilities.csv), [conditional disagreement/error bins](comparison/conditional-reliability.csv), [future risk/absolute-return associations](comparison/disagreement-future-risk.csv), [pooling nulls](validation/pooling-refit-nulls.csv), [complete fitted weights](endpoints/fitted-states.json). The median pool is a valid marginal endpoint law, not a new multihorizon joint law. Direction/risk forecasts and 5/21 disagreement have different reference/target meanings; no cross-horizon vote is treated as an independent expert.

[Research index](README.md).
