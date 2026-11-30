# V28 — Cross Asset And Component Risk Paths

## Executive Summary

All jointly reported endpoint/RV/range/drawdown/barrier metrics use the same 1,024 OHLC scenarios and equal weights at each origin. Fast decay limits the damage of a transient state, but does not establish superiority to the strongest protected endpoint/risk references. The no-leverage arm remains a prior exposed ablation.

| horizon | model | n | endpoint_brier | endpoint_crps | rv_crps | range_crps | range_cover80 | drawdown_crps | drawdown_cover80 | up_touch_brier | down_touch_brier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | CONSTANT_multiplier_HF | 265 | 0.256504 | 0.010986 | 0.030763 | 0.007094 | 0.686792 | 0.006246 | 0.800000 | 0.212632 | 0.248735 |
| 5 | DELAYED_HF5_rho05 | 265 | 0.255615 | 0.011030 | 0.029212 | 0.006952 | 0.724528 | 0.005856 | 0.800000 | 0.220713 | 0.235561 |
| 5 | FIXED_first_session_HF | 265 | 0.256305 | 0.010942 | 0.026879 | 0.006596 | 0.747170 | 0.005810 | 0.796226 | 0.212053 | 0.235615 |
| 5 | Gaussian_EGARCH | 265 | 0.256504 | 0.010960 | 0.026916 | 0.006645 | 0.735849 | 0.005757 | 0.792453 | 0.213450 | 0.232640 |
| 5 | NO_LEVERAGE_exposed_ablation | 265 | 0.252343 | 0.010894 | 0.026881 | 0.006633 | 0.724528 | 0.005756 | 0.762264 | 0.212866 | 0.232707 |
| 5 | RANDOM_past_HF_rho05 | 265 | 0.255953 | 0.011018 | 0.028456 | 0.007070 | 0.716981 | 0.005796 | 0.807547 | 0.219721 | 0.235305 |
| 5 | Student6_EGARCH | 265 | 0.256016 | 0.010950 | 0.027730 | 0.006708 | 0.743396 | 0.005882 | 0.815094 | 0.212952 | 0.236039 |
| 5 | Student6_GJR | 265 | 0.254565 | 0.010991 | 0.029683 | 0.006212 | 0.800000 | 0.006038 | 0.766038 | 0.202131 | 0.240056 |
| 5 | TRANS_GIFT_rho05 | 265 | 0.256541 | 0.010902 | 0.026876 | 0.006747 | 0.732075 | 0.005880 | 0.803774 | 0.207834 | 0.234501 |
| 5 | TRANS_HF_past_AR | 265 | 0.256450 | 0.010937 | 0.027228 | 0.006547 | 0.724528 | 0.005889 | 0.803774 | 0.210518 | 0.237667 |
| 5 | TRANS_HF_rho05 | 265 | 0.256456 | 0.010941 | 0.027261 | 0.006567 | 0.724528 | 0.005880 | 0.803774 | 0.211084 | 0.237466 |
| 5 | TRANS_HF_rho08 | 265 | 0.256573 | 0.010950 | 0.028438 | 0.006684 | 0.724528 | 0.006022 | 0.796226 | 0.210610 | 0.241670 |
| 5 | V27_persistent_GIFT | 265 | 0.256528 | 0.010942 | 0.031971 | 0.007990 | 0.679245 | 0.006389 | 0.807547 | 0.203746 | 0.245521 |
| 5 | V27_persistent_HFHAR | 265 | 0.256646 | 0.010959 | 0.030194 | 0.006892 | 0.713208 | 0.006236 | 0.803774 | 0.206301 | 0.247817 |
| 5 | constant_persistent_state | 265 | 0.252405 | 0.010897 | 0.027008 | 0.006720 | 0.686792 | 0.005757 | 0.762264 | 0.213658 | 0.231663 |
| 5 | ordinary_GARCH | 265 | 0.252427 | 0.010947 | 0.030650 | 0.006640 | 0.766038 | 0.006367 | 0.743396 | 0.196055 | 0.249556 |
| 5 | raw_IV | 265 | 0.252391 | 0.010780 | 0.025825 | 0.005818 | 0.784906 | 0.005965 | 0.769811 | 0.191564 | 0.241136 |
| 21 | CONSTANT_multiplier_HF | 217 | 0.259902 | 0.025299 | 0.029922 | 0.016853 | 0.631336 | 0.014106 | 0.847926 | 0.156544 | 0.277504 |
| 21 | DELAYED_HF5_rho05 | 217 | 0.259410 | 0.024779 | 0.022123 | 0.013946 | 0.695853 | 0.013591 | 0.870968 | 0.132678 | 0.266409 |
| 21 | FIXED_first_session_HF | 217 | 0.259940 | 0.024765 | 0.021987 | 0.013946 | 0.700461 | 0.013663 | 0.870968 | 0.131272 | 0.266572 |
| 21 | Gaussian_EGARCH | 217 | 0.259902 | 0.024754 | 0.021846 | 0.013913 | 0.695853 | 0.013688 | 0.870968 | 0.130345 | 0.266851 |
| 21 | NO_LEVERAGE_exposed_ablation | 217 | 0.248661 | 0.024474 | 0.021745 | 0.013786 | 0.695853 | 0.013533 | 0.778802 | 0.137199 | 0.275768 |
| 21 | RANDOM_past_HF_rho05 | 217 | 0.259719 | 0.024781 | 0.021991 | 0.014026 | 0.695853 | 0.013644 | 0.875576 | 0.132978 | 0.265941 |
| 21 | Student6_EGARCH | 217 | 0.257124 | 0.024907 | 0.024021 | 0.014916 | 0.691244 | 0.014268 | 0.870968 | 0.133268 | 0.274206 |
| 21 | Student6_GJR | 217 | 0.252780 | 0.024724 | 0.028213 | 0.014096 | 0.788018 | 0.014241 | 0.824885 | 0.130889 | 0.279518 |
| 21 | TRANS_GIFT_rho05 | 217 | 0.259344 | 0.024789 | 0.022311 | 0.014073 | 0.686636 | 0.013642 | 0.866359 | 0.133043 | 0.267292 |
| 21 | TRANS_HF_past_AR | 217 | 0.259761 | 0.024783 | 0.022171 | 0.014010 | 0.695853 | 0.013653 | 0.870968 | 0.132167 | 0.267422 |
| 21 | TRANS_HF_rho05 | 217 | 0.259679 | 0.024778 | 0.022134 | 0.013985 | 0.695853 | 0.013649 | 0.870968 | 0.131931 | 0.267140 |
| 21 | TRANS_HF_rho08 | 217 | 0.259803 | 0.024827 | 0.022743 | 0.014178 | 0.700461 | 0.013630 | 0.875576 | 0.134703 | 0.268198 |
| 21 | V27_persistent_GIFT | 217 | 0.259919 | 0.025371 | 0.032458 | 0.018122 | 0.585253 | 0.014332 | 0.806452 | 0.160821 | 0.279079 |
| 21 | V27_persistent_HFHAR | 217 | 0.259883 | 0.025140 | 0.027337 | 0.015840 | 0.654378 | 0.013882 | 0.861751 | 0.148520 | 0.274900 |
| 21 | constant_persistent_state | 217 | 0.248900 | 0.024615 | 0.025453 | 0.015572 | 0.617512 | 0.014333 | 0.746544 | 0.140269 | 0.283840 |
| 21 | ordinary_GARCH | 217 | 0.248798 | 0.024667 | 0.029353 | 0.015724 | 0.649770 | 0.014656 | 0.783410 | 0.143246 | 0.301812 |
| 21 | raw_IV | 217 | 0.248499 | 0.025242 | 0.029345 | 0.017454 | 0.543779 | 0.015423 | 0.668203 | 0.137413 | 0.314759 |

