# V28 — Validation And Falsification

## Executive Summary

The 12 hypotheses and verdict criteria were written at **2026-11-30 T08:01:08.760886+00:00**, before V28 feature construction, fits or scores. No rule is inferred from the results. No new model clears the protected-target support gates. Every previously examined historical outcome remains research-exposed.

Support requires a practical gain(.002 Brier, .0001 endpoint CRPS, .0005 annualized RV CRPS), positive later-cohort gain, positive lower 95%bounds for both 21/42 session circular blocks, strong matched-parent success and an applicable representative null rank≤.05. Unsupported/partial/unavailable are retained rather than forcing a winner. [Immutable registered rule](registration.json).

| domain | horizon | selected_model | observed | null_selected_mean | nulls_as_good | rank_fraction |
|---|---|---|---|---|---|---|
| economic_sign | 5 | economic_factor2 | 0.224255 | 0.225786 | 11 | 0.300000 |
| fixed_transient | 5 | TRANS_GIFT_rho05 | 0.026876 | 0.028361 | 1 | 0.050000 |
| economic_sign | 21 | risk_interaction | 0.248243 | 0.226886 | 39 | 1.000000 |
| fixed_transient | 21 | TRANS_HF_rho05 | 0.022134 | 0.022204 | 19 | 0.500000 |

Economic nulls refit/reselect the actual 9 sign arms in 39 worlds while preserving chronological common-market projection. The 39 transient-state worlds preserve Gaussian paths/common shocks/slow state and jointly shuffle 5 session HF/GIFT correction ratios, then reselect among the 3 fixed-decay arms. They **hold upstream Gaussian/HAR fits fixed**; they are conditional mechanism nulls, not full upstream re-estimation or cumulative V1–V28 correction. Past-AR decay is a separate sensitivity outside that fixed-decay rank.

All 5/21 disjoint-window phases, earlier/later cohorts, leave-evaluation-month-out sensitivity and both block lengths appear in the paired tables. Training-label episode deletions actually refit the correction head/scaler after removing outcomes overlapping January/April 2026; upstream observed market-state histories are retained and this distinction is explicit. [Training deletion casebook](validation/training-episode-deletion-cases.csv.gz), [scope](validation/training-episode-definition.json).

Independent numerical verification reconstructed **12,050 endpoint/magnitude laws and 8,194 risk laws**. Max endpoint CRPS error 3.19e-15, risk CRPS error 3.45e-14, QLIKE error 1.03e-12; expansion probabilities match exactly. 278 raw payload hashes and 13,927 eligible source/date joins pass. Exact-copy and future-feature sentinels pass;3 source-level HFfuture perturbations change the state by zero. [Independent checks](verification/independent-numerics.json), [sentinels](validation/endpoint-sentinels.json), [engineering corrections](verification/engineering-amendments.json).

These are code/arithmetic checks, not independent forecasting trials. Non-overlapping market outcome counts remain 53 weekly/11 monthly; event/stock row counts cannot increase them. Revised series, undisclosed futures rolls, conservative historical availability, incomplete release coverage and very short history limit economic interpretation.
