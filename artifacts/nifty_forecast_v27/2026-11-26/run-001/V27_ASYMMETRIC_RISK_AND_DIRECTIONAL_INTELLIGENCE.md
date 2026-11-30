# V27 — Asymmetric Risk And Directional Intelligence

**Asymmetric realized-risk features do not produce a supported improvement in weekly or monthly direction, and they do not reliably improve conditional magnitude or tail calibration.** Every recalibration arm's Brier change against its exact V23 parent has an interval that includes zero, and the selected best asymmetric feature does not beat its own block-shuffled reselection null. Negative results are preserved below.

## (A) Direction: chronological penalized logistic recalibration of the exact V23 parents

Parents: weekly `V23_direction` (Brier 0.218097), monthly `V23_sign` (0.210496). Each arm is refit at every origin on earlier matured origins, shrunk toward the parent, and the new probability is applied by exact sign-KL projection of the parent law, so Brier and CRPS refer to one law. Controls: bias-only, symmetric total HF risk, ordinary daily RV, delayed (5 extra sessions) and block-shuffled features.

| horizon | arm | brier | log_loss | crps | brier_gain | brier_lower | brier_upper | crps_gain | crps_lower | crps_upper | brier_early | brier_later |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | asym1 | 0.228971 | 0.651687 | 0.010390 | -0.010874 | -0.020458 | -0.001761 | -0.000274 | -0.000604 | 0.000023 | 0.254686 | 0.180617 |
| 5 | asym5 | 0.231892 | 0.658948 | 0.010481 | -0.013795 | -0.024869 | -0.003002 | -0.000366 | -0.000752 | -0.000016 | 0.256853 | 0.184955 |
| 5 | asym5_delayed5 | 0.229406 | 0.653338 | 0.010381 | -0.011308 | -0.020555 | -0.002909 | -0.000266 | -0.000574 | 0.000009 | 0.255757 | 0.179854 |
| 5 | bias_only | 0.220624 | 0.634325 | 0.010267 | -0.002526 | -0.012809 | 0.007115 | -0.000151 | -0.000549 | 0.000183 | 0.250112 | 0.165172 |
| 5 | concentration5 | 0.226717 | 0.646758 | 0.010333 | -0.008620 | -0.017286 | 0.000239 | -0.000218 | -0.000556 | 0.000078 | 0.255635 | 0.172339 |
| 5 | cont_change | 0.236713 | 0.672101 | 0.010528 | -0.018615 | -0.032687 | -0.005754 | -0.000412 | -0.000745 | -0.000105 | 0.268011 | 0.177859 |
| 5 | daily_rv5 | 0.224566 | 0.643798 | 0.010452 | -0.006469 | -0.018447 | 0.007083 | -0.000336 | -0.000814 | 0.000073 | 0.259725 | 0.158451 |
| 5 | downside_share_gap5 | 0.241102 | 0.680653 | 0.010689 | -0.023004 | -0.038405 | -0.008397 | -0.000574 | -0.001009 | -0.000146 | 0.274337 | 0.178605 |
| 5 | finance_x_asym5 | 0.228193 | 0.651146 | 0.010409 | -0.010096 | -0.023338 | 0.004440 | -0.000293 | -0.000801 | 0.000187 | 0.257659 | 0.172785 |
| 5 | finance_x_asym5_delayed5 | 0.230992 | 0.655686 | 0.010485 | -0.012895 | -0.021434 | -0.004399 | -0.000369 | -0.000645 | -0.000102 | 0.259093 | 0.178150 |
| 5 | jump_change | 0.228404 | 0.650728 | 0.010472 | -0.010307 | -0.022557 | 0.000824 | -0.000357 | -0.000820 | 0.000012 | 0.251063 | 0.185795 |
| 5 | on_imbalance5 | 0.234893 | 0.669249 | 0.010561 | -0.016796 | -0.034538 | -0.001059 | -0.000445 | -0.001054 | 0.000059 | 0.264878 | 0.178508 |
| 5 | on_imbalance5_delayed5 | 0.235707 | 0.669394 | 0.010540 | -0.017610 | -0.036597 | -0.001547 | -0.000424 | -0.000924 | -0.000007 | 0.266327 | 0.178128 |
| 5 | parent | 0.218097 | 0.626754 | 0.010116 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.245045 | 0.167424 |
| 5 | rv_iv_surprise | 0.232668 | 0.688517 | 0.010388 | -0.014571 | -0.031973 | 0.000081 | -0.000272 | -0.000674 | 0.000063 | 0.262573 | 0.176434 |
| 5 | rv_iv_surprise_delayed5 | 0.231339 | 0.676992 | 0.010459 | -0.013242 | -0.022819 | -0.003516 | -0.000344 | -0.000640 | -0.000056 | 0.259951 | 0.177538 |
| 5 | total_risk5 | 0.240407 | 0.683858 | 0.010674 | -0.022310 | -0.052489 | 0.000015 | -0.000558 | -0.001238 | -0.000018 | 0.278157 | 0.169421 |
| 21 | asym1 | 0.228172 | 0.682906 | 0.023417 | -0.017676 | -0.053966 | 0.011225 | -0.000666 | -0.001986 | 0.000408 | 0.186438 | 0.305598 |
| 21 | asym5 | 0.228526 | 0.683963 | 0.023407 | -0.018030 | -0.054258 | 0.010255 | -0.000655 | -0.001973 | 0.000439 | 0.185114 | 0.309067 |
| 21 | asym5_delayed5 | 0.216450 | 0.654510 | 0.023038 | -0.005954 | -0.038419 | 0.020778 | -0.000287 | -0.001393 | 0.000681 | 0.179584 | 0.284847 |
| 21 | bias_only | 0.222270 | 0.629120 | 0.023223 | -0.011774 | -0.036172 | 0.012242 | -0.000471 | -0.001658 | 0.000520 | 0.211367 | 0.242496 |
| 21 | concentration5 | 0.226630 | 0.673694 | 0.023429 | -0.016135 | -0.048109 | 0.011453 | -0.000678 | -0.001845 | 0.000427 | 0.188110 | 0.298095 |
| 21 | cont_change | 0.229621 | 0.697655 | 0.023186 | -0.019125 | -0.057413 | 0.013904 | -0.000435 | -0.001718 | 0.000623 | 0.195683 | 0.292584 |
| 21 | daily_rv5 | 0.223184 | 0.654421 | 0.023306 | -0.012688 | -0.039849 | 0.012342 | -0.000555 | -0.001611 | 0.000407 | 0.195872 | 0.273854 |
| 21 | downside_share_gap5 | 0.230202 | 0.688968 | 0.023365 | -0.019706 | -0.057668 | 0.010380 | -0.000613 | -0.001908 | 0.000423 | 0.188478 | 0.307611 |
| 21 | finance_x_asym5 | 0.227493 | 0.681268 | 0.023526 | -0.016997 | -0.053761 | 0.012626 | -0.000775 | -0.002158 | 0.000355 | 0.188039 | 0.300691 |
| 21 | finance_x_asym5_delayed5 | 0.225678 | 0.676887 | 0.023419 | -0.015182 | -0.051305 | 0.013127 | -0.000668 | -0.002019 | 0.000407 | 0.182653 | 0.305501 |
| 21 | jump_change | 0.234286 | 0.699149 | 0.023688 | -0.023790 | -0.061352 | 0.007870 | -0.000937 | -0.002314 | 0.000262 | 0.189968 | 0.316507 |
| 21 | on_imbalance5 | 0.242780 | 0.715347 | 0.024084 | -0.032284 | -0.079009 | 0.005781 | -0.001332 | -0.003325 | 0.000250 | 0.207523 | 0.308191 |
| 21 | on_imbalance5_delayed5 | 0.253348 | 0.741738 | 0.024575 | -0.042852 | -0.099947 | 0.004696 | -0.001823 | -0.004365 | 0.000150 | 0.223329 | 0.309039 |
| 21 | parent | 0.210496 | 0.605351 | 0.022751 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.189948 | 0.248618 |
| 21 | rv_iv_surprise | 0.232052 | 0.690378 | 0.023550 | -0.021556 | -0.058413 | 0.009133 | -0.000799 | -0.002075 | 0.000251 | 0.190020 | 0.310033 |
| 21 | rv_iv_surprise_delayed5 | 0.229213 | 0.685693 | 0.023449 | -0.018717 | -0.054529 | 0.009113 | -0.000698 | -0.002045 | 0.000358 | 0.187327 | 0.306922 |
| 21 | total_risk5 | 0.232003 | 0.684875 | 0.023687 | -0.021507 | -0.054914 | 0.008744 | -0.000936 | -0.002210 | 0.000271 | 0.201226 | 0.289102 |

