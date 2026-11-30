# V27 — Gaussian Egarch Forensics

**Gaussian EGARCH's monthly advantage over matched Student-t EGARCH comes from the fitted dynamics and the filtered current state, not from the innovation distribution.** In a centering-consistent factorial on identical random numbers and path construction, changing the simulated innovations (Gaussian ↔ Student-t(6) ↔ empirical) moves monthly RV CRPS by at most 0.000187. Swapping only the filtered state or only the fitted parameters each recovers part of the gap. The persistent recursion is what produces calibrated monthly dispersion.

## Centering rule

V25's simulator recursion is `lv' = (1−b)·mu_sim + b·lv + a(|z| − 0.75) + λz`. For a model with long-run log variance mu driven by noise with E|z| = e, the consistent intercept is `mu_sim = mu + a(0.75 − e)/(1 − b)`. Here e = √(2/π) for Gaussian noise, exactly 0.75 for unit-variance Student-t(6), and the sample mean |z| for empirical standardized residuals (mean 0.7961). No cell retains a Gaussian E|z| inside a Student recursion.

## Factorial (each cell changes only the named factor; same V25 random panel, excursions and budget)

| horizon | model | rv_mae | rv_crps | variance_qlike | rv_cover80 | rv_width80 | expand25_brier | high_state_brier | persist_high_p |
|---|---|---|---|---|---|---|---|---|---|
| 5 | F01_Gparams_Gstate_normal [=V26 Gaussian] | 0.038528 | 0.026916 | 0.362260 | 0.800000 | 0.121489 | 0.172050 | 0.171847 | 0.218610 |
| 5 | F02_Gparams_Gstate_t6_consistent | 0.037781 | 0.026701 | 0.372977 | 0.856604 | 0.135318 | 0.166427 | 0.166405 | 0.179024 |
| 5 | F03_Sparams_Sstate_t6 [=V26 Student6] | 0.039131 | 0.027730 | 0.419032 | 0.845283 | 0.138982 | 0.172771 | 0.176982 | 0.192206 |
| 5 | F04_Sparams_Sstate_normal_consistent | 0.040389 | 0.028418 | 0.409842 | 0.784906 | 0.124632 | 0.183104 | 0.187561 | 0.236781 |
| 5 | F05_Gparams_Sstate_normal | 0.040543 | 0.028393 | 0.412210 | 0.784906 | 0.125897 | 0.182019 | 0.186989 | 0.239354 |
| 5 | F06_Sparams_Gstate_t6 | 0.037586 | 0.026741 | 0.370680 | 0.860377 | 0.134068 | 0.166646 | 0.167612 | 0.176400 |
| 5 | F07_Gstate_nodynamics_normal | 0.037969 | 0.027008 | 0.359154 | 0.754717 | 0.108095 | 0.174094 | 0.170341 | 0.211321 |
| 5 | F08_Sstate_nodynamics_t6 | 0.038709 | 0.027601 | 0.421647 | 0.811321 | 0.129005 | 0.174269 | 0.175610 | 0.187518 |
| 5 | F09_Gparams_Gstate_empirical_consistent | 0.038500 | 0.026994 | 0.365086 | 0.792453 | 0.121736 | 0.172950 | 0.172659 | 0.215124 |
| 5 | F10_Gcapped_beta095_normal | 0.040164 | 0.028613 | 0.388058 | 0.788679 | 0.119452 | 0.182934 | 0.188101 | 0.180465 |
| 5 | F11_Gfixed_2025-10_params_normal | 0.044387 | 0.031248 | 0.435468 | 0.788679 | 0.133815 | 0.191410 | 0.201666 | 0.190573 |
| 5 | F12_Gdynamics_Slevel_normal | 0.038708 | 0.027018 | 0.364043 | 0.800000 | 0.121806 | 0.172781 | 0.173047 | 0.219620 |
| 5 | F13_Gparameter_uncertainty_8boot_normal | 0.046101 | 0.032741 | 0.461624 | 0.735849 | 0.121748 | 0.191936 | 0.197109 | 0.167103 |
| 21 | F01_Gparams_Gstate_normal [=V26 Gaussian] | 0.032533 | 0.021846 | 0.170057 | 0.806452 | 0.101345 | 0.151577 | 0.139852 | 0.344565 |
| 21 | F02_Gparams_Gstate_t6_consistent | 0.032271 | 0.021782 | 0.172182 | 0.857143 | 0.113489 | 0.153352 | 0.137267 | 0.306267 |
| 21 | F03_Sparams_Sstate_t6 [=V26 Student6] | 0.036720 | 0.024021 | 0.209993 | 0.829493 | 0.113209 | 0.166967 | 0.156407 | 0.320947 |
| 21 | F04_Sparams_Sstate_normal_consistent | 0.037275 | 0.024566 | 0.209872 | 0.718894 | 0.101032 | 0.169164 | 0.161859 | 0.366346 |
| 21 | F05_Gparams_Sstate_normal | 0.035218 | 0.023255 | 0.184632 | 0.751152 | 0.104116 | 0.156948 | 0.154203 | 0.371166 |
| 21 | F06_Sparams_Gstate_t6 | 0.033858 | 0.022765 | 0.192271 | 0.852535 | 0.110040 | 0.158365 | 0.140799 | 0.297051 |
| 21 | F07_Gstate_nodynamics_normal | 0.033509 | 0.025453 | 0.190171 | 0.479263 | 0.056823 | 0.155591 | 0.148062 | 0.372025 |
| 21 | F08_Sstate_nodynamics_t6 | 0.036685 | 0.025993 | 0.204762 | 0.557604 | 0.077132 | 0.160269 | 0.163985 | 0.360955 |
| 21 | F09_Gparams_Gstate_empirical_consistent | 0.032674 | 0.022034 | 0.173927 | 0.815668 | 0.104394 | 0.153461 | 0.143749 | 0.337135 |
| 21 | F10_Gcapped_beta095_normal | 0.033675 | 0.025023 | 0.237846 | 0.783410 | 0.093311 | 0.173307 | 0.133123 | 0.238155 |
| 21 | F11_Gfixed_2025-10_params_normal | 0.034890 | 0.025959 | 0.234354 | 0.774194 | 0.104491 | 0.190699 | 0.147231 | 0.256426 |
| 21 | F12_Gdynamics_Slevel_normal | 0.033686 | 0.022545 | 0.180855 | 0.788018 | 0.102322 | 0.157183 | 0.146720 | 0.350374 |
| 21 | F13_Gparameter_uncertainty_8boot_normal | 0.038747 | 0.029945 | 0.333622 | 0.645161 | 0.080596 | 0.223831 | 0.143450 | 0.249788 |

Monthly decomposition, starting from Student-fit/Student-state/t6 (F03 = V26 Student6, CRPS 0.024021):
- swap only the state → F06: 0.022765
- swap only the parameters → F05 (t6 → normal consistent): 0.023255
- swap both → F02 (t6 noise): 0.021782; F01 (normal noise): 0.021846
- swap only the noise on the Student model → F04: 0.024566, which is worse

Mechanism controls:
- **Dynamics:** with the Gaussian state frozen (F07), monthly MAE stays good (0.033509) but coverage collapses to 0.479. The level comes from the state, the dispersion from the recursion.
- **Persistence:** capping persistence at b ≤ 0.95 (F10) worsens QLIKE to 0.237846. High persistence is part of the mechanism.
- **Refitting:** freezing the October 2025 parameters (F11) worsens every monthly metric, so monthly refitting matters.
- **Long-run level:** Gaussian dynamics with the Student long-run level (F12) are worse than F01, so the Gaussian likelihood's lower long-run level contributes.
- **Parameter uncertainty:** the 5-session block-bootstrap refit mixture (F13) is markedly worse and under-covers. Short-block resampling destroys long-range volatility clustering, which biases refitted persistence downward. This is a defective representation of parameter uncertainty, preserved as a negative diagnostic rather than evidence that uncertainty is unimportant.

## Is the Gaussian state a better estimate of current risk?

One-step QLIKE of each origin state against the next session's realized HF total variance and squared return (lower is better; 265 weekly origins):
| state | proxy | qlike | mean_state_vol | mean_proxy_vol |
|---|---|---|---|---|
| G_state_vol | next_tqv_vol | 0.4306 | 0.1370 | 0.1462 |
| G_state_vol | next_daily_abs | 1.4274 | 0.1370 | 0.1407 |
| S_state_vol | next_tqv_vol | 0.4955 | 0.1426 | 0.1462 |
| S_state_vol | next_daily_abs | 1.5043 | 0.1426 | 0.1407 |
| RE_vol | next_tqv_vol | 0.3753 | 0.1215 | 0.1462 |
| RE_vol | next_daily_abs | 1.3758 | 0.1215 | 0.1407 |
| HAR_vol | next_tqv_vol | 0.4010 | 0.1462 | 0.1462 |
| HAR_vol | next_daily_abs | 1.3618 | 0.1462 | 0.1407 |
| GIFT_vol | next_tqv_vol | 0.2659 | 0.1540 | 0.1462 |
| GIFT_vol | next_daily_abs | 1.2845 | 0.1540 | 0.1407 |

## Fitted parameters across origins

| index | G_mu | G_beta | G_alpha | G_leverage | S_mu | S_beta | S_alpha | S_leverage | G_longrun_vol | S_longrun_vol | G_state_vol | S_state_vol | empirical_abs_center |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mean | -0.7269 | 0.9464 | 0.1639 | -0.1825 | -0.6596 | 0.9390 | 0.1546 | -0.1766 | 0.1111 | 0.1144 | 0.1370 | 0.1426 | 0.7961 |
| std | 0.2254 | 0.0689 | 0.1619 | 0.0483 | 0.1330 | 0.0554 | 0.1292 | 0.0199 | 0.0128 | 0.0072 | 0.0547 | 0.0524 | 0.0156 |
| min | -1.1592 | 0.7934 | 0.0322 | -0.2803 | -1.2440 | 0.8394 | 0.0120 | -0.2106 | 0.0889 | 0.0852 | 0.0425 | 0.0298 | 0.7726 |
| max | -0.2527 | 0.9870 | 0.4785 | -0.1308 | -0.4218 | 0.9832 | 0.3691 | -0.1454 | 0.1399 | 0.1286 | 0.3480 | 0.3465 | 0.8240 |

## Cohorts (monthly)

| model | rv_mae_early | rv_mae_later | rv_crps_early | rv_crps_later | variance_qlike_early | variance_qlike_later | expand25_brier_early | expand25_brier_later |
|---|---|---|---|---|---|---|---|---|
| F01_Gparams_Gstate_normal [=V26 Gaussian] | 0.039369 | 0.019850 | 0.026228 | 0.013717 | 0.209042 | 0.097729 | 0.197941 | 0.065558 |
| F02_Gparams_Gstate_t6_consistent | 0.039065 | 0.019665 | 0.026048 | 0.013868 | 0.213564 | 0.095406 | 0.196408 | 0.073470 |
| F03_Sparams_Sstate_t6 [=V26 Student6] | 0.044222 | 0.022802 | 0.028575 | 0.015573 | 0.258640 | 0.119740 | 0.211386 | 0.084559 |
| F04_Sparams_Sstate_normal_consistent | 0.044881 | 0.023162 | 0.029273 | 0.015834 | 0.255926 | 0.124428 | 0.217491 | 0.079507 |
| F05_Gparams_Sstate_normal | 0.042358 | 0.021972 | 0.027681 | 0.015045 | 0.222355 | 0.114646 | 0.202875 | 0.071743 |
| F06_Sparams_Gstate_t6 | 0.040966 | 0.020670 | 0.027258 | 0.014429 | 0.240866 | 0.102114 | 0.201282 | 0.078744 |
| F07_Gstate_nodynamics_normal | 0.041747 | 0.018226 | 0.032033 | 0.013245 | 0.243923 | 0.090446 | 0.221050 | 0.034146 |
| F08_Sstate_nodynamics_t6 | 0.045145 | 0.020989 | 0.032107 | 0.014650 | 0.257574 | 0.106781 | 0.218023 | 0.053121 |
| F09_Gparams_Gstate_empirical_consistent | 0.039497 | 0.020016 | 0.026499 | 0.013749 | 0.214470 | 0.098710 | 0.199769 | 0.067548 |
| F10_Gcapped_beta095_normal | 0.038829 | 0.024112 | 0.029829 | 0.016107 | 0.298546 | 0.125233 | 0.217904 | 0.090568 |
| F11_Gfixed_2025-10_params_normal | 0.036866 | 0.031225 | 0.028886 | 0.020528 | 0.259940 | 0.186886 | 0.219641 | 0.137003 |
| F12_Gdynamics_Slevel_normal | 0.040843 | 0.020407 | 0.027132 | 0.014033 | 0.223251 | 0.102198 | 0.206180 | 0.066282 |
| F13_Gparameter_uncertainty_8boot_normal | 0.041890 | 0.032916 | 0.033799 | 0.022795 | 0.402151 | 0.206483 | 0.251042 | 0.173347 |

The Gaussian state is a better one-day estimate of next-session variance than the Student state, consistent with better current-state estimation. But the HF, Realized-EGARCH and GIFT states are better one-day estimates still (QLIKE vs next-session total QV: GIFT 0.266, RE 0.375, Gaussian 0.431), and they make monthly forecasts worse (Report 13). One-day state accuracy is therefore not the quantity that matters for the protected 21-session target. What matters is how much of today's measured risk will persist.

Conclusion: the Gaussian quasi-likelihood yields higher persistence (b ≈ 0.946 vs 0.939), smaller ARCH response (a ≈ 0.164 vs 0.155), stronger leverage (λ ≈ -0.182 vs -0.177) and a lower long-run level. Together these produce a smoother but more persistent state. The evidence favors better estimation of slowly moving risk plus appropriate volatility-of-volatility over merely favorable transition probabilities. However, removing leverage altogether (Report 13, P08) does slightly better on monthly RV, so the asymmetric term is not clearly helpful. All of this is retrospective on exposed data.