Future currencies, rates, commodities, macro releases and HF observations are **excluded as observed future inputs**. The slow latent volatility follows its simulated recursion; the known transient multiplier follows its declared decay. This is a conditional risk experiment rather than a jointly estimated macroeconomic scenario system. Paths retain overnight and regular-session OHLC increments inherited from the same historical donor library; no precise separately estimated future overnight/intraday dependence model is claimed. Intrabar first-passage ordering is unknown.

Independent domestic, sign-reweighted, contiguous/symmetric and fixed-excursion controls are reproduced below from their preserved matched casebooks. Architecture/source clocks remain those of each named reference; they are cross-family comparisons, while attribution to decay uses only the controlled Gaussian family.

| horizon | model | n | terminal_crps | rv_crps | range_crps | range_cover80 | drawdown_crps |
|---|---|---|---|---|---|---|---|
| 5 | V24_constant_vol_diffusion_unchanged | 265 | 0.010730 | 0.025826 | 0.006006 | 0.739623 | 0.006034 |
| 5 | V24_constant_vol_diffusion_v23_shape | 265 | 0.010110 | 0.025802 | 0.005995 | 0.735849 | 0.005822 |
| 5 | V24_india_independent_days_unchanged | 265 | 0.010722 | 0.025687 | 0.005972 | 0.758491 | 0.006047 |
| 5 | V24_india_independent_days_v23_shape | 265 | 0.010097 | 0.025868 | 0.005994 | 0.754717 | 0.005841 |
| 5 | V24_student_t_gjr_same_anchor_unchanged | 265 | 0.010739 | 0.025806 | 0.005960 | 0.815094 | 0.006044 |
| 5 | V24_student_t_gjr_same_anchor_v23_shape | 265 | 0.010120 | 0.025809 | 0.005966 | 0.818868 | 0.005824 |
| 5 | V25_state_fitted_var_gjr | 265 | 0.010937 | 0.029114 | 0.006191 | 0.784906 | 0.006045 |
| 5 | V25_zero_egarch_student | 265 | 0.010950 | 0.027730 | 0.006708 | 0.743396 | 0.005882 |
| 5 | V25_zero_gjr_student | 265 | 0.010991 | 0.029683 | 0.006212 | 0.800000 | 0.006038 |
| 21 | V24_constant_vol_diffusion_unchanged | 217 | 0.024745 | 0.025522 | 0.013713 | 0.705069 | 0.013828 |
| 21 | V24_constant_vol_diffusion_v23_shape | 217 | 0.022774 | 0.025523 | 0.013683 | 0.709677 | 0.013455 |
| 21 | V24_india_independent_days_unchanged | 217 | 0.024718 | 0.025013 | 0.013646 | 0.709677 | 0.013849 |
| 21 | V24_india_independent_days_v23_shape | 217 | 0.022830 | 0.025136 | 0.013633 | 0.714286 | 0.013544 |
| 21 | V24_student_t_gjr_same_anchor_unchanged | 217 | 0.024817 | 0.024288 | 0.013800 | 0.801843 | 0.014029 |
| 21 | V24_student_t_gjr_same_anchor_v23_shape | 217 | 0.022693 | 0.024538 | 0.013817 | 0.801843 | 0.013649 |
| 21 | V25_state_fitted_var_gjr | 217 | 0.025091 | 0.026967 | 0.012909 | 0.764977 | 0.014351 |
| 21 | V25_zero_egarch_student | 217 | 0.024907 | 0.024021 | 0.014916 | 0.691244 | 0.014268 |
| 21 | V25_zero_gjr_student | 217 | 0.024724 | 0.028213 | 0.014096 | 0.788018 | 0.014241 |
| 5 | fitted_location_Student_independent | 265 | 0.010970 | 0.029417 | 0.006170 | 0.807547 | 0.006103 |
| 5 | fixed_intraday_excursion_scale | 265 | 0.010937 | 0.029114 | 0.006159 | 0.773585 | 0.006045 |
| 5 | joint_residual_contiguous_blocks | 265 | 0.011049 | 0.029373 | 0.006232 | 0.781132 | 0.006098 |
| 5 | symmetric_joint_return | 265 | 0.010964 | 0.029064 | 0.006198 | 0.781132 | 0.006036 |
| 21 | fitted_location_Student_independent | 217 | 0.024995 | 0.027675 | 0.012984 | 0.811060 | 0.014592 |
| 21 | fixed_intraday_excursion_scale | 217 | 0.025091 | 0.026967 | 0.012758 | 0.769585 | 0.014351 |
| 21 | joint_residual_contiguous_blocks | 217 | 0.027008 | 0.027522 | 0.013112 | 0.760369 | 0.014553 |
| 21 | symmetric_joint_return | 217 | 0.025090 | 0.026797 | 0.012743 | 0.769585 | 0.014194 |

The novel controlled contrast holds its innovation and excursion library fixed instead of claiming an economic gain while changing donors. [Inherited complete control rows](comparison/inherited-path-controls.csv), [complete path recipes/hashes](risk/path-hashes.csv), [states](risk/origin-states.csv), [full RV laws](risk/rv-laws.npz), [all joint scores](risk/path-cases.csv.gz), [old path controls](../../../nifty_forecast_v27/2026-11-26/run-001/V27_HIGH_FREQUENCY_INFORMED_MARKET_PATHS.md).
