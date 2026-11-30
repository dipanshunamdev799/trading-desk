# V25 — Reproduction and prior-model forensics

V25 retains the established five- and21-session populations and independently verifies the V24 archive before constructing a daily-learning claim. All history through November17,2026 remains research-exposed. The central architectural distinction is learning the one-session conditional distribution and prequential innovations, then propagating that learned process at the original forecast origin. Recursive daily compounding, GJR, empirical innovations, fixed drift decay, session decomposition and adaptive coefficients already exist in the research record.

## V24 exact archive recovery

Checked 256 file/code/manifest records and read all23 reports, index, configurations and Python modules. The four V24 case books contain 41,648 laws: primary28,438, benchmark5,832, secondary six-horizon5,208 and additional falsification2,170. Exact normalized weights, sign mass, arithmetic means, Brier and CRPS were independently replayed. Full arrays and original law indices are retained in V24; V25 exports a compact complete-law comparison set with explicit source keys and hashes.

| horizon | model | source_model | clock | n | brier | crps |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | V14_direct | V22/exact_v14 | native_0910 | 265 | 0.228529 | 0.010457 |
| 5 | V18_corporate | V22/v18_corporate_native | native_0910 | 265 | 0.223481 | 0.010318 |
| 5 | V23_direction | V23/residual_worst_environment | native_0910 | 265 | 0.218097 | 0.010116 |
| 5 | V23_distribution | V23/component_location_only | native_0910 | 265 | 0.220248 | 0.010090 |
| 5 | V24_distribution | shape_state_position_mean_variance | native_0910 | 265 | 0.222114 | 0.010072 |
| 21 | V14_direct | V22/exact_v14 | native_0910 | 217 | 0.245042 | 0.024989 |
| 21 | V21_position | V22/anchor_aggregate_position | native_0910 | 217 | 0.223819 | 0.023184 |
| 21 | V22_foreign_tail | V22/parent_mixture_foreign_tail | native_0910 | 217 | 0.223431 | 0.023174 |
| 21 | V23_shape | V23/component_historical_shape_only | native_0910 | 217 | 0.210496 | 0.022911 |
| 21 | V23_sign | V23/parent_with_domestic_sign_mass | native_0910 | 217 | 0.210496 | 0.022751 |
| 21 | V24_rolling | shape_rolling_median_idr | native_0910 | 217 | 0.212337 | 0.022705 |

The V24 Student-t/GJR sign-weighted path endpoint is **separate** from the direct endpoint laws:217 monthly native09:10 laws have CRPS 0.022693259, not the0.022751 direct-parent sign-law CRPS. Its entire saved path support/weights remain at their immutable V24 source. V25 exports the endpoint marginal separately and never credits one model with another model's risk scores. Likewise monthly volatility MAE0.033179 belongs to the protected GJR point-risk forecast, while expansion Brier0.172872 is the separate V14 EGARCH-t reference reported in V15; those numbers must not be combined as one model.

## V24 negative mechanisms and direct null replay

All primary case scores were rescored, including unsuccessful intercept/slope/conditional/shape-feature calibration, random/persistent corrections, uncertainty averaging and corrected delay warm-up. Monthly intercept calibration remains Brier0.223708 versus parent0.223819, shape0.210496; full low-dimensional conditional calibration is0.229959. Five-issue-delayed shape is0.212425, random-past correction0.219333, persistent random0.230262. Numerical amendments and all original pre-amendment outputs remain intact.

Independently re-executed the actual observed world plus all39 blocked-return shape/sign null worlds, not just their summary table. All 60,760 probabilities, Brier scores, selected shapes and every saved intercept/slope coefficient were checked. The maximum probability replay error is 1.11e-16. The original rank fractions remain0.675 for best shape and0.600 for past-only shape reselection: these do not support the discovery and are not cumulative-search p-values. They also do not test V25 daily-learning recursion; V25 needs its own matched mechanism null.

## What has already failed

V9's EW Ridge, random-walk coefficient Kalman, change-window adaptation and gated experts already fit matured endpoint targets. The archive retains compact-parent laws but not the adaptive-family laws. V25 therefore actually refits250 historical outer/inner fold pairs from the original saved training/validation/query splits and regenerates4,820 adaptive endpoint laws; maximum coefficient error is below1e-16 and maximum probability/CRPS error below8e-16. EW half-lives were90 and45; Kalman coefficient process multipliers were0.00025 and0.00004; an expanding/126-row blend used50% short-fit mass, and a feature shift above0.75 activated60% short-fit mass instead of15%. The results remain poor, especially monthly; selecting one improved value against a poor compact parent does not establish useful direction.

| horizon | model | n | brier | crps |
| --- | --- | --- | --- | --- |
| 5 | P_COMPACT | 265 | 0.298587 | 0.012904 |
| 5 | T_BREADTH_EXPERT | 265 | 0.293970 | 0.012847 |
| 5 | T_CHANGE_WINDOW | 265 | 0.290298 | 0.012623 |
| 5 | T_EW45 | 265 | 0.300992 | 0.013014 |
| 5 | T_EW90 | 265 | 0.297018 | 0.012876 |
| 5 | T_KALMAN | 265 | 0.297844 | 0.013257 |
| 5 | T_KALMAN_SLOW | 265 | 0.298136 | 0.013272 |
| 5 | T_RECENT126 | 265 | 0.292838 | 0.013261 |
| 5 | T_STATIC_BLEND | 265 | 0.295771 | 0.012799 |
| 5 | T_TREND_EXPERT | 265 | 0.292436 | 0.012779 |
| 5 | T_VOL_EXPERT | 265 | 0.302393 | 0.013135 |
| 21 | P_COMPACT | 217 | 0.428631 | 0.034784 |
| 21 | T_BREADTH_EXPERT | 217 | 0.422964 | 0.034677 |
| 21 | T_CHANGE_WINDOW | 217 | 0.408182 | 0.035010 |
| 21 | T_EW45 | 217 | 0.422421 | 0.037663 |
| 21 | T_EW90 | 217 | 0.421332 | 0.036123 |
| 21 | T_KALMAN | 217 | 0.435657 | 0.036401 |
| 21 | T_KALMAN_SLOW | 217 | 0.432461 | 0.035747 |
| 21 | T_RECENT126 | 217 | 0.373022 | 0.035785 |
| 21 | T_STATIC_BLEND | 217 | 0.411408 | 0.035134 |
| 21 | T_TREND_EXPERT | 217 | 0.429067 | 0.034973 |
| 21 | T_VOL_EXPERT | 217 | 0.453065 | 0.036401 |