Refit-and-reselection null (choose the best of 9 asymmetric features by Brier; 39 block-shuffled feature worlds, same selection):
| horizon | selected_arm | selected_brier | nulls_le_selected | rank_p | null_selected_mean |
|---|---|---|---|---|---|
| 5 | concentration5 | 0.226717 | 23.000000 | 0.600000 | 0.225205 |
| 21 | concentration5 | 0.226630 | 31.000000 | 0.800000 | 0.221973 |

## (B) Sign-preserving magnitude/asymmetry scaling of the CRPS-leading parents

Parents: weekly `V25_direct75_VAR25` (CRPS 0.010064), monthly `V24_StudentGJR_sign_path` (0.022693). Negative atoms are scaled by k− and positive atoms by k+, with log k = a + b·feature fitted on matured outcomes (half-shrunk, clipped to ±0.5). Direction probabilities are unchanged by construction.

| version | horizon | arm | crps | crps_gain | crps_lower | crps_upper | magnitude_mae | below_q5 | above_q95 | width90 | crps_early | crps_later | mean_k_neg | mean_k_pos |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| amended_level_ratio | 5 | asymmetric_delayed | 0.010125 | -0.000061 | -0.000223 | 0.000082 | 0.009395 | 0.067925 | 0.064151 | 0.054114 | 0.009991 | 0.010377 | 0.954348 | 0.881601 |
| amended_level_ratio | 5 | asymmetric_semivariance | 0.010192 | -0.000129 | -0.000295 | 0.000012 | 0.009472 | 0.079245 | 0.056604 | 0.055486 | 0.010109 | 0.010348 | 0.976644 | 0.885109 |
| amended_level_ratio | 5 | bias_only | 0.010149 | -0.000085 | -0.000232 | 0.000036 | 0.009454 | 0.075472 | 0.056604 | 0.055301 | 0.010013 | 0.010403 | 0.976219 | 0.888171 |
| amended_level_ratio | 5 | downside_only | 0.010167 | -0.000103 | -0.000224 | -0.000015 | 0.009546 | 0.079245 | 0.045283 | 0.059111 | 0.010095 | 0.010301 | 0.976644 | 1.000000 |
| amended_level_ratio | 5 | parent | 0.010064 | 0.000000 | 0.000000 | 0.000000 | 0.009534 | 0.064151 | 0.045283 | 0.059368 | 0.009950 | 0.010278 | 1.000000 | 1.000000 |
| amended_level_ratio | 5 | symmetric_total | 0.010140 | -0.000076 | -0.000188 | 0.000020 | 0.009483 | 0.086792 | 0.049057 | 0.055662 | 0.010035 | 0.010337 | 0.932013 | 0.932013 |
| original_log_ratio | 5 | asymmetric_delayed | 0.010263 | -0.000200 | -0.000522 | 0.000064 | 0.009265 | 0.083019 | 0.086792 | 0.047194 | 0.010052 | 0.010661 | 0.855301 | 0.763292 |
| original_log_ratio | 5 | asymmetric_semivariance | 0.010313 | -0.000250 | -0.000507 | -0.000016 | 0.009363 | 0.105660 | 0.079245 | 0.048282 | 0.010154 | 0.010613 | 0.860046 | 0.766777 |
| original_log_ratio | 5 | bias_only | 0.010328 | -0.000265 | -0.000567 | -0.000005 | 0.009358 | 0.101887 | 0.086792 | 0.047374 | 0.010136 | 0.010689 | 0.853025 | 0.756907 |
| original_log_ratio | 5 | downside_only | 0.010204 | -0.000141 | -0.000345 | 0.000037 | 0.009395 | 0.105660 | 0.045283 | 0.055640 | 0.010117 | 0.010368 | 0.860046 | 1.000000 |
| original_log_ratio | 5 | parent | 0.010064 | 0.000000 | 0.000000 | 0.000000 | 0.009534 | 0.064151 | 0.045283 | 0.059368 | 0.009950 | 0.010278 | 1.000000 | 1.000000 |
| original_log_ratio | 5 | symmetric_total | 0.010314 | -0.000251 | -0.000523 | 0.000004 | 0.009386 | 0.109434 | 0.064151 | 0.048320 | 0.010154 | 0.010616 | 0.813656 | 0.813656 |
| amended_level_ratio | 21 | asymmetric_delayed | 0.023172 | -0.000479 | -0.001447 | 0.000412 | 0.023532 | 0.124424 | 0.046083 | 0.123492 | 0.021329 | 0.026592 | 1.156546 | 0.862717 |
| amended_level_ratio | 21 | asymmetric_semivariance | 0.022974 | -0.000281 | -0.001215 | 0.000642 | 0.022594 | 0.124424 | 0.046083 | 0.119629 | 0.021267 | 0.026143 | 1.120215 | 0.843268 |
| amended_level_ratio | 21 | bias_only | 0.022823 | -0.000130 | -0.000844 | 0.000493 | 0.022362 | 0.124424 | 0.046083 | 0.120074 | 0.020868 | 0.026450 | 1.100390 | 0.884241 |
| amended_level_ratio | 21 | downside_only | 0.023070 | -0.000377 | -0.001021 | 0.000134 | 0.022945 | 0.124424 | 0.036866 | 0.127810 | 0.021288 | 0.026378 | 1.120215 | 1.000000 |
| amended_level_ratio | 21 | parent | 0.022693 | 0.000000 | 0.000000 | 0.000000 | 0.022317 | 0.119816 | 0.036866 | 0.120053 | 0.020551 | 0.026667 | 1.000000 | 1.000000 |
| amended_level_ratio | 21 | symmetric_total | 0.022901 | -0.000208 | -0.000539 | 0.000022 | 0.023075 | 0.129032 | 0.036866 | 0.122446 | 0.020845 | 0.026716 | 1.011451 | 1.011451 |
| original_log_ratio | 21 | asymmetric_delayed | 0.023734 | -0.001041 | -0.002027 | -0.000065 | 0.023480 | 0.147465 | 0.059908 | 0.111409 | 0.021507 | 0.027866 | 0.994750 | 0.800127 |
| original_log_ratio | 21 | asymmetric_semivariance | 0.023296 | -0.000603 | -0.001659 | 0.000307 | 0.022207 | 0.142857 | 0.064516 | 0.103606 | 0.020983 | 0.027588 | 0.911002 | 0.779988 |
| original_log_ratio | 21 | bias_only | 0.023451 | -0.000758 | -0.001735 | 0.000151 | 0.022494 | 0.142857 | 0.078341 | 0.097315 | 0.021291 | 0.027459 | 0.888865 | 0.735718 |
| original_log_ratio | 21 | downside_only | 0.023191 | -0.000498 | -0.001098 | -0.000010 | 0.022448 | 0.142857 | 0.036866 | 0.115333 | 0.020895 | 0.027450 | 0.911002 | 1.000000 |
| original_log_ratio | 21 | parent | 0.022693 | 0.000000 | 0.000000 | 0.000000 | 0.022317 | 0.119816 | 0.036866 | 0.120053 | 0.020551 | 0.026667 | 1.000000 | 1.000000 |
| original_log_ratio | 21 | symmetric_total | 0.023179 | -0.000486 | -0.001206 | 0.000231 | 0.022334 | 0.188940 | 0.046083 | 0.099559 | 0.020703 | 0.027772 | 0.821623 | 0.821623 |

The original arm fitted log(|y|/E|X|), which is negative on average even for a calibrated law, so every arm including bias-only shrank the parent (k < 1). That run is preserved, and a recorded amendment refits in levels (`amended_level_ratio`, [amendment note](directional/magnitude-amendment.json)). Both versions are worse than the parents on CRPS. Monthly bias-only scaling does recover a real feature of the parent law: realized negative outcomes are about 10% larger, and positive outcomes about 12% smaller, than its conditional means. But applying that correction chronologically still does not improve CRPS.
Hypotheses:
1. *Downside variation helps estimate negative-return magnitude.* Not supported beyond bias-only scaling.
2. *Unexpected realized risk vs IV modifies positioning-informed monthly calibration.* Not supported (see `rv_iv_surprise`).
3. *Overnight/intraday disagreement predicts asymmetry.* Not supported (`on_imbalance5`).
4. *Financial-sector leadership × asymmetric variation corrects weekly distributions.* Not supported (`finance_x_asym5`).

No future realized variation is used as a predictor. All features use sessions through the previous close plus the origin's 08:55 IV.
