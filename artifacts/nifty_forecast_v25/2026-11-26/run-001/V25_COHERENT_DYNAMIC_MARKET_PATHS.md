# V25 — Coherent Dynamic Market Paths

Endpoint, realized-volatility, range, drawdown, extrema, barrier touches and first-passage times are projections of one joint OHLC law. A passage time h+1 means no touch within the target. High/low identify a session-level touch but not within-session high/low ordering. First-passage scores retain the h+1 no-touch atom. Return log-location zero does not imply exactly zero expected arithmetic return.

| horizon | model | terminal_crps | rv_mae | range_crps | expansion_brier | variance_qlike | up_touch_brier | down_touch_brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | V24_path_constant_vol_diffusion_unchanged | 0.010730 | 0.036469 | 0.006006 | 0.156403 | 0.290334 | 0.184114 | 0.245621 |
| 5 | V24_path_constant_vol_diffusion_v23_shape | 0.010110 | 0.036419 | 0.005995 | 0.156207 | 0.289815 | 0.172742 | 0.225559 |
| 5 | V24_path_india_independent_days_unchanged | 0.010722 | 0.036469 | 0.005972 | 0.153609 | 0.290334 | 0.183754 | 0.243000 |
| 5 | V24_path_india_independent_days_v23_shape | 0.010097 | 0.036746 | 0.005994 | 0.154829 | 0.293043 | 0.172396 | 0.222639 |
| 5 | V24_path_student_t_gjr_same_anchor_unchanged | 0.010739 | 0.036469 | 0.005960 | 0.156018 | 0.290334 | 0.183788 | 0.245576 |
| 5 | V24_path_student_t_gjr_same_anchor_v23_shape | 0.010120 | 0.036521 | 0.005966 | 0.155997 | 0.289994 | 0.172153 | 0.225480 |
| 5 | gas_location_scale | 0.010898 | 0.042142 | 0.006439 | 0.170784 | 0.354218 | 0.195393 | 0.244443 |
| 5 | parameter_mixture_gjr | 0.010803 | 0.040530 | 0.006129 | 0.179348 | 0.389907 | 0.200132 | 0.239837 |
| 5 | ridge_gjr_student | 0.010953 | 0.040730 | 0.006145 | 0.180461 | 0.397178 | 0.199068 | 0.242685 |
| 5 | state_fitted_var_gjr | 0.010937 | 0.040792 | 0.006191 | 0.186318 | 0.377976 | 0.199444 | 0.238375 |
| 5 | state_mean_revert_gjr | 0.011074 | 0.040766 | 0.006208 | 0.186250 | 0.381354 | 0.201842 | 0.239885 |
| 5 | state_persistence_gjr | 0.010905 | 0.040776 | 0.006170 | 0.186456 | 0.375633 | 0.199019 | 0.238300 |
| 5 | state_reversed_gjr | 0.011195 | 0.040769 | 0.006213 | 0.186318 | 0.377533 | 0.206211 | 0.242377 |
| 5 | zero_egarch_student | 0.010950 | 0.039131 | 0.006708 | 0.172771 | 0.419032 | 0.212952 | 0.236039 |
| 5 | zero_fixed_gaussian | 0.010994 | 0.045818 | 0.007431 | 0.191474 | 0.456746 | 0.197156 | 0.255221 |
| 5 | zero_gjr_student | 0.010991 | 0.040896 | 0.006212 | 0.180859 | 0.410870 | 0.202131 | 0.240056 |
| 21 | V24_path_constant_vol_diffusion_unchanged | 0.024745 | 0.033179 | 0.013713 | 0.196162 | 0.199677 | 0.131865 | 0.293410 |
| 21 | V24_path_constant_vol_diffusion_v23_shape | 0.022774 | 0.033165 | 0.013683 | 0.196115 | 0.199834 | 0.125767 | 0.290348 |
| 21 | V24_path_india_independent_days_unchanged | 0.024718 | 0.033179 | 0.013646 | 0.192124 | 0.199677 | 0.133822 | 0.289413 |
| 21 | V24_path_india_independent_days_v23_shape | 0.022830 | 0.033323 | 0.013633 | 0.193297 | 0.201610 | 0.128483 | 0.286828 |
| 21 | V24_path_student_t_gjr_same_anchor_unchanged | 0.024817 | 0.033179 | 0.013800 | 0.185017 | 0.199677 | 0.127675 | 0.289135 |
| 21 | V24_path_student_t_gjr_same_anchor_v23_shape | 0.022693 | 0.033548 | 0.013817 | 0.187498 | 0.205774 | 0.118650 | 0.284045 |
| 21 | gas_location_scale | 0.024609 | 0.039131 | 0.015339 | 0.203465 | 0.263544 | 0.146940 | 0.294075 |
| 21 | parameter_mixture_gjr | 0.025565 | 0.036190 | 0.013380 | 0.193896 | 0.267681 | 0.153791 | 0.274173 |
| 21 | ridge_gjr_student | 0.025831 | 0.036842 | 0.013629 | 0.194841 | 0.278375 | 0.148778 | 0.279552 |
| 21 | state_fitted_var_gjr | 0.025091 | 0.035785 | 0.012909 | 0.195645 | 0.266096 | 0.135855 | 0.282244 |
| 21 | state_mean_revert_gjr | 0.026561 | 0.036028 | 0.012906 | 0.196831 | 0.268767 | 0.147604 | 0.290625 |
| 21 | state_persistence_gjr | 0.024657 | 0.035952 | 0.013119 | 0.196871 | 0.267923 | 0.139736 | 0.277010 |
| 21 | state_reversed_gjr | 0.026850 | 0.035747 | 0.012903 | 0.195765 | 0.264542 | 0.150487 | 0.293384 |
| 21 | zero_egarch_student | 0.024907 | 0.036720 | 0.014916 | 0.166967 | 0.209993 | 0.133268 | 0.274206 |
| 21 | zero_fixed_gaussian | 0.024884 | 0.047799 | 0.019415 | 0.345429 | 0.501606 | 0.160814 | 0.319320 |
| 21 | zero_gjr_student | 0.024724 | 0.037332 | 0.014096 | 0.195035 | 0.289476 | 0.130889 | 0.279518 |


