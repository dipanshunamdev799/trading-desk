# V27 — Reproduction And Benchmarks

**Every requested V26 benchmark reproduces exactly from preserved laws, and the original populations are unchanged (weekly 173/92/265, monthly 141/76/217).** The four monthly Gaussian-EGARCH references (RV MAE 0.032533, CRPS 0.021846, QLIKE 0.170057, expansion Brier 0.151577) recompute from the exact 1,024-atom V26 laws using V27's independent target, anchor, canonical V14 high-state cut and scoring code. The exact V25 simulator regenerates byte-identical V26 Gaussian paths on 265/265 origins and Student6 paths on 265/265.

## Monthly and weekly risk references (exact V26 laws, V27 scoring)

| horizon | model | n | rv_mae | rv_crps | variance_qlike | rv_cover80 | expand25_brier | max_abs_diff_vs_requested_6dp |
|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 265 | 0.038528 | 0.026916 | 0.362260 | 0.800000 | 0.172050 | — |
| 5 | Student6_EGARCH | 265 | 0.039131 | 0.027730 | 0.419032 | 0.845283 | 0.172771 | — |
| 5 | Student6_GJR | 265 | 0.040896 | 0.029683 | 0.410870 | 0.811321 | 0.180859 | — |
| 5 | raw_IV_Student6 | 265 | 0.036611 | 0.025825 | 0.292500 | 0.830189 | 0.153733 | — |
| 5 | fixed75IV25RMS_Student6 | 265 | 0.037363 | 0.026506 | 0.308809 | 0.811321 | 0.156331 | — |
| 21 | Gaussian_EGARCH | 217 | 0.032533 | 0.021846 | 0.170057 | 0.806452 | 0.151577 | 0.000000 |
| 21 | Student6_EGARCH | 217 | 0.036720 | 0.024021 | 0.209993 | 0.829493 | 0.166967 | 0.000000 |
| 21 | Student6_GJR | 217 | 0.037332 | 0.028213 | 0.289476 | 0.774194 | 0.195035 | 0.000000 |
| 21 | raw_IV_Student6 | 217 | 0.039704 | 0.029345 | 0.316981 | 0.520737 | 0.201135 | — |
| 21 | fixed75IV25RMS_Student6 | 217 | 0.040555 | 0.029939 | 0.301927 | 0.502304 | 0.208161 | — |

## Protected point references (V26 reproduction cases, unchanged)

| horizon | model | n | mae | qlike | brier |
|---|---|---|---|---|---|
| 5 | GJR | 265 | 0.040318 | 0.359870 | 0.188310 |
| 5 | V14_IV_GJR | 265 | 0.037978 | 0.287184 | 0.165100 |
| 5 | fixed_iv_rv | 265 | 0.038484 | 0.286114 | 0.152707 |
| 5 | offshore_plus_domestic | 265 | 0.036469 | 0.290334 | 0.160327 |
| 5 | raw_iv | 265 | 0.037814 | 0.276187 | 0.155657 |
| 5 | student_EGARCH | 265 | 0.039960 | 0.327199 | 0.177866 |
| 21 | GJR | 217 | 0.033179 | 0.199677 | 0.198788 |
| 21 | V14_IV_GJR | 217 | 0.033780 | 0.247374 | 0.211163 |
| 21 | fixed_iv_rv | 217 | 0.040894 | 0.257953 | 0.194367 |
| 21 | offshore_plus_domestic | 217 | 0.049953 | 0.484730 | 0.207382 |
| 21 | raw_iv | 217 | 0.039406 | 0.267623 | 0.186036 |
| 21 | student_EGARCH | 217 | 0.035730 | 0.207684 | 0.172872 |

## Original directional references

| horizon | model | n | brier | crps | brier_early | brier_later |
|---|---|---|---|---|---|---|
| 5 | V23_direction | 265 | 0.218097 | 0.010116 | 0.245045 | 0.167424 |
| 5 | V23_distribution | 265 | 0.220248 | 0.010090 | 0.241248 | 0.180760 |
| 5 | V25_direct75_VAR25 | 265 | 0.222953 | 0.010064 | 0.241280 | 0.188491 |
| 5 | stack_risk_only | 265 | 0.217366 | 0.010177 | 0.247763 | 0.160205 |
| 21 | V23_sign | 217 | 0.210496 | 0.022751 | 0.189948 | 0.248618 |
| 21 | V24_StudentGJR_sign_path | 217 | 0.210496 | 0.022693 | 0.189948 | 0.248618 |
| 21 | protected_parent | 217 | 0.210496 | 0.022751 | 0.189948 | 0.248618 |
| 21 | schedule_position_interaction | 217 | 0.210420 | 0.022663 | 0.185699 | 0.256286 |

## Fixed-volatility and crossed fit/noise diagnostics

