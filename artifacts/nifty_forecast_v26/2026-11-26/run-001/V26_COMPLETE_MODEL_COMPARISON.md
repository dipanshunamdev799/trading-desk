# V26 — Complete Model Comparison

## Executive Summary

No universalV26 champion is established. Gaussian EGARCH and some simple risk controls have favorable risk point estimates;protected direct endpoint models remain the reference for direction/distributions. The twelve leaderboards keep objectives, units, clocks and original populations separate. The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation, bootstrap or extra forecast row creates independent market evidence.

| horizon | model | n | disjoint_n | brier | crps | auc | log_loss | mae | rmse | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | stack_risk_only | 265 | 53 | 0.217366 | 0.010177 | 0.700999 | 0.626247 | 0.014311 | 0.020330 | 0.815094 | 0.045234 |
| 5 | stack_geometry_magnitude | 265 | 53 | 0.217856 | 0.010073 | 0.705273 | 0.626211 | 0.014151 | 0.019995 | 0.800000 | 0.044611 |
| 5 | scheduled_ordinary_position | 265 | 53 | 0.218070 | 0.010113 | 0.698574 | 0.625423 | 0.014243 | 0.020102 | 0.818868 | 0.045417 |
| 5 | V23_direction | 265 | 53 | 0.218097 | 0.010116 | 0.703540 | 0.626754 | 0.014181 | 0.020064 | 0.822642 | 0.045790 |
| 5 | direct_sign_joint | 265 | 53 | 0.218097 | 0.010717 | 0.703540 | 0.626754 | 0.014431 | 0.020081 | 0.818868 | 0.052661 |
| 5 | scheduled_protected_parent | 265 | 53 | 0.218097 | 0.010116 | 0.703540 | 0.626754 | 0.014181 | 0.020064 | 0.822642 | 0.045790 |
| 5 | scheduled_schedule_additive | 265 | 53 | 0.218401 | 0.010112 | 0.698978 | 0.626476 | 0.014228 | 0.020124 | 0.815094 | 0.045349 |
| 5 | scheduled_ordinary_calendar | 265 | 53 | 0.218644 | 0.010132 | 0.696783 | 0.628201 | 0.014232 | 0.020154 | 0.822642 | 0.045430 |
| 5 | scheduled_schedule_position_interaction | 265 | 53 | 0.219242 | 0.010129 | 0.698285 | 0.628543 | 0.014276 | 0.020072 | 0.818868 | 0.045395 |
| 5 | V23_distribution | 265 | 53 | 0.220248 | 0.010090 | 0.701923 | 0.631442 | 0.014264 | 0.020008 | 0.830189 | 0.045829 |
| 5 | V24_distribution | 265 | 53 | 0.222114 | 0.010072 | 0.696754 | 0.634834 | 0.014264 | 0.020008 | 0.803774 | 0.041841 |
| 5 | stack_geometry | 265 | 53 | 0.222578 | 0.010220 | 0.685984 | 0.636638 | 0.014292 | 0.020355 | 0.815094 | 0.045697 |
| 5 | V25_direct75_VAR25 | 265 | 53 | 0.222953 | 0.010064 | 0.707496 | 0.637508 | 0.014172 | 0.019741 | 0.833962 | 0.046195 |
| 5 | V18_corporate | 265 | 53 | 0.223481 | 0.010318 | 0.682952 | 0.637789 | 0.014567 | 0.020797 | 0.818868 | 0.045700 |
| 5 | V14_direct | 265 | 53 | 0.228529 | 0.010457 | 0.685609 | 0.648943 | 0.014842 | 0.020794 | 0.826415 | 0.045780 |
| 5 | H03_fitted_location_fixed_volatility | 265 | 53 | 0.246995 | 0.010852 | 0.568982 | 0.686574 | 0.015023 | 0.020382 | 0.762264 | 0.045975 |
| 5 | H03_zero_location_fixed_volatility | 265 | 53 | 0.249758 | 0.010887 | 0.506064 | 0.692662 | 0.015062 | 0.020502 | 0.766038 | 0.045325 |
| 5 | neutral_0855_carried | 265 | 53 | 0.250000 | 0.011089 | 0.500000 | 0.693147 | 0.015072 | 0.020528 | 0.777358 | 0.043170 |
| 5 | H03_fixed_intraday_excursion_scale | 265 | 53 | 0.250287 | 0.010937 | 0.573256 | 0.693524 | 0.015026 | 0.020388 | 0.747170 | 0.044145 |
| 5 | H03_no_intraday_excursions | 265 | 53 | 0.250287 | 0.010937 | 0.573256 | 0.693524 | 0.015026 | 0.020388 | 0.747170 | 0.044145 |
| 5 | H03_unchanged_VAR | 265 | 53 | 0.250287 | 0.010937 | 0.573256 | 0.693524 | 0.015026 | 0.020388 | 0.747170 | 0.044145 |
| 5 | H03_zero_overnight_gap | 265 | 53 | 0.250287 | 0.010937 | 0.573256 | 0.693524 | 0.015026 | 0.020388 | 0.747170 | 0.044145 |
| 5 | H03_independent_state_innovations | 265 | 53 | 0.250485 | 0.010938 | 0.569329 | 0.693862 | 0.015032 | 0.020398 | 0.762264 | 0.044694 |
| 5 | H03_fixed_external_state | 265 | 53 | 0.250860 | 0.010905 | 0.571610 | 0.693857 | 0.015034 | 0.020282 | 0.754717 | 0.044439 |
| 5 | H03_randomized_external_transition | 265 | 53 | 0.251314 | 0.010943 | 0.561504 | 0.695350 | 0.015063 | 0.020392 | 0.762264 | 0.044698 |
| 5 | H03_fixed_origin_location_joint_GJR | 265 | 53 | 0.251828 | 0.010912 | 0.571177 | 0.696191 | 0.015082 | 0.020284 | 0.754717 | 0.043580 |
| 5 | H03_symmetric_joint_return | 265 | 53 | 0.251830 | 0.010964 | 0.564680 | 0.696864 | 0.015082 | 0.020462 | 0.766038 | 0.044700 |
| 5 | H03_zero_location_joint_GJR | 265 | 53 | 0.251941 | 0.010949 | 0.514495 | 0.697031 | 0.015069 | 0.020519 | 0.766038 | 0.043511 |
| 5 | H04_fixed75IV25 RMS_Student 6 | 265 | 53 | 0.252391 | 0.010841 | 0.415165 | 0.697932 | 0.015130 | 0.020586 | 0.781132 | 0.046069 |
| 5 | H04_raw_IV_Student 6 | 265 | 53 | 0.252391 | 0.010780 | 0.415165 | 0.697932 | 0.015140 | 0.020590 | 0.792453 | 0.046383 |
| 5 | H03_fitted_location_Student_independent | 265 | 53 | 0.252487 | 0.010970 | 0.560897 | 0.698297 | 0.015083 | 0.020481 | 0.747170 | 0.043318 |
| 5 | H03_joint_residual_contiguous_blocks | 265 | 53 | 0.252836 | 0.011049 | 0.566153 | 0.699669 | 0.015142 | 0.020613 | 0.716981 | 0.043446 |
| 5 | breadth_joint | 265 | 53 | 0.253546 | 0.011494 | 0.471356 | 0.700271 | 0.015353 | 0.021097 | 0.811321 | 0.055824 |
| 5 | conservative_path_mixture | 265 | 53 | 0.254474 | 0.011041 | 0.418688 | 0.702109 | 0.015208 | 0.020748 | 0.758491 | 0.044999 |
| 5 | zero_gjr_control | 265 | 53 | 0.254565 | 0.010991 | 0.418688 | 0.702294 | 0.015146 | 0.020596 | 0.750943 | 0.042094 |
| 5 | H03_zero_location_Student_GJR | 265 | 53 | 0.254565 | 0.010991 | 0.418688 | 0.702294 | 0.015146 | 0.020596 | 0.750943 | 0.042094 |
| 5 | H04_Student6_GJR | 265 | 53 | 0.254565 | 0.010991 | 0.418688 | 0.702294 | 0.015146 | 0.020596 | 0.750943 | 0.042094 |
| 5 | independent_days | 265 | 53 | 0.254982 | 0.011575 | 0.424492 | 0.703157 | 0.015511 | 0.021338 | 0.788679 | 0.056178 |
| 5 | H03_zero_location_Gaussian_GJR | 265 | 53 | 0.255131 | 0.010988 | 0.409275 | 0.703429 | 0.015146 | 0.020596 | 0.762264 | 0.043779 |
| 5 | H03_mean_reverting_external_state | 265 | 53 | 0.255211 | 0.011074 | 0.542129 | 0.704005 | 0.015216 | 0.020669 | 0.758491 | 0.044401 |
| 5 | geometry_tilt | 265 | 53 | 0.255555 | 0.011567 | 0.457294 | 0.704369 | 0.015425 | 0.021272 | 0.796226 | 0.054769 |
| 5 | fixed_scale_shape | 265 | 53 | 0.255608 | 0.011588 | 0.463820 | 0.704482 | 0.015375 | 0.021035 | 0.743396 | 0.048905 |
| 5 | independent_scale_shape | 265 | 53 | 0.255608 | 0.011494 | 0.463820 | 0.704482 | 0.015427 | 0.021139 | 0.784906 | 0.053423 |
| 5 | joint_joint | 265 | 53 | 0.255608 | 0.011562 | 0.463820 | 0.704482 | 0.015456 | 0.021270 | 0.796226 | 0.054892 |
| 5 | temporally_shuffled | 265 | 53 | 0.255608 | 0.011562 | 0.463820 | 0.704482 | 0.015456 | 0.021270 | 0.796226 | 0.054892 |
| 5 | H04_GaussianFit_Student6 Noise | 265 | 53 | 0.255691 | 0.010937 | 0.455215 | 0.704564 | 0.015151 | 0.020591 | 0.796226 | 0.047300 |
| 5 | H04_Student6_EGARCH | 265 | 53 | 0.256016 | 0.010950 | 0.434194 | 0.705215 | 0.015153 | 0.020586 | 0.818868 | 0.049205 |
| 5 | volatility_joint | 265 | 53 | 0.256156 | 0.011413 | 0.443694 | 0.705552 | 0.015367 | 0.021157 | 0.777358 | 0.052454 |
| 5 | H04_Gaussian_EGARCH | 265 | 53 | 0.256504 | 0.010960 | 0.447938 | 0.706201 | 0.015152 | 0.020590 | 0.803774 | 0.049098 |
| 5 | H04_StudentFit_GaussianNoise | 265 | 53 | 0.256826 | 0.010980 | 0.425705 | 0.706846 | 0.015152 | 0.020584 | 0.830189 | 0.051052 |
| 5 | positioning_joint | 265 | 53 | 0.257072 | 0.011677 | 0.474763 | 0.707634 | 0.015533 | 0.021459 | 0.811321 | 0.055248 |
| 5 | historical_raw | 265 | 53 | 0.257584 | 0.011289 | 0.446004 | 0.708457 | 0.015321 | 0.020997 | 0.747170 | 0.040310 |
| 5 | unconditional_joint | 265 | 53 | 0.257584 | 0.011587 | 0.446004 | 0.708457 | 0.015455 | 0.021273 | 0.796226 | 0.055289 |
| 5 | momentum_joint | 265 | 53 | 0.261390 | 0.011751 | 0.410718 | 0.716255 | 0.015736 | 0.021714 | 0.807547 | 0.055586 |
| 21 | scheduled_schedule_position_interaction | 217 | 11 | 0.210420 | 0.022663 | 0.781536 | 0.607423 | 0.029000 | 0.042380 | 0.723502 | 0.070725 |
| 21 | V23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.790035 | 0.605351 | 0.029248 | 0.042508 | 0.705069 | 0.071099 |
| 21 | V23_sign | 217 | 11 | 0.210496 | 0.022751 | 0.790035 | 0.605351 | 0.029107 | 0.042634 | 0.723502 | 0.071730 |
| 21 | V24_StudentGJR_sign_path | 217 | 11 | 0.210496 | 0.022693 | 0.790035 | 0.605351 | 0.029027 | 0.042122 | 0.774194 | 0.088639 |
| 21 | direct_sign_joint | 217 | 11 | 0.210496 | 0.023359 | 0.790035 | 0.605351 | 0.030818 | 0.043520 | 0.737327 | 0.087373 |
| 21 | scheduled_protected_parent | 217 | 11 | 0.210496 | 0.022751 | 0.790035 | 0.605351 | 0.029107 | 0.042634 | 0.723502 | 0.071730 |
| 21 | scheduled_schedule_additive | 217 | 11 | 0.211786 | 0.022728 | 0.774202 | 0.610812 | 0.029074 | 0.042484 | 0.718894 | 0.070855 |
| 21 | V24_rolling | 217 | 11 | 0.212337 | 0.022705 | 0.779034 | 0.610079 | 0.029059 | 0.042202 | 0.709677 | 0.071192 |
| 21 | stack_geometry_magnitude | 217 | 11 | 0.213156 | 0.022941 | 0.786799 | 0.612921 | 0.029101 | 0.042622 | 0.737327 | 0.070645 |
| 21 | scheduled_ordinary_position | 217 | 11 | 0.213444 | 0.022785 | 0.772606 | 0.615575 | 0.029122 | 0.042573 | 0.714286 | 0.071122 |
| 21 | stack_geometry | 217 | 11 | 0.215965 | 0.023013 | 0.774072 | 0.621443 | 0.029460 | 0.042971 | 0.700461 | 0.071056 |
| 21 | stack_risk_only | 217 | 11 | 0.217680 | 0.023021 | 0.740336 | 0.621921 | 0.029567 | 0.043071 | 0.709677 | 0.072019 |
| 21 | scheduled_ordinary_calendar | 217 | 11 | 0.218775 | 0.023003 | 0.745729 | 0.629055 | 0.029457 | 0.042855 | 0.709677 | 0.071537 |
| 21 | V22_foreign_tail | 217 | 11 | 0.223431 | 0.023174 | 0.758326 | 0.642855 | 0.029781 | 0.043039 | 0.755760 | 0.094566 |
| 21 | V21_position | 217 | 11 | 0.223819 | 0.023184 | 0.759965 | 0.646636 | 0.029737 | 0.043023 | 0.714286 | 0.071940 |
| 21 | H03_fixed_external_state | 217 | 11 | 0.242850 | 0.024657 | 0.648361 | 0.676594 | 0.033006 | 0.045086 | 0.751152 | 0.090031 |
| 21 | V14_direct | 217 | 11 | 0.245042 | 0.024989 | 0.569154 | 0.683095 | 0.033042 | 0.045216 | 0.668203 | 0.071794 |
| 21 | H04_fixed75IV25 RMS_Student 6 | 217 | 11 | 0.248499 | 0.025106 | 0.563805 | 0.690143 | 0.033259 | 0.044742 | 0.728111 | 0.098849 |
| 21 | H04_raw_IV_Student 6 | 217 | 11 | 0.248499 | 0.025242 | 0.563805 | 0.690143 | 0.033213 | 0.044704 | 0.732719 | 0.099242 |
| 21 | H03_zero_location_fixed_volatility | 217 | 11 | 0.249631 | 0.024660 | 0.518766 | 0.692407 | 0.033217 | 0.044765 | 0.746544 | 0.095836 |
| 21 | neutral_0855_carried | 217 | 11 | 0.250000 | 0.025543 | 0.500000 | 0.693147 | 0.033404 | 0.044875 | 0.700461 | 0.081016 |
| 21 | H03_fitted_location_fixed_volatility | 217 | 11 | 0.251270 | 0.025252 | 0.571700 | 0.696880 | 0.033209 | 0.046301 | 0.746544 | 0.098725 |
| 21 | zero_gjr_control | 217 | 11 | 0.252780 | 0.024724 | 0.560224 | 0.698721 | 0.033305 | 0.044814 | 0.714286 | 0.085036 |
| 21 | H03_zero_location_Student_GJR | 217 | 11 | 0.252780 | 0.024724 | 0.560224 | 0.698721 | 0.033305 | 0.044814 | 0.714286 | 0.085036 |
| 21 | H04_Student6_GJR | 217 | 11 | 0.252780 | 0.024724 | 0.560224 | 0.698721 | 0.033305 | 0.044814 | 0.714286 | 0.085036 |
| 21 | H03_zero_location_joint_GJR | 217 | 11 | 0.253045 | 0.024731 | 0.540725 | 0.699244 | 0.033325 | 0.044880 | 0.746544 | 0.087013 |
| 21 | H03_zero_location_Gaussian_GJR | 217 | 11 | 0.253186 | 0.024678 | 0.546721 | 0.699537 | 0.033309 | 0.044808 | 0.728111 | 0.087431 |
| 21 | H03_fitted_location_Student_independent | 217 | 11 | 0.256427 | 0.024995 | 0.561950 | 0.708211 | 0.033164 | 0.045894 | 0.755760 | 0.090624 |
| 21 | H04_Student6_EGARCH | 217 | 11 | 0.257124 | 0.024907 | 0.604357 | 0.707488 | 0.033202 | 0.044679 | 0.783410 | 0.104201 |
| 21 | H03_independent_state_innovations | 217 | 11 | 0.257398 | 0.025052 | 0.562683 | 0.710115 | 0.033137 | 0.045946 | 0.760369 | 0.092573 |
| 21 | H03_fixed_intraday_excursion_scale | 217 | 11 | 0.257882 | 0.025091 | 0.563374 | 0.711756 | 0.033166 | 0.045901 | 0.741935 | 0.088686 |
| 21 | H03_no_intraday_excursions | 217 | 11 | 0.257882 | 0.025091 | 0.563374 | 0.711756 | 0.033166 | 0.045901 | 0.741935 | 0.088686 |
| 21 | H03_unchanged_VAR | 217 | 11 | 0.257882 | 0.025091 | 0.563374 | 0.711756 | 0.033166 | 0.045901 | 0.741935 | 0.088686 |
| 21 | H03_zero_overnight_gap | 217 | 11 | 0.257882 | 0.025091 | 0.563374 | 0.711756 | 0.033166 | 0.045901 | 0.741935 | 0.088686 |
| 21 | H04_StudentFit_GaussianNoise | 217 | 11 | 0.258054 | 0.024957 | 0.585634 | 0.709381 | 0.033201 | 0.044664 | 0.788018 | 0.107498 |
| 21 | H04_GaussianFit_Student6 Noise | 217 | 11 | 0.259081 | 0.024702 | 0.566307 | 0.711427 | 0.033219 | 0.044704 | 0.774194 | 0.099331 |
| 21 | H03_symmetric_joint_return | 217 | 11 | 0.259842 | 0.025090 | 0.548663 | 0.715450 | 0.033235 | 0.045899 | 0.755760 | 0.092862 |
| 21 | H04_Gaussian_EGARCH | 217 | 11 | 0.259902 | 0.024754 | 0.558067 | 0.713097 | 0.033216 | 0.044690 | 0.783410 | 0.102789 |
| 21 | H03_fixed_origin_location_joint_GJR | 217 | 11 | 0.262421 | 0.025786 | 0.589301 | 0.730990 | 0.034244 | 0.047091 | 0.705069 | 0.087360 |
| 21 | conservative_path_mixture | 217 | 11 | 0.263183 | 0.025009 | 0.413632 | 0.719721 | 0.033707 | 0.045333 | 0.723502 | 0.085893 |
| 21 | H03_randomized_external_transition | 217 | 11 | 0.266286 | 0.025682 | 0.509362 | 0.728374 | 0.034180 | 0.047143 | 0.760369 | 0.093130 |
| 21 | independent_days | 217 | 11 | 0.275290 | 0.026683 | 0.321613 | 0.744623 | 0.035705 | 0.047956 | 0.723502 | 0.107995 |
| 21 | H03_mean_reverting_external_state | 217 | 11 | 0.281807 | 0.026561 | 0.430198 | 0.763300 | 0.035292 | 0.048378 | 0.737327 | 0.089712 |
| 21 | H03_joint_residual_contiguous_blocks | 217 | 11 | 0.293565 | 0.027008 | 0.542148 | 0.794805 | 0.034996 | 0.047944 | 0.682028 | 0.075853 |
| 21 | positioning_joint | 217 | 11 | 0.305195 | 0.026872 | 0.358110 | 0.812415 | 0.035321 | 0.047738 | 0.654378 | 0.085873 |
| 21 | geometry_tilt | 217 | 11 | 0.306268 | 0.026750 | 0.353969 | 0.814012 | 0.035145 | 0.047221 | 0.695853 | 0.090320 |
| 21 | breadth_joint | 217 | 11 | 0.306274 | 0.026799 | 0.353322 | 0.814838 | 0.035286 | 0.047601 | 0.672811 | 0.089092 |
| 21 | fixed_scale_shape | 217 | 11 | 0.306859 | 0.026834 | 0.336713 | 0.815255 | 0.034811 | 0.046918 | 0.705069 | 0.088457 |
| 21 | independent_scale_shape | 217 | 11 | 0.306859 | 0.026697 | 0.336713 | 0.815255 | 0.034851 | 0.047002 | 0.686636 | 0.089771 |
| 21 | joint_joint | 217 | 11 | 0.306859 | 0.026807 | 0.336713 | 0.815255 | 0.035107 | 0.047335 | 0.682028 | 0.089642 |
| 21 | temporally_shuffled | 217 | 11 | 0.306859 | 0.026807 | 0.336713 | 0.815255 | 0.035107 | 0.047335 | 0.682028 | 0.089642 |
| 21 | historical_raw | 217 | 11 | 0.307977 | 0.027412 | 0.339301 | 0.818573 | 0.035903 | 0.047747 | 0.640553 | 0.073127 |
| 21 | unconditional_joint | 217 | 11 | 0.307977 | 0.026950 | 0.339301 | 0.818573 | 0.035488 | 0.047783 | 0.663594 | 0.088407 |
| 21 | momentum_joint | 217 | 11 | 0.308023 | 0.026639 | 0.360915 | 0.818160 | 0.034897 | 0.047032 | 0.686636 | 0.089111 |
| 21 | volatility_joint | 217 | 11 | 0.314221 | 0.027301 | 0.333822 | 0.831409 | 0.035277 | 0.047894 | 0.668203 | 0.091444 |