V14's original-issue simulator already draws21 daily OHLC increments with common shocks, Gaussian/Student/skew-t/GJR/IV/empirical innovations, filtered latent volatility and sign/variance Markov transitions. Trend persistence used a fixed0.83 decay plus a shrunk observed AR coefficient; another control decayed drift0.90 per step. Its structural location was learned from matured weekly labels and divided across future sessions, which differs from estimating the daily target itself. The volatility families, including likelihood-fitted GJR, EGARCH and Kalman log-vol, remain mandatory old controls. V15 then updated fixed original endpoints after actual prefix observations: its innovation filter, CUSUM trigger, shock continuation/reversal, particle reweighting and GJR restart are not new V25 inventions. At original issue V15 full weekly Brier0.247450 underperformed V14's0.228529; monthly heavy-tail0.247524 underperformed0.245042; a delayed/noisy placebo at0.246351 beat the best substantive new weekly arm. Mechanical endpoint improvement after observing most of a path does not establish skill forecasting its remaining return.

V16 separated the first gap, regular-session return and remaining4/20 sessions, preserving joint historical residual blocks and simulating future financial/global blocks. Its weekly decomposed Brier0.246549 and GIFT-decomposed0.242618 both trailed V14's0.228529; monthly decomposition0.269590 and GIFT-decomposition0.273803 trailed V14's0.245042. GIFT's strong first opening-gap target cannot be reassigned to the unknown regular-session innovation. V17 added same-clock stock/breadth residuals and rank-two shared heads. At preauction its component-plus-residual monthly Brier0.300952/CRPS0.028698 failed against the structural0.302805/0.028519 in joint probability/distribution terms, and the native V14 stock overlay worsened monthly Brier to0.255805 from0.245042. These are source-clock-specific studies, not interchangeable native benchmark laws.

V20's monthly four-segment experiment already forecasts sessions1–5,6–10,11–15,16–21 jointly, uses chronological component errors, and preserves whole-row residual dependence. Its multi-output, reduced-rank, specialized and conditional-history constructions failed even against a simple neutral endpoint. A deliberate independent-column control was retained instead of assuming row dependence helps.

| model | cutoff | n | brier | crps |
| --- | --- | --- | --- | --- |
| conditional_history_components | preauction_0855 | 217 | 0.395215 | 0.037568 |
| direct_specialized | preauction_0855 | 217 | 0.315709 | 0.030962 |
| horizon_specific_components | preauction_0855 | 217 | 0.336322 | 0.033715 |
| independent_components_control | preauction_0855 | 217 | 0.304252 | 0.032977 |
| joint_multioutput | preauction_0855 | 217 | 0.346278 | 0.034333 |
| low_rank_joint | preauction_0855 | 217 | 0.352791 | 0.034982 |
| same_clock_neutral | preauction_0855 | 217 | 0.250000 | 0.025543 |
| unconditioned_joint | preauction_0855 | 217 | 0.345872 | 0.031427 |

## Reproduction precision and novelty boundary

V9 complete-law scores, V16's63,236 preauction session laws, V17's8,676 original-clock laws and V20's1,302 four-component laws are independently rescored from stored supports. V16/V17 and V20 component arrays are float32 while the original scorer often used float64 before archival: measured differences are recorded explicitly in the replay receipt rather than called byte-exact regeneration of unavailable precast atoms. Older session scorers used finite-sample sign smoothing; V25 preserves those definitions for reproduction and keeps them distinct from exact unsmoothed law probabilities. V15 issue-only scores are reaggregated from its per-origin sequential archive, preventing post-issue progress from contaminating original forecasts.

A defensible V25 increment is a genuinely prequential daily innovation library, a specified daily predictive likelihood with score-driven parameter updates, label-horizon-controlled daily-versus-direct estimation, and training-only state-transition estimation with future unknown features simulated or excluded. Every candidate still needs matched zero-drift/GJR, fixed-state and historical-innovation controls. The old V17 neutral law is exported separately at its true08:55 clock; any09:10 comparison must explicitly carry that earlier law forward unchanged. V24's50%-sign control on asymmetric parent magnitudes is a different object. More daily rows cannot create additional independent monthly test episodes, and parameter or simulation draws cannot remove the cumulative V1–V25 research exposure.

[Benchmark laws](reproduction/benchmark-laws.npz) · [Benchmark case keys](reproduction/benchmark-cases.csv.gz) · [Separate path endpoint laws](reproduction/path-endpoint-reference-laws.npz) · [V24 law and null replay](reproduction/receipt.json) · [V24 full custody](reproduction/v24-custody.csv) · [Prior implementation recipes](prior-audit/mechanism-identity-registry.json) · [Prior score replay and precision](prior-audit/replay-receipt.json)
