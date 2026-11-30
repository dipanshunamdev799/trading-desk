# NIFTY V29 — Nulls and falsification

## Executive Summary

All conditional families have 99 worlds, and all consequential forecast arithmetic, timing and immutable-source checks are retained. These controls do not create an untouched market sample.

| hypothesis | selected_horizon | selected_clock | selected_model | selected_kind | observed_standardized_gain | null_mean_selected_gain | worlds | rank_fraction |
|---|---|---|---|---|---|---|---|---|
| H01 | 5.000000 | 1230 | clock_update | — | 3.733585 | 0.646359 | 99 | 0.020000 |
| H04 | 21.000000 | 1230 | clock_update | — | 5.816428 | 1.837971 | 99 | 0.010000 |
| H05 | 21.000000 | preauction_0855 | conditional_error | — | 6.100521 | 1.430719 | 99 | 0.030000 |
| H06 | 21.000000 | preauction_0855 | chronological_pool | — | 2.074688 | -0.673446 | 99 | 0.280000 |
| H07 | 5.000000 | 1500 | conditional_error | — | 0.500208 | 8.372930 | 99 | 0.900000 |
| H08 | 5.000000 | 1500 | prefix_bridge | — | 5.653328 | -0.680261 | 99 | 0.010000 |
| H02 | 1.000000 | 1230 | gap | next_overnight | 0.140665 | 0.163044 | 99 | 0.500000 |
| H03_direction | 5.000000 | 1020 | gap | cumulative | 6.349617 | 10.906202 | 99 | 0.570000 |
| H03_risk | 21.000000 | 1020 | prefix_risk | cumulative | 3.246481 | 2.825299 | 99 | 0.360000 |
| GLOBAL_CONDITIONAL_MAX | — | — | — | — | 6.349617 | 13.803429 | 99 | 0.830000 |

Small conditional ranks do not overrule the other gates. H01’s 0.02 rank accompanies a weekly interval spanning zero and a stronger native parent. H04’s 0.01 rank mostly reflects repairing a previously worse monthly update; the final forecast remains weak. H05’s 0.03 selected rank points to the degenerate 08:55 monthly 50% case, where exact algebra already gives zero Brier-error uncertainty. H08’s 0.01 rank does not overcome interval-coverage deterioration or uncertain superiority to rawIV. The cross-track conditional maximum rank is 0.83; it is not a universal significance test.

Conditional worlds alternate 21/42-session blocks, preserve within-date related inputs/clocks and refit the actual correction/error/pooling/threshold procedures before reselection. Primary 5/21 cumulative/excludingfirst lifetime and all opening continuation candidates receive separate refit nulls. Risk worlds keep the archived Gaussian process/common shocks fixed and permute the normalized observed prefix. Full upstream protected models are not re-estimated. Missing monthly donor dates retain the original residual, a disclosed conditional limitation. [Exact null scope](validation/null-definition.json), [all per-candidate gates](validation/fixed-rule-verdicts.csv).

Each per-clock loss contrast has one observation per decision date. A [pooled multi-clock diagnostic](comparison/date-clustered-multiclock-intervals.csv) averages paired differences within date before resampling. Selected-clock claims use max-over-choice conditional nulls. Individual 21/42 intervals are not simultaneous confidence intervals across every historical version.

## Falsification and engineering checks

Independent CDF integration checks every stored endpoint/RV score and official target; future features/labels and source-level minute bars are poisoned; exact duplicate features and fixed family relabeling are checked; all fitted-state maturity and common-scenario candles are verified. The third-party CSV clock-text defect is documented, with incorrect initial derived summaries archived and correct raw-CSV group reconciliation. No registered fit or raw forecast is changed by that fix. [Independent numerics](verification/independent-numerics.json), [timing](verification/timing-and-invariance.json), [full-state checks](verification/full-state-and-coherence.json), [parser repair](verification/csv-parser-defect.json), [predecessor integrity](verification/predecessor-integrity.csv).

No null removes cumulative V1–V29 selection, source-vintage uncertainty, overlapping-window dependence or the short two-year regime sample. Sparse conditional bins are diagnostics. A small conditional rank cannot override poor absolute forecasts, a stronger control, later-cohort reversal, calibration damage or a practical-effect failure.

[Research index](README.md).