The twelve boards cover weekly/monthly direction, weekly/monthly distributions, volatility levels, volatility transitions, ranges, directional persistence, drawdown/recovery, barriers, scale-independent geometry and joint paths. Full earlier/later and original-disjoint scopes, all calendar phases, leave-month-out and outcome-defined extreme-episode exclusions remain inspectable. Extreme exclusions remove every target overlapping the selected event;they do not leave partially exposed overlapping labels. Outcome-defined strata/exclusions are sensitivity diagnostics, not new independent samples.

The point-risk references do not define a complete OHLC law. Neutral 08:55 laws are explicitly carried to 09:10 with their source clock;unchanged inherited path information is also 08:55, while original 09:10 endpoint sign weights are identified separately. Every claimed same-clock comparison retains the precise source distinction. Models with no score for a target are not given invented metrics. Low rare-event Brier is not compared to endpoint Brier as though the target base rates were equal.

Canonical old volatility events, additionalV26 regime events, marginal probability regressions, complete joint paths and endpoint-only stacks retain separate casebooks. Source-level formulas for bounded versus unbounded overnight ratios and excursion imbalance are not merged under a shared label. Numerical simulation sensitivity is separate from dependent market-sample uncertainty. The completed 39-world null covers its actual four geometry mechanisms, not all arms or cumulative research selection.

[Twelve leaderboards](analysis/leaderboards/01-weekly-direction.csv) · [Endpoint calibration](analysis/endpoint-reliability.csv) · [Mean/median forecasts](analysis/endpoint-return-moments.csv) · [Cohorts and disjoint scores](analysis/endpoint-summary.csv) · [All phase/month/episode checks](analysis/endpoint-stability.csv.gz) · [Path intervals](analysis/path-family-intervals.csv.gz) · [Canonical risk transitions](transitions/canonical-summary.csv)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
