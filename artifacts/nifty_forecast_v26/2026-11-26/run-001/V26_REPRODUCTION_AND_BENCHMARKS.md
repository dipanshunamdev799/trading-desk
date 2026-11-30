# V26 — Reproduction and benchmarks

The corrected V25 endpoint and path laws reproduce on the original265weekly/217monthly origins. Exact law identity and source custody are engineering checks, not independent forecasting evidence.

| horizon | model | clock | n | brier | crps | p |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | V14_direct | native_0910 | 265 | 0.228528801 | 0.010456899 | 0.517051150 |
| 5 | V18_corporate | native_0910 | 265 | 0.223480528 | 0.010318053 | 0.480288059 |
| 5 | V23_direction | native_0910 | 265 | 0.218097385 | 0.010115620 | 0.493972835 |
| 5 | V23_distribution | native_0910 | 265 | 0.220248309 | 0.010090130 | 0.500016422 |
| 5 | V24_distribution | native_0910 | 265 | 0.222113568 | 0.010071630 | 0.513438268 |
| 5 | V25_direct75_VAR25 | native_0910 | 265 | 0.222953353 | 0.010063532 | 0.509249124 |
| 21 | V14_direct | native_0910 | 217 | 0.245042107 | 0.024988821 | 0.481431812 |
| 21 | V21_position | native_0910 | 217 | 0.223818678 | 0.023183986 | 0.579178067 |
| 21 | V22_foreign_tail | native_0910 | 217 | 0.223431144 | 0.023173856 | 0.569929055 |
| 21 | V23_shape | native_0910 | 217 | 0.210495797 | 0.022910668 | 0.549138158 |
| 21 | V23_sign | native_0910 | 217 | 0.210495797 | 0.022751327 | 0.549138158 |
| 21 | V24_StudentGJR_sign_path | native_0910 | 217 | 0.210495797 | 0.022693259 | 0.549138158 |
| 21 | V24_rolling | native_0910 | 217 | 0.212336855 | 0.022704702 | 0.555116670 |

Full OHLC projections, using exactly matched outcomes and original horizon-specific RMS thresholds:

| horizon | model | terminal_crps | rv_mae | range_crps | expansion_brier |
| --- | --- | --- | --- | --- | --- |
| 5 | V24_constant_vol_diffusion_unchanged | 0.010729900 | 0.036469321 | 0.006006239 | 0.156403455 |
| 5 | V24_constant_vol_diffusion_v23_shape | 0.010109552 | 0.036418582 | 0.005994803 | 0.156207369 |
| 5 | V24_india_independent_days_unchanged | 0.010722312 | 0.036469321 | 0.005971636 | 0.153608596 |
| 5 | V24_india_independent_days_v23_shape | 0.010097460 | 0.036746384 | 0.005993549 | 0.154828592 |
| 5 | V24_student_t_gjr_same_anchor_unchanged | 0.010739380 | 0.036469321 | 0.005959915 | 0.156017858 |
| 5 | V24_student_t_gjr_same_anchor_v23_shape | 0.010119858 | 0.036521104 | 0.005966413 | 0.155997013 |
| 5 | V25_state_fitted_var_gjr | 0.010937389 | 0.040792297 | 0.006190919 | 0.186317746 |
| 5 | V25_zero_egarch_student | 0.010950467 | 0.039131304 | 0.006707600 | 0.172771123 |
| 5 | V25_zero_gjr_student | 0.010991167 | 0.040895943 | 0.006212399 | 0.180858720 |
| 21 | V24_constant_vol_diffusion_unchanged | 0.024744978 | 0.033179167 | 0.013712515 | 0.196161789 |
| 21 | V24_constant_vol_diffusion_v23_shape | 0.022774238 | 0.033164629 | 0.013683428 | 0.196115061 |
| 21 | V24_india_independent_days_unchanged | 0.024717900 | 0.033179167 | 0.013646416 | 0.192123703 |
| 21 | V24_india_independent_days_v23_shape | 0.022829650 | 0.033322903 | 0.013633129 | 0.193297430 |
| 21 | V24_student_t_gjr_same_anchor_unchanged | 0.024817299 | 0.033179167 | 0.013799545 | 0.185017265 |
| 21 | V24_student_t_gjr_same_anchor_v23_shape | 0.022693259 | 0.033547600 | 0.013817235 | 0.187498195 |
| 21 | V25_state_fitted_var_gjr | 0.025090833 | 0.035785159 | 0.012909189 | 0.195645143 |
| 21 | V25_zero_egarch_student | 0.024907383 | 0.036719837 | 0.014915773 | 0.166967401 |
| 21 | V25_zero_gjr_student | 0.024723657 | 0.037332223 | 0.014095892 | 0.195035196 |

Four distinct protected point-risk identities remain separate: weekly offshore_plus_domestic volatility MAE0.036469, weekly fixed_iv_rv expansion Brier0.152707, monthly GJR volatility MAE0.033179, monthly student_EGARCH expansion Brier0.172872. Point-risk probabilities do not supply complete OHLC support. V24 Student/GJR sign-path endpoint CRPS0.022693259 is not the V23 direct sign law0.022751. The V25 direct/VAR mixture is an endpoint-only mixture; no joint path is implied.

V25 sampling units are retained: rolling21 sampleSD for normalized daily location and endogenous SD feature, conditional GJR SD for noise; event thresholds use past5/past21 RMS. Withdrawn first-pass models are never loaded. Historical observations remain exposed. The raw close-to-close drawdown definition is unchanged; daily OHLC cannot identify intrabar ordering.

[Source custody](reproduction/v25-custody.csv) · [Endpoint laws](reproduction/endpoint-laws.npz) · [Exact keys/clocks](reproduction/endpoint-cases.csv.gz) · [All path projections](reproduction/path-cases.csv.gz) · [Receipt](reproduction/receipt.json)
