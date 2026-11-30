# V26 — VAR range mechanism forensics

The exact estimated VAR transition is not uniquely responsible for the lower raw-range score. Original VAR range CRPS0.012909 is matched by mean reversion0.012906 and beaten in point estimates by random transitions0.012777,independent state innovations0.012842,symmetric return residuals0.012743 and fixed intraday-excursion scale0.012758. These are exposed control comparisons,not validated new winners. The fitted VAR versus V24 sign-weighted independent candles gains0.000724 range CRPS,but21/42-session family intervals[-0.000431,+0.001879]/[-0.000354,+0.001802] include zero.

The fitted external VAR does not directly forecast conditional variance in the V25 mechanism. GJR updates use return-minus-location; with matched return innovations, variance trajectories are unchanged by the state-transition/location switch except floating-point roundoff. The Student-to-empirical innovation change must therefore be separated from fitted external-state dynamics before interpreting the range improvement.

| model | n | brier | terminal_crps | rv_mae | range_crps | range_normalized_crps | efficiency_crps | variance_concentration_crps | expansion_brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| symmetric_joint_return | 217 | 0.259841726 | 0.025090298 | 0.035705200 | 0.012743253 | 0.248239170 | 0.098442473 | 0.028740324 | 0.194134594 |
| fixed_intraday_excursion_scale | 217 | 0.257881556 | 0.025090833 | 0.035785159 | 0.012758219 | 0.254271980 | 0.098423426 | 0.028714729 | 0.195645143 |
| randomized_external_transition | 217 | 0.266286296 | 0.025681994 | 0.035768799 | 0.012777427 | 0.246309329 | 0.097731166 | 0.028736205 | 0.195967191 |
| independent_state_innovations | 217 | 0.257397647 | 0.025052318 | 0.035776187 | 0.012842009 | 0.247584459 | 0.098062366 | 0.028724936 | 0.195894975 |
| mean_reverting_external_state | 217 | 0.281807078 | 0.026561311 | 0.036028212 | 0.012905918 | 0.245532601 | 0.097912592 | 0.028827713 | 0.196830991 |
| unchanged_VAR | 217 | 0.257881556 | 0.025090833 | 0.035785159 | 0.012909189 | 0.246294220 | 0.098423426 | 0.028714729 | 0.195645143 |
| fitted_location_Student_independent | 217 | 0.256426921 | 0.024995060 | 0.036637932 | 0.012984274 | 0.250032530 | 0.099405357 | 0.026584662 | 0.192382637 |
| joint_residual_contiguous_blocks | 217 | 0.293565267 | 0.027007546 | 0.034099575 | 0.013111747 | 0.245167477 | 0.103606563 | 0.028145317 | 0.210201712 |
| fixed_external_state | 217 | 0.242850453 | 0.024657428 | 0.035952395 | 0.013119273 | 0.250986065 | 0.100228944 | 0.028560515 | 0.196870901 |
| zero_overnight_gap | 217 | 0.257881556 | 0.025090833 | 0.035785159 | 0.013216610 | 0.242108982 | 0.098423426 | 0.028714729 | 0.195645143 |
| zero_location_fixed_volatility | 217 | 0.249630884 | 0.024659885 | 0.032570320 | 0.013362359 | 0.240152982 | 0.095912121 | 0.028770969 | 0.155234183 |
| fitted_location_fixed_volatility | 217 | 0.251270070 | 0.025252146 | 0.032476322 | 0.013362416 | 0.242239608 | 0.096611288 | 0.028785982 | 0.152662638 |
| fixed_origin_location_joint_GJR | 217 | 0.262420852 | 0.025786107 | 0.036020948 | 0.013498354 | 0.253182508 | 0.100552068 | 0.028738693 | 0.197751669 |
| zero_location_Gaussian_GJR | 217 | 0.253185800 | 0.024678355 | 0.035978345 | 0.013725287 | 0.240672696 | 0.096756765 | 0.028685303 | 0.192905764 |
| zero_location_joint_GJR | 217 | 0.253045324 | 0.024730654 | 0.036412072 | 0.013868366 | 0.240181829 | 0.096107450 | 0.028677861 | 0.197432281 |
| no_intraday_excursions | 217 | 0.257881556 | 0.025090833 | 0.035785159 | 0.014025061 | 0.250965467 | 0.098423426 | 0.028714729 | 0.195645143 |
| zero_location_Student_GJR | 217 | 0.252779745 | 0.024723657 | 0.037332223 | 0.014095892 | 0.241616906 | 0.096524874 | 0.026808415 | 0.195035196 |