The inherited complete V24 laws are reprojected onto exactly the same float 64 official OHLC outcomes and same original 265/217 dates. V24's 1,024-draw domestic independent candles, constant-volatility bridge and Student/GJR bridge are identified separately from V23's older 192-draw 08:55 laws. Original supports and every sign-reweighting vector are hash-pinned at immutable V24 paths; no new approximate law is substituted. Their unchanged path information is 08:55, carried to 09:10; sign weights add the archived 09:10 probability correction. The separate V23 source-clock leaderboard remains archived.

Risk events use the **original horizon-specific annualized past 5/past 21 RMS** threshold: expansion future RV>1.25×past RMS, contraction<0.8×past RMS. The first pass used trailing 21 sample SD for both horizons and is withdrawn for matched event comparison; all path event scores and precision checks were rerun with the original definition. Every original threshold matches V14 within 1.56e−14. Volatility/range/endpoint scores do not change solely because an event threshold changes.

Protected point-risk references retain four separate identities: weekly **offshore_plus_domestic** volatility MAE **0.036469**; weekly **fixed_iv_rv** expansion Brier **0.152707**; monthly **GJR** volatility MAE **0.033179**; monthly **student_EGARCH** expansion Brier **0.172872**. They are not one combined weekly/monthly model, nor complete OHLC distributions. New zero-drift EGARCH's monthly expansion Brier 0.166967 is a favorable exposed point estimate, while its volatility MAE 0.036720 remains worse than 0.033179; no single risk winner is established. Against the protected expansion control its Brier gain 0.005905 has a 21-session family interval[−0.045118,+0.056928] and 42-session interval[−0.052804,+0.064614]. These include zero widely.

[Full-support reference custody](reproduction/full-path-reference-receipt.json) · [Original V23 risk references](reproduction/original-v23-path-comparison.csv) · [Four point-model identities](analysis/protected-point-risk-identities.csv) · [Point expansion intervals](analysis/point-expansion-reference-intervals.csv) · [Matched full-path intervals](analysis/full-path-reference-intervals.csv.gz) · [All new risk cases](paths/cases.csv.gz)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
