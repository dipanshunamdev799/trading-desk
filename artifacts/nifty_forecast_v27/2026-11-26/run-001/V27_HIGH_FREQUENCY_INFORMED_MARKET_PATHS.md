# V27 — High Frequency Informed Market Paths

**High-frequency or GIFT-informed starting states do not improve coherent market paths. Injecting them into the persistent Gaussian-EGARCH recursion makes monthly volatility, range and drawdown forecasts worse.** A geometric blend of the Gaussian and Realized-EGARCH states and a no-leverage ablation give small mixed changes, none interval-supported across metrics. All 265 origins reuse the exact V25 random panel; V26 Gaussian, Student and GJR paths regenerate byte-identically (795/795 hashes).

## Controlled ablation design

Every arm uses the same innovations, excursion donors, gap residuals and 1,024-path budget. P04–P07 change only the origin conditional variance:
- P04: Realized-EGARCH filtered state
- P05: geometric mean of the Gaussian and Realized-EGARCH states
- P06: one-step HF HAR state
- P07: one-step HF HAR + GIFT state (5 origins without a GIFT snapshot fall back to P06)

P08 changes only the leverage term. Range, drawdown, barrier and endpoint outcomes are scored on the same path support with uniform weights. Barrier first-passage is session-level only, and intrabar ordering is not claimed. Paths are not forced to share a future realized volatility.

## Joint path outcomes

| horizon | model | endpoint_crps | rv_crps | range_crps | range_cover80 | drawdown_crps | drawdown_cover80 | path_high_crps | path_low_crps | up_touch_brier | down_touch_brier | expansion_brier | variance_qlike |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | P01_Gaussian_EGARCH [V26] | 0.010960 | 0.026916 | 0.006645 | 0.735849 | 0.005757 | 0.792453 | 0.007571 | 0.007081 | 0.213450 | 0.232640 | 0.172050 | 0.362260 |
| 5 | P02_Student6_EGARCH [V26] | 0.010950 | 0.027730 | 0.006708 | 0.743396 | 0.005882 | 0.815094 | 0.007529 | 0.007157 | 0.212952 | 0.236039 | 0.172771 | 0.419032 |
| 5 | P03_Student6_GJR [V26] | 0.010991 | 0.029683 | 0.006212 | 0.800000 | 0.006038 | 0.766038 | 0.007292 | 0.007163 | 0.202131 | 0.240056 | 0.180859 | 0.410870 |
| 5 | P04_GaussEGARCH_RealEGARCH_state | 0.010920 | 0.028052 | 0.006151 | 0.781132 | 0.006021 | 0.754717 | 0.007183 | 0.007211 | 0.198523 | 0.241505 | 0.170609 | 0.365384 |
| 5 | P05_GaussEGARCH_geomean_G_RE_state | 0.010919 | 0.026728 | 0.006205 | 0.769811 | 0.005852 | 0.769811 | 0.007334 | 0.007105 | 0.205661 | 0.235830 | 0.168299 | 0.343021 |
| 5 | P06_GaussEGARCH_HFHAR_state | 0.010959 | 0.030194 | 0.006892 | 0.713208 | 0.006236 | 0.803774 | 0.007375 | 0.007449 | 0.206301 | 0.247817 | 0.178062 | 0.338703 |
| 5 | P07_GaussEGARCH_HFHAR_GIFT_state | 0.010942 | 0.031971 | 0.007990 | 0.679245 | 0.006389 | 0.807547 | 0.007457 | 0.007616 | 0.203746 | 0.245521 | 0.182239 | 0.352349 |
| 5 | P08_GaussEGARCH_no_leverage | 0.010894 | 0.026881 | 0.006633 | 0.724528 | 0.005756 | 0.762264 | 0.007556 | 0.007048 | 0.212866 | 0.232707 | 0.172368 | 0.361977 |
| 21 | P01_Gaussian_EGARCH [V26] | 0.024754 | 0.021846 | 0.013913 | 0.695853 | 0.013688 | 0.870968 | 0.012885 | 0.016971 | 0.130345 | 0.266851 | 0.151577 | 0.170057 |
| 21 | P02_Student6_EGARCH [V26] | 0.024907 | 0.024021 | 0.014916 | 0.691244 | 0.014268 | 0.870968 | 0.012766 | 0.017505 | 0.133268 | 0.274206 | 0.166967 | 0.209993 |
| 21 | P03_Student6_GJR [V26] | 0.024724 | 0.028213 | 0.014096 | 0.788018 | 0.014241 | 0.824885 | 0.012582 | 0.017206 | 0.130889 | 0.279518 | 0.195035 | 0.289476 |
| 21 | P04_GaussEGARCH_RealEGARCH_state | 0.024874 | 0.024240 | 0.013815 | 0.764977 | 0.013933 | 0.857143 | 0.012532 | 0.017179 | 0.124291 | 0.276809 | 0.182348 | 0.236529 |
| 21 | P05_GaussEGARCH_geomean_G_RE_state | 0.024776 | 0.022210 | 0.013492 | 0.746544 | 0.013710 | 0.866359 | 0.012612 | 0.017011 | 0.125923 | 0.271383 | 0.163840 | 0.190613 |
| 21 | P06_GaussEGARCH_HFHAR_state | 0.025140 | 0.027337 | 0.015840 | 0.654378 | 0.013882 | 0.861751 | 0.013657 | 0.017112 | 0.148520 | 0.274900 | 0.197776 | 0.220638 |
| 21 | P07_GaussEGARCH_HFHAR_GIFT_state | 0.025371 | 0.032458 | 0.018122 | 0.585253 | 0.014332 | 0.806452 | 0.014406 | 0.017321 | 0.160821 | 0.279079 | 0.229646 | 0.274957 |
| 21 | P08_GaussEGARCH_no_leverage | 0.024474 | 0.021745 | 0.013786 | 0.695853 | 0.013533 | 0.778802 | 0.012918 | 0.017090 | 0.137199 | 0.275768 | 0.146048 | 0.171587 |