Every arm uses the original265weekly/217monthly native09:10 origins and1024 scenarios. State-location uses the corrected scenario rolling21 sampleSD, distinct from conditional GJR noise sigma. Frozen fitted parameters and original common shocks isolate mechanism switches. Independent-state innovations retain the same marginal return residuals but break return/state pairing; contiguous joint-residual blocks preserve training-only temporal dependence. The fixed-volatility arm holds the original current conditional GJR SD, not a differently calibrated scale. Excursion/gap arms preserve endpoint paths and alter only OHLC geometry. Symmetrization changes return signs and their leverage response, so it is not represented as pure skew-only attribution.

All requested locations,volatility,transition,innovation and intraday controls are visible, including negative results. Geometry CRPS uses horizon-consistent log-range divided by sqrt(sum daily log-return squared); this realized normalizer is a target diagnostic, never an origin feature. Conditional variance matching is numerical to2e−15; exact full-support hashes separately preserve the paths. Every complete endpoint law is stored, with two new joint supports retained and all others reconstructible from recipes.

| model | n | brier | terminal_crps | rv_mae | range_crps | range_normalized_crps |
| --- | --- | --- | --- | --- | --- | --- |
| zero_location_fixed_volatility | 265 | 0.249757975 | 0.010887300 | 0.038559848 | 0.006138490 | 0.299185868 |
| fitted_location_fixed_volatility | 265 | 0.246995246 | 0.010851523 | 0.038615697 | 0.006147157 | 0.300363861 |
| fixed_intraday_excursion_scale | 265 | 0.250287326 | 0.010937389 | 0.040792297 | 0.006158564 | 0.305145536 |
| fixed_origin_location_joint_GJR | 265 | 0.251827737 | 0.010911753 | 0.040785310 | 0.006159105 | 0.300029419 |
| fixed_external_state | 265 | 0.250860473 | 0.010905259 | 0.040775529 | 0.006169914 | 0.301453951 |
| fitted_location_Student_independent | 265 | 0.252487258 | 0.010970418 | 0.040703827 | 0.006170450 | 0.309129905 |
| randomized_external_transition | 265 | 0.251314235 | 0.010942786 | 0.040757884 | 0.006181579 | 0.302040286 |
| unchanged_VAR | 265 | 0.250287326 | 0.010937389 | 0.040792297 | 0.006190919 | 0.301840420 |
| independent_state_innovations | 265 | 0.250484776 | 0.010937553 | 0.040797916 | 0.006193376 | 0.301972543 |
| symmetric_joint_return | 265 | 0.251829684 | 0.010964137 | 0.040826569 | 0.006198265 | 0.302141576 |
| mean_reverting_external_state | 265 | 0.255210855 | 0.011074201 | 0.040765661 | 0.006208087 | 0.302758441 |
| zero_location_Student_GJR | 265 | 0.254565494 | 0.010991167 | 0.040895943 | 0.006212399 | 0.307494901 |
| zero_location_Gaussian_GJR | 265 | 0.255130707 | 0.010988477 | 0.040761330 | 0.006214061 | 0.300318684 |
| zero_location_joint_GJR | 265 | 0.251941033 | 0.010949166 | 0.040917355 | 0.006220576 | 0.300278811 |
| zero_overnight_gap | 265 | 0.250287326 | 0.010937389 | 0.040792297 | 0.006230910 | 0.297365310 |
| joint_residual_contiguous_blocks | 265 | 0.252836289 | 0.011048577 | 0.041424348 | 0.006232014 | 0.307618590 |
| no_intraday_excursions | 265 | 0.250287326 | 0.010937389 | 0.040792297 | 0.007003205 | 0.353521782 |

The matched zero-location empirical-joint control has monthly range CRPS0.013868 versus zero-Student/GJR0.014096; adding evolving location lowers the raw-range score to0.012909. Yet normalized-range CRPS worsens from0.240182 to0.246294,efficiency CRPS from0.096107 to0.098423,and endpoint Brier from0.253045 to0.257882. Predicted80% range width increases from0.047345 to0.050463,coverage from75.12% to76.50%. The result is a task-specific raw-range tradeoff,not general scale-independent geometry or directional superiority. State/return innovation pairing is dispensable in these comparisons. Removing intraday excursions worsens range CRPS to0.014025 while fixed excursion scale improves it,so candle geometry matters independently of endpoint returns. Fixed initial conditional variance yields favorable monthly RV MAE point estimates0.032476 with fitted location/0.032570 with zero location versus protected GJR0.033179,but raw-range CRPS is worse at about0.013362; point-risk improvements require their own dependent intervals.

[All cases](ablations/cases.csv.gz) · [Complete endpoint laws](ablations/endpoint-laws.npz) · [Component registry](ablations/contract.json) · [Variance identity](ablations/variance-identity.csv) · [Joint reconstruction recipes](ablations/path-recipes.json.gz) · [Matched21/42-block family intervals](ablations/paired-intervals.csv.gz) · [All disjoint phases](ablations/disjoint-phases.csv)

These comparisons use repeatedly exposed history. A lower point estimate is not independent predictive validation; family bounds are per metric/reference, not cumulative V1–V26 selection adjustment.
