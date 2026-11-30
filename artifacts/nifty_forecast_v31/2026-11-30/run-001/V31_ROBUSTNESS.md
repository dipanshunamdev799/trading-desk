# NIFTY V31 — Null worlds and robustness

## Executive Summary

The 99 conditional null worlds refit actual correction heads and repeat all registered primary choices. Qualification status: NO_CANDIDATE_QUALIFIES.

| hypothesis | model | parent | clock | horizon | gain | rank | worlds |
|---|---|---|---|---|---|---|---|
| H1 | mean_sign | Gaussian_EGARCH | 1500 | 21.000000000 | 0.002895577 | 0.140000000 | 99 |
| H2 | budget | Gaussian_EGARCH | 1500 | 21.000000000 | -0.000112432 | 0.920000000 | 99 |
| GLOBAL | — | — | — | — | 0.002895577 | 0.150000000 | 99 |

Each null uses a common circularly rotated date-block permutation, alternating block lengths 21/42. Protected paths, constraint directions and pre-evaluation normalization scales remain fixed; correction coefficients and training transforms are refitted with the original maturity sets. Fixed controls remain fixed; historical/rolling corrections are recalculated from null matured labels. Max-score selection includes all 4 eligible parent/clock cells×2 horizons×2 constraint versions, with no feature selection. Ranks are conditional on upstream model selection and do not remove cumulative historical exposure. H3 is gated on H1/H2 and cannot independently select a winner. [Per-world fitted coefficients, transforms, targets and predictions](nulls/fitted-states/) replay the same 99 worlds; archival recomputation creates no additional statistical evidence. An audit corrected H2 historical/rolling diagnostic comparator columns to use the actual mean-sign control; [primary null gains were unchanged](verification/null-control-comparator-repair.json), and initial diagnostic files are preserved.

All 1019 saved heads pass maturity checks;12 future-information poisons change predictions by zero; duplicate-feature checks pass. Independent CDF integration checks 149160 scalar scores over 29832 primary laws; maximum error 5.44 e-15. 100 independently recomputed energy scores have maximum error 4.88 e-15. Variance identity error 4.44 e-16; OHLC geometry violation 0. Nested 512/1024/2048 panels retain frozen heads. [Numerics](verification/independent-numerics.json), [constraints/timing](verification/timing-and-constraints.json), [convergence](verification/scenario-convergence.csv), [all null outcomes](validation/conditional-nulls.csv).

| hypothesis | parent | clock | horizon | model | gain | all_gates_pass | H3_transfer_pass | failed_gates | practical | aggregate | later | block 21 | block 42 | phases | strong | fixed | historical | rolling | energy | downside | endpoint | calibration | exact_constraints | null |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | Gaussian_EGARCH | 1500 | 5 | mean_sign | -0.000072 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, historical, rolling, null | False | False | False | False | False | False | False | False | False | False | True | True | True | True | True | False |
| H1 | Gaussian_EGARCH | 1500 | 21 | mean_sign | 0.002896 | False | False | practical, strong, fixed, null | False | True | True | True | True | True | False | False | True | True | True | True | True | True | True | False |
| H1 | raw_IV | 1500 | 5 | mean_sign | -0.000911 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, energy, null | False | False | False | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H1 | raw_IV | 1500 | 21 | mean_sign | -0.000958 | False | False | practical, aggregate, block 21, block 42, phases, strong, fixed, energy, null | False | False | True | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H1 | raw_IV | 1815 | 5 | mean_sign | -0.000843 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, energy, null | False | False | False | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H1 | raw_IV | 1815 | 21 | mean_sign | -0.000969 | False | False | practical, aggregate, block 21, block 42, phases, strong, fixed, energy, null | False | False | True | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H1 | refreshed_Gaussian | 1815 | 5 | mean_sign | -0.000102 | False | False | practical, aggregate, later, block 21, block 42, strong, fixed, historical, rolling, null | False | False | False | False | False | True | False | False | False | False | True | True | True | True | True | False |
| H1 | refreshed_Gaussian | 1815 | 21 | mean_sign | 0.002761 | False | False | practical, strong, fixed, null | False | True | True | True | True | True | False | False | True | True | True | True | True | True | True | False |
| H2 | Gaussian_EGARCH | 1500 | 5 | budget | -0.000695 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, historical, rolling, energy, null | False | False | False | False | False | False | False | False | False | False | False | True | True | True | True | False |
| H2 | Gaussian_EGARCH | 1500 | 21 | budget | -0.000112 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, historical, rolling, energy, null | False | False | False | False | False | False | False | False | False | False | False | True | True | True | True | False |
| H2 | raw_IV | 1500 | 5 | budget | -0.000978 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, energy, null | False | False | False | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H2 | raw_IV | 1500 | 21 | budget | -0.000416 | False | False | practical, aggregate, block 21, block 42, phases, strong, fixed, energy, null | False | False | True | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H2 | raw_IV | 1815 | 5 | budget | -0.000930 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, energy, null | False | False | False | False | False | False | False | False | True | True | False | True | True | True | True | False |
| H2 | raw_IV | 1815 | 21 | budget | -0.000452 | False | False | practical, aggregate, block 21, block 42, strong, fixed, energy, null | False | False | True | False | False | True | False | False | True | True | False | True | True | True | True | False |
| H2 | refreshed_Gaussian | 1815 | 5 | budget | -0.000553 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, historical, rolling, energy, null | False | False | False | False | False | False | False | False | False | False | False | True | True | True | True | False |
| H2 | refreshed_Gaussian | 1815 | 21 | budget | -0.000446 | False | False | practical, aggregate, later, block 21, block 42, phases, strong, fixed, historical, rolling, energy, null | False | False | False | False | False | False | False | False | False | False | False | True | True | True | True | False |

[Research index](README.md).
