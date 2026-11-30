# NIFTY V29 — Forecast revisions

## Executive Summary

A revision is useful only when its new probability/distribution improves the same target from the same reference. Some later revisions repair an earlier poor update; that does not make the resulting model a strong forecast.

| horizon | clock | model | n | gain | later_gain | low 21 | high 21 | low 42 | high 42 | positive_phase_fraction |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | clock_update | 263 | -0.001471 | 0.006440 | -0.010865 | 0.006456 | -0.008235 | 0.005909 | 0.600000 |
| 5 | 0925 | incremental_revision | 263 | -0.000765 | 0.002892 | -0.008389 | 0.006829 | -0.006501 | 0.005734 | 0.600000 |
| 5 | 1020 | clock_update | 263 | -0.001270 | -0.001516 | -0.004777 | 0.002204 | -0.004114 | 0.001777 | 0.200000 |
| 5 | 1020 | incremental_revision | 263 | -0.003840 | -0.002348 | -0.008999 | 0.001316 | -0.007057 | -0.000963 | 0.200000 |
| 5 | 1230 | clock_update | 263 | 0.010208 | 0.013800 | 0.001758 | 0.018907 | 0.002256 | 0.019220 | 1.000000 |
| 5 | 1230 | incremental_revision | 263 | 0.006504 | 0.006934 | -0.003537 | 0.016911 | -0.001371 | 0.015002 | 0.600000 |
| 5 | 1500 | clock_update | 263 | -0.003471 | -0.003798 | -0.009490 | 0.002676 | -0.008232 | 0.001184 | 0.400000 |
| 5 | 1500 | incremental_revision | 263 | -0.003801 | -0.003686 | -0.006595 | -0.001520 | -0.006337 | -0.001707 | 0.000000 |
| 21 | 0925 | clock_update | 217 | -0.025783 | -0.012136 | -0.073648 | 0.011039 | -0.080226 | 0.009672 | 0.095238 |
| 21 | 0925 | incremental_revision | 217 | -0.015764 | -0.007595 | -0.040586 | 0.007668 | -0.040202 | 0.001496 | 0.095238 |
| 21 | 1020 | clock_update | 217 | -0.005842 | -0.001094 | -0.025620 | 0.011825 | -0.030359 | 0.012975 | 0.238095 |
| 21 | 1020 | incremental_revision | 217 | -0.023010 | -0.023513 | -0.042551 | -0.003066 | -0.040572 | -0.007150 | 0.047619 |
| 21 | 1230 | clock_update | 217 | 0.011633 | 0.023057 | 0.003469 | 0.020597 | 0.003646 | 0.020934 | 0.761905 |
| 21 | 1230 | incremental_revision | 217 | -0.021053 | -0.028003 | -0.039742 | -0.001955 | -0.034581 | -0.007882 | 0.238095 |
| 21 | 1500 | clock_update | 217 | -0.000382 | -0.003110 | -0.005814 | 0.006031 | -0.004259 | 0.005262 | 0.333333 |
| 21 | 1500 | incremental_revision | 217 | -0.025077 | -0.028905 | -0.043445 | -0.005607 | -0.041419 | -0.009144 | 0.047619 |

For each common-event probability revision Δp, Brier improvement equals 2Δp(y−p_old)−Δp². The first term rewards a justified change; the second charges for revision size. A large change can add noise. All identities are independently checked. Conditional revision slopes, mean/median/variance/interval revisions and training-only magnitude bins are retained. [Revision table](comparison/revision-metrics.csv), [raw attribution](revisions/cases.csv.gz), [risk revisions](risk/revision-cases.csv), [99 adjacent null gains](validation/adjacent-revision-null-gains.csv).

Revisions are made against a previous-clock law carried unchanged in endpoint-price units, not a previous probability of a different up-event. The incremental-revision head uses only the additional known price movement and matured labels. Revision magnitude/persistence/disagreement is diagnostic; no adaptive live update policy is installed. [Persistence](comparison/revision-by-persistent_sign.csv), [family agreement](comparison/revision-by-family_agreement.csv), [trend states](comparison/revision-by-trend_state.csv), [opening-risk states](comparison/revision-by-opening_risk_state.csv).

[Research index](README.md).