| horizon | model | rv_mae | rv_crps | variance_qlike | rv_cover80 | expand25_brier | source |
|---|---|---|---|---|---|---|---|
| 5 | GaussianFit_Student6Noise | 0.037509 | 0.026667 | 0.372892 | 0.856604 | 0.165611 | V26 (crossed arms keep the fitted centre: mismatched) |
| 5 | StudentFit_GaussianNoise | 0.040673 | 0.028530 | 0.410195 | 0.784906 | 0.184920 | V26 (crossed arms keep the fitted centre: mismatched) |
| 5 | fixed75IV25RMS_Student6 | 0.037363 | 0.026506 | 0.308809 | 0.811321 | 0.156331 | V26 (crossed arms keep the fitted centre: mismatched) |
| 5 | raw_IV_Student6 | 0.036611 | 0.025825 | 0.292500 | 0.830189 | 0.153733 | V26 (crossed arms keep the fitted centre: mismatched) |
| 21 | GaussianFit_Student6Noise | 0.032178 | 0.022075 | 0.185369 | 0.861751 | 0.157150 | V26 (crossed arms keep the fitted centre: mismatched) |
| 21 | StudentFit_GaussianNoise | 0.037366 | 0.024485 | 0.200834 | 0.709677 | 0.169410 | V26 (crossed arms keep the fitted centre: mismatched) |
| 21 | fixed75IV25RMS_Student6 | 0.040555 | 0.029939 | 0.301927 | 0.502304 | 0.208161 | V26 (crossed arms keep the fitted centre: mismatched) |
| 21 | raw_IV_Student6 | 0.039704 | 0.029345 | 0.316981 | 0.520737 | 0.201135 | V26 (crossed arms keep the fitted centre: mismatched) |
| 5 | F02_Gparams_Gstate_t6_consistent | 0.037781 | 0.026701 | 0.372977 | 0.856604 | 0.166427 | V27 centering-consistent / fixed-state |
| 5 | F04_Sparams_Sstate_normal_consistent | 0.040389 | 0.028418 | 0.409842 | 0.784906 | 0.183104 | V27 centering-consistent / fixed-state |
| 5 | F07_Gstate_nodynamics_normal | 0.037969 | 0.027008 | 0.359154 | 0.754717 | 0.174094 | V27 centering-consistent / fixed-state |
| 5 | F08_Sstate_nodynamics_t6 | 0.038709 | 0.027601 | 0.421647 | 0.811321 | 0.174269 | V27 centering-consistent / fixed-state |
| 21 | F02_Gparams_Gstate_t6_consistent | 0.032271 | 0.021782 | 0.172182 | 0.857143 | 0.153352 | V27 centering-consistent / fixed-state |
| 21 | F04_Sparams_Sstate_normal_consistent | 0.037275 | 0.024566 | 0.209872 | 0.718894 | 0.169164 | V27 centering-consistent / fixed-state |
| 21 | F07_Gstate_nodynamics_normal | 0.033509 | 0.025453 | 0.190171 | 0.479263 | 0.155591 | V27 centering-consistent / fixed-state |
| 21 | F08_Sstate_nodynamics_t6 | 0.036685 | 0.025993 | 0.204762 | 0.557604 | 0.160269 | V27 centering-consistent / fixed-state |

The V26 Gaussian-fit/Student-noise arm (MAE 0.032178) kept the Gaussian simulation intercept while driving Student-t(6) noise, so the recursion's expected log-variance increment was nonzero. V27's centering-consistent version (F02, intercept `mu + a(0.75 − E|z|)/(1 − b)` with E|z| = 0.75 for unit-variance t6) gives MAE 0.032271, CRPS 0.021782, QLIKE 0.172182, expansion Brier 0.153352 and 80% coverage 0.857 (over-covers). It is not promoted (Report 10).

## February 1, 2025 Budget session

The session **is present** in the official daily frame and in the minute archive (375 bars); the omission is confined to V26's as-announced calendar helper used for schedule-exposure features. It precedes every evaluation origin. V27's statistical populations use observed sessions, which is the corrected calendar. A separately labelled as-announced sensitivity (Budget session folded into the next session) changes monthly HAR CRPS by at most 0.0000386:

| horizon | model | baseline | budget_as_announced |
|---|---|---|---|
| 5 | HAR_RS | 0.029503 | 0.029540 |
| 5 | HAR_comp | 0.030238 | 0.030245 |
| 5 | HAR_tqv5 | 0.029641 | 0.029648 |
| 21 | HAR_RS | 0.028076 | 0.028115 |
| 21 | HAR_comp | 0.029756 | 0.029773 |
| 21 | HAR_tqv5 | 0.028684 | 0.028692 |

Sources: [references](reproduction/references.csv) · [hash checks](forensics/exact-copy-hash-checks.csv) · [V26 integrity re-hash](validation/predecessor-integrity.json).