## Paired gains vs P01 Gaussian EGARCH (block-21)

| horizon | model | endpoint_crps_gain_vs_P01 | endpoint_crps_lower | endpoint_crps_upper | rv_crps_gain_vs_P01 | rv_crps_lower | rv_crps_upper | range_crps_gain_vs_P01 | range_crps_lower | range_crps_upper | drawdown_crps_gain_vs_P01 | drawdown_crps_lower | drawdown_crps_upper |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | P01_Gaussian_EGARCH [V26] | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 5 | P02_Student6_EGARCH [V26] | 0.000009 | -0.000044 | 0.000074 | -0.000815 | -0.002318 | 0.000375 | -0.000062 | -0.000363 | 0.000231 | -0.000125 | -0.000392 | 0.000079 |
| 5 | P03_Student6_GJR [V26] | -0.000031 | -0.000176 | 0.000111 | -0.002768 | -0.009086 | 0.001771 | 0.000433 | -0.000068 | 0.000985 | -0.000281 | -0.001018 | 0.000246 |
| 5 | P04_GaussEGARCH_RealEGARCH_state | 0.000040 | -0.000043 | 0.000132 | -0.001136 | -0.006238 | 0.002560 | 0.000495 | 0.000026 | 0.001026 | -0.000264 | -0.000825 | 0.000113 |
| 5 | P05_GaussEGARCH_geomean_G_RE_state | 0.000040 | -0.000011 | 0.000099 | 0.000188 | -0.001859 | 0.001938 | 0.000441 | 0.000122 | 0.000845 | -0.000095 | -0.000359 | 0.000089 |
| 5 | P06_GaussEGARCH_HFHAR_state | 0.000001 | -0.000196 | 0.000260 | -0.003278 | -0.007272 | 0.000665 | -0.000247 | -0.001205 | 0.000813 | -0.000479 | -0.000945 | -0.000046 |
| 5 | P07_GaussEGARCH_HFHAR_GIFT_state | 0.000018 | -0.000225 | 0.000338 | -0.005056 | -0.009948 | -0.000558 | -0.001345 | -0.002726 | 0.000004 | -0.000632 | -0.001192 | -0.000074 |
| 5 | P08_GaussEGARCH_no_leverage | 0.000066 | -0.000046 | 0.000192 | 0.000034 | -0.000058 | 0.000120 | 0.000012 | -0.000016 | 0.000034 | 0.000001 | -0.000067 | 0.000076 |
| 21 | P01_Gaussian_EGARCH [V26] | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 21 | P02_Student6_EGARCH [V26] | -0.000153 | -0.000417 | 0.000077 | -0.002175 | -0.005536 | 0.000733 | -0.001003 | -0.002633 | 0.000540 | -0.000580 | -0.001712 | 0.000318 |
| 21 | P03_Student6_GJR [V26] | 0.000030 | -0.000601 | 0.000684 | -0.006366 | -0.015918 | 0.000639 | -0.000183 | -0.003164 | 0.002857 | -0.000554 | -0.002820 | 0.001389 |
| 21 | P04_GaussEGARCH_RealEGARCH_state | -0.000120 | -0.000554 | 0.000277 | -0.002394 | -0.007622 | 0.002330 | 0.000098 | -0.001871 | 0.002408 | -0.000245 | -0.001360 | 0.000887 |
| 21 | P05_GaussEGARCH_geomean_G_RE_state | -0.000022 | -0.000264 | 0.000211 | -0.000364 | -0.003239 | 0.002407 | 0.000420 | -0.000779 | 0.001873 | -0.000023 | -0.000608 | 0.000640 |
| 21 | P06_GaussEGARCH_HFHAR_state | -0.000386 | -0.000713 | -0.000036 | -0.005491 | -0.008990 | -0.001852 | -0.001927 | -0.003525 | -0.000252 | -0.000194 | -0.000951 | 0.000508 |
| 21 | P07_GaussEGARCH_HFHAR_GIFT_state | -0.000617 | -0.001055 | -0.000219 | -0.010612 | -0.017117 | -0.004859 | -0.004210 | -0.007163 | -0.001766 | -0.000645 | -0.001927 | 0.000731 |
| 21 | P08_GaussEGARCH_no_leverage | 0.000280 | -0.000587 | 0.001050 | 0.000101 | -0.000637 | 0.000740 | 0.000126 | -0.000047 | 0.000298 | 0.000154 | -0.000223 | 0.000512 |

