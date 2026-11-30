# NIFTY V32 — Calibration nulls and falsification

## Executive Summary

Qualification status: NO_CANDIDATE_QUALIFIES. The 99 null worlds repeat fitting and the registered model/horizon/clock selection.

| hypothesis | selected_gain | rank | worlds |
|---|---|---|---|
| H1 | 0.000266120 | 0.110000000 | 99 |
| H2 | 0.001277290 | 0.010000000 | 99 |
| H3 | -0.001506605 | 0.990000000 | 99 |
| JOINT_H1 | 0.000056455 | 0.020000000 | 99 |
| JOINT_H2 | 0.000102046 | 0.010000000 | 99 |
| JOINT_H3 | -0.000014808 | 0.870000000 | 99 |
| GLOBAL_RV_BOTH_REPRESENTATIONS | 0.001277290 | 0.010000000 | 99 |

Feature-free calibrators use calibrated-parent outcome nulls, not meaningless feature-time permutations. Original randomized PIT ranks are mapped to empirical-uniform ranks, with seeded random tie-breaking at boundaries, shuffled in 21/42-session date blocks, then inverted through each parent law. Every frozen/monthly rule and conditional head is refitted. These are conditional calibrated-parent nulls: they preserve block rank dependence within panels, not a fully coherent generative daily market path across overlapping horizons. Strong-parent superiority is tested separately on matched actual outcomes. Upstream parents, source features and normalization remain fixed; cumulative research exposure is not erased. Joint RV null scores reuse the same saved fits through an exact weighted-CRPS quadratic kernel, adding no new worlds. Initial incomplete date-tie null checkpoints are preserved but excluded after the [tie-handling repair](verification/null-tie-handling-amendment.json).

Independent CDF checks reconstruct 115440 scores with maximum error 6.94 e-16; B2 marginal expected-variance error 2.78 e-17. Twelve future-information poisons change predictions by zero; duplicate-feature invariance, maturity and availability guards pass. [Numerical receipt](verification/numerics.json), [guards](verification/guards.json), [all primary null results](validation/nulls.csv), [joint null kernel](verification/joint-null-kernel.json), [all verdicts](validation/verdicts.csv).

[Research index](README.md).