## Inherited V26 range controls (unchanged, for reference)

| horizon | model | n | rv_crps | range_crps | range_cover80 | drawdown_crps | expansion_brier |
|---|---|---|---|---|---|---|---|
| 5 | fitted_location_Student_independent | 265 | 0.029417 | 0.006170 | 0.807547 | 0.006103 | 0.179915 |
| 5 | fitted_location_fixed_volatility | 265 | 0.027743 | 0.006147 | 0.750943 | 0.005932 | 0.183476 |
| 5 | fixed_external_state | 265 | 0.029102 | 0.006170 | 0.796226 | 0.006028 | 0.186456 |
| 5 | fixed_intraday_excursion_scale | 265 | 0.029114 | 0.006159 | 0.773585 | 0.006045 | 0.186318 |
| 5 | fixed_origin_location_joint_GJR | 265 | 0.029124 | 0.006159 | 0.784906 | 0.006028 | 0.186247 |
| 5 | independent_state_innovations | 265 | 0.029106 | 0.006193 | 0.792453 | 0.006047 | 0.186116 |
| 5 | joint_residual_contiguous_blocks | 265 | 0.029373 | 0.006232 | 0.781132 | 0.006098 | 0.184619 |
| 5 | mean_reverting_external_state | 265 | 0.029134 | 0.006208 | 0.777358 | 0.006083 | 0.186250 |
| 5 | no_intraday_excursions | 265 | 0.029114 | 0.007003 | 0.807547 | 0.006045 | 0.186318 |
| 5 | randomized_external_transition | 265 | 0.029083 | 0.006182 | 0.792453 | 0.006036 | 0.186228 |
| 5 | symmetric_joint_return | 265 | 0.029064 | 0.006198 | 0.781132 | 0.006036 | 0.185952 |
| 5 | unchanged_VAR | 265 | 0.029114 | 0.006191 | 0.784906 | 0.006045 | 0.186318 |
| 5 | zero_location_Gaussian_GJR | 265 | 0.029005 | 0.006214 | 0.769811 | 0.005948 | 0.184917 |
| 5 | zero_location_Student_GJR | 265 | 0.029683 | 0.006212 | 0.800000 | 0.006038 | 0.180859 |
| 5 | zero_location_fixed_volatility | 265 | 0.027809 | 0.006138 | 0.747170 | 0.005902 | 0.183369 |
| 5 | zero_location_joint_GJR | 265 | 0.029299 | 0.006221 | 0.769811 | 0.005985 | 0.186616 |
| 5 | zero_overnight_gap | 265 | 0.029114 | 0.006231 | 0.777358 | 0.006045 | 0.186318 |
| 21 | fitted_location_Student_independent | 217 | 0.027675 | 0.012984 | 0.811060 | 0.014592 | 0.192383 |
| 21 | fitted_location_fixed_volatility | 217 | 0.024058 | 0.013362 | 0.691244 | 0.014128 | 0.152663 |
| 21 | fixed_external_state | 217 | 0.027087 | 0.013119 | 0.764977 | 0.014099 | 0.196871 |
| 21 | fixed_intraday_excursion_scale | 217 | 0.026967 | 0.012758 | 0.769585 | 0.014351 | 0.195645 |
| 21 | fixed_origin_location_joint_GJR | 217 | 0.027142 | 0.013498 | 0.751152 | 0.014460 | 0.197752 |
| 21 | independent_state_innovations | 217 | 0.026956 | 0.012842 | 0.764977 | 0.014302 | 0.195895 |
| 21 | joint_residual_contiguous_blocks | 217 | 0.027522 | 0.013112 | 0.760369 | 0.014553 | 0.210202 |
| 21 | mean_reverting_external_state | 217 | 0.027137 | 0.012906 | 0.788018 | 0.014740 | 0.196831 |
| 21 | no_intraday_excursions | 217 | 0.026967 | 0.014025 | 0.811060 | 0.014351 | 0.195645 |
| 21 | randomized_external_transition | 217 | 0.026949 | 0.012777 | 0.778802 | 0.014424 | 0.195967 |
| 21 | symmetric_joint_return | 217 | 0.026797 | 0.012743 | 0.769585 | 0.014194 | 0.194135 |
| 21 | unchanged_VAR | 217 | 0.026967 | 0.012909 | 0.764977 | 0.014351 | 0.195645 |
| 21 | zero_location_Gaussian_GJR | 217 | 0.026964 | 0.013725 | 0.751152 | 0.013776 | 0.192906 |
| 21 | zero_location_Student_GJR | 217 | 0.028213 | 0.014096 | 0.788018 | 0.014241 | 0.195035 |
| 21 | zero_location_fixed_volatility | 217 | 0.024260 | 0.013362 | 0.663594 | 0.014098 | 0.155234 |
| 21 | zero_location_joint_GJR | 217 | 0.027471 | 0.013868 | 0.751152 | 0.013920 | 0.197432 |
| 21 | zero_overnight_gap | 217 | 0.026967 | 0.013217 | 0.806452 | 0.014351 | 0.195645 |

Mechanism: P06/P07 states track the next session, which is about half overnight-gap variance with little persistence (Report 6). Under b ≈ 0.98 a one-day shock in the state decays over weeks, inflating monthly RV and range forecasts (P07 monthly range coverage 0.585). Better daily measurement must enter a persistent model through a component that is itself persistent.
