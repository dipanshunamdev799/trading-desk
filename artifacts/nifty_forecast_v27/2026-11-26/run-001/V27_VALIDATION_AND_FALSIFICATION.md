# V27 — Validation And Falsification

**Of 12 registered hypotheses, none yields a validated improvement on its protected target. One within-family measurement result survives its placebo null: HF beats daily squared returns inside HAR. The useful new information is sub-horizon: GIFT for overnight gaps and the first hour for the same session.** Registration (2026-11-26T11:02:25.944239+00:00) preceded every forecast score.

## Registered hypotheses and verdicts

| hypothesis | name | verdict | evidence |
|---|---|---|---|
| H01 | HF measurement of current risk | PARTIAL | HAR_tqv5 vs HAR_dailysq: monthly CRPS +0.00219 [-0.00160,+0.00604], QLIKE +0.0275; weekly CRPS +0.00116 [-0.00125,+0.00340]; shuffled-HF null rank p=0.025, reselection p=0.125 |
| H02 | Overnight/intraday decomposition | NOT SUPPORTED | HAR_comp vs HAR_tqv5: monthly CRPS -0.00107 [-0.00272,+0.00041], QLIKE -0.0457; weekly CRPS -0.00060 [-0.00184,+0.00078]; COMP_two_equation vs HAR_tqv5: monthly CRPS -0.00193 [-0.00818,+0.00348], QLIKE -0.0967; weekly CRPS -0.00062 [-0.00374,+0.00240]; random-split null rank p=0.300 |
| H03 | HF HAR vs Gaussian EGARCH | NOT SUPPORTED | HAR_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00684 [-0.01386,-0.00064], QLIKE -0.1387; weekly CRPS -0.00273 [-0.01028,+0.00326] |
| H04 | Realized GARCH | NOT SUPPORTED | RealGARCH_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00894 [-0.02276,+0.00153], QLIKE -0.2257; weekly CRPS -0.00284 [-0.01206,+0.00377] |
| H05 | Realized EGARCH | NOT SUPPORTED | RealEGARCH_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00629 [-0.01906,+0.00224], QLIKE -0.1495; weekly CRPS -0.00177 [-0.00862,+0.00311] |
| H06 | IV-anchored realized risk | NOT SUPPORTED | HAR_tqv5_IV vs HAR_tqv5: monthly CRPS -0.00235 [-0.00583,+0.00020], QLIKE -0.0675; weekly CRPS +0.00146 [-0.00041,+0.00391]; HAR_tqv5_IV vs raw_IV_Student6: monthly CRPS -0.00169 [-0.00936,+0.00471], QLIKE -0.0593; weekly CRPS -0.00236 [-0.00556,+0.00003] |
| H07 | Simple fixed mixture | NOT SUPPORTED | POOL_GaussEGARCH_HARtqv5 vs Gaussian_EGARCH: monthly CRPS -0.00143 [-0.00439,+0.00137], QLIKE -0.0218; weekly CRPS +0.00024 [-0.00285,+0.00307] |
| H08 | Downside semivariance | PARTIAL | HAR_RS vs HAR_tqv5: monthly CRPS +0.00061 [-0.00051,+0.00195], QLIKE +0.0111; weekly CRPS +0.00014 [-0.00144,+0.00196] |
| H09 | Continuous vs jump-sensitive variation | NOT SUPPORTED | HAR_CJ vs HAR_tqv5: monthly CRPS -0.00102 [-0.00444,+0.00175], QLIKE -0.0564; weekly CRPS +0.00054 [-0.00089,+0.00256]; HAR_RQ vs HAR_tqv5: monthly CRPS -0.00041 [-0.00184,+0.00069], QLIKE -0.0063; weekly CRPS -0.00070 [-0.00206,+0.00062] |
| H10 | Gaussian-EGARCH mechanism | SUPPORTED (as attribution) | S→G state only 0.022765, params only 0.023255, both 0.021782/0.021846 vs Student 0.024021; noise-only swap 0.024566 |
| H11 | Intraday volatility concentration | NOT SUPPORTED (a); (b) SUPPORTED at sub-horizon | HAR_tqv5_conc vs HAR_tqv5: monthly CRPS -0.00163 [-0.00365,+0.00009], QLIKE -0.0345; weekly CRPS -0.00474 [-0.01515,+0.00122]; (b) same-clock 10:15 remaining-session QLIKE gain +0.0192 [+0.0063,+0.0326] (sub-horizon, not the protected target) |
| H12 | Asymmetric risk and direction | NOT SUPPORTED | h=21 best arm asym5_delayed5 Brier 0.216450 gain -0.00595 [-0.03842,+0.02078]; h=5 best arm bias_only Brier 0.220624 gain -0.00253 [-0.01281,+0.00712]; reselection null p=0.600 (h=5), 0.800 (h=21); magnitude scaling: all arms worse than parent CRPS (original and amended) |

## Placebo and refit-and-reselection nulls (39 worlds each)

Shuffled-HF worlds keep overnight gaps, daily returns and the slow 22-session daily-return variance level, and block-permute (5 sessions) every minute-derived measure's ratio to that level. This destroys day-specific intraday information without destroying volatility clustering. Random-split worlds keep each session's total overnight² + intraday RV and reassign the split.
| horizon | metric | HF_vs_daily_gain | null_mean_gain | nulls_ge_observed | rank_p | selected_model | selected_gain | selected_nulls_ge | selected_rank_p | HAR_comp_observed | random_split_null_mean | random_split_nulls_le_observed | split_rank_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | rv_crps | 0.00116 | -0.00157 | 0 | 0.02500 | HAR_intraday_only | 0.00172 | 0 | 0.02500 | 0.03024 | 0.03035 | 17 | 0.45000 |
| 5 | variance_qlike | 0.03968 | -0.05375 | 0 | 0.02500 | HAR_intraday_only | 0.05314 | 0 | 0.02500 | 0.39351 | 0.39179 | 20 | 0.52500 |
| 5 | rv_mae | 0.00198 | -0.00206 | 0 | 0.02500 | HAR_intraday_only | 0.00256 | 0 | 0.02500 | 0.04259 | 0.04290 | 15 | 0.40000 |
| 5 | expand25_brier | 0.01460 | -0.00023 | 0 | 0.02500 | HAR_intraday_only | 0.01256 | 0 | 0.02500 | 0.16745 | 0.16480 | 25 | 0.65000 |
| 21 | rv_crps | 0.00219 | -0.00116 | 0 | 0.02500 | HAR_RS | 0.00280 | 4 | 0.12500 | 0.02976 | 0.03038 | 11 | 0.30000 |
| 21 | variance_qlike | 0.02751 | -0.04298 | 0 | 0.02500 | HAR_RS | 0.03857 | 2 | 0.07500 | 0.35445 | 0.35515 | 25 | 0.65000 |
| 21 | rv_mae | 0.00313 | -0.00131 | 0 | 0.02500 | HAR_RS | 0.00367 | 5 | 0.15000 | 0.04055 | 0.04121 | 13 | 0.35000 |
| 21 | expand25_brier | -0.00338 | -0.02160 | 1 | 0.05000 | HAR_RS | 0.00292 | 6 | 0.17500 | 0.25066 | 0.24018 | 29 | 0.75000 |

`rank_p` = (1 + nulls ≥ observed)/40. Reselection repeats the full choose-best-of-8 HF HAR family in each null world.

## Stability of key comparisons (gain = reference − model on RV CRPS; positive = model better)

Monthly:
| reference | model | gain | early | later | phase_min | phase_max | phases_positive | leave_month_out_min | leave_month_out_max | leave_top_decile_vol_out |
|---|---|---|---|---|---|---|---|---|---|---|
| HAR_dailysq | HAR_tqv5 | 0.002195 | 0.003766 | -0.000720 | -0.002210 | 0.006918 | 20 | 0.001310 | 0.003312 | 0.001192 |
| HAR_tqv5 | HAR_comp | -0.001072 | -0.001281 | -0.000685 | -0.002930 | 0.000640 | 5 | -0.001515 | -0.000451 | -0.000553 |
| HAR_tqv5 | COMP_two_equation | -0.001933 | -0.003296 | 0.000594 | -0.005180 | 0.001315 | 2 | -0.003492 | -0.000034 | 0.000743 |
| HAR_tqv5 | HAR_RS | 0.000608 | 0.000702 | 0.000433 | -0.002210 | 0.004436 | 13 | 0.000217 | 0.000977 | 0.000196 |
| HAR_tqv5 | HAR_CJ | -0.001017 | -0.000003 | -0.002898 | -0.003265 | 0.002369 | 5 | -0.001799 | 0.000560 | -0.001208 |
| HAR_tqv5 | HAR_RQ | -0.000413 | -0.000572 | -0.000119 | -0.003014 | 0.001774 | 8 | -0.000726 | 0.000257 | -0.000685 |
| HAR_tqv5 | HAR_tqv5_IV | -0.002348 | -0.003812 | 0.000370 | -0.004596 | 0.002447 | 1 | -0.003018 | -0.000753 | -0.000817 |
| HAR_tqv5 | HAR_tqv5_conc | -0.001629 | -0.002655 | 0.000274 | -0.004609 | 0.003601 | 3 | -0.002187 | -0.000918 | -0.000722 |
| HAR_tqv5 | HAR_tqv5_gift | -0.003149 | -0.004587 | -0.000481 | -0.005281 | 0.000928 | 2 | -0.003598 | -0.002323 | -0.002416 |
| Gaussian_EGARCH | HAR_tqv5 | -0.006838 | -0.004819 | -0.010584 | -0.014487 | -0.000981 | 0 | -0.008814 | -0.004482 | -0.004122 |
| Gaussian_EGARCH | RealEGARCH_tqv5 | -0.006289 | -0.006664 | -0.005593 | -0.012465 | 0.000236 | 1 | -0.008917 | -0.001152 | -0.000123 |
| Gaussian_EGARCH | RealGARCH_tqv5 | -0.008939 | -0.009852 | -0.007243 | -0.014444 | -0.000919 | 0 | -0.011690 | -0.002399 | -0.001412 |
| Gaussian_EGARCH | RealEGARCH_dailysq | -0.004432 | -0.005876 | -0.001753 | -0.014781 | 0.003914 | 5 | -0.005978 | -0.000390 | -0.000751 |
| RealEGARCH_dailysq | RealEGARCH_tqv5 | -0.001857 | -0.000788 | -0.003840 | -0.006427 | 0.002610 | 4 | -0.003341 | -0.000617 | 0.000628 |
| Gaussian_EGARCH | POOL_GaussEGARCH_HARtqv5 | -0.001429 | -0.000309 | -0.003509 | -0.005588 | 0.001632 | 7 | -0.002462 | -0.000680 | -0.000440 |
| Gaussian_EGARCH | POOL_GaussEGARCH_RealEGARCH | -0.001090 | -0.000441 | -0.002294 | -0.004175 | 0.002122 | 6 | -0.002680 | 0.000413 | 0.001206 |
| Gaussian_EGARCH | POOL_GaussEGARCH_StudentEGARCH | -0.000806 | -0.000794 | -0.000829 | -0.001721 | 0.000045 | 1 | -0.001225 | -0.000187 | -0.000350 |
| Gaussian_EGARCH | F02_Gparams_Gstate_t6_consistent | 0.000064 | 0.000180 | -0.000151 | -0.000622 | 0.000752 | 12 | -0.000321 | 0.000261 | 0.000307 |
| Student6_EGARCH | Gaussian_EGARCH | 0.002175 | 0.002347 | 0.001856 | 0.000536 | 0.003946 | 21 | 0.000822 | 0.003010 | 0.001184 |
| Student6_EGARCH | F06_Sparams_Gstate_t6 | 0.001257 | 0.001317 | 0.001144 | -0.000494 | 0.002162 | 20 | 0.000863 | 0.001777 | 0.001153 |
| Student6_EGARCH | F05_Gparams_Sstate_normal | 0.000766 | 0.000894 | 0.000529 | -0.000828 | 0.002597 | 16 | -0.000126 | 0.001325 | -0.000106 |
| raw_IV_Student6 | HAR_tqv5_IV | -0.001687 | -0.001686 | -0.001687 | -0.007533 | 0.005831 | 6 | -0.004080 | 0.002070 | 0.001500 |
| HAR_dailysq | HAR_range | 0.002862 | 0.003864 | 0.001003 | -0.000280 | 0.006660 | 20 | 0.002151 | 0.003605 | 0.001754 |

Weekly:
| reference | model | gain | early | later | phase_min | phase_max | phases_positive | leave_month_out_min | leave_month_out_max | leave_top_decile_vol_out |
|---|---|---|---|---|---|---|---|---|---|---|
| HAR_dailysq | HAR_tqv5 | 0.001157 | 0.001899 | -0.000239 | -0.001168 | 0.003049 | 4 | 0.000542 | 0.002282 | 0.001078 |
| HAR_tqv5 | HAR_comp | -0.000597 | -0.000428 | -0.000915 | -0.001942 | 0.000505 | 1 | -0.001087 | -0.000343 | -0.000683 |
| HAR_tqv5 | COMP_two_equation | -0.000619 | -0.000543 | -0.000763 | -0.001667 | 0.000319 | 1 | -0.001390 | 0.000525 | -0.000501 |
| HAR_tqv5 | HAR_RS | 0.000138 | 0.000504 | -0.000551 | -0.001731 | 0.002586 | 2 | -0.000444 | 0.000430 | -0.000592 |
| HAR_tqv5 | HAR_CJ | 0.000545 | 0.000153 | 0.001281 | 0.000163 | 0.001059 | 5 | -0.000352 | 0.000997 | 0.000775 |
| HAR_tqv5 | HAR_RQ | -0.000704 | -0.001067 | -0.000019 | -0.003369 | 0.001549 | 2 | -0.001053 | -0.000302 | -0.001153 |
| HAR_tqv5 | HAR_tqv5_IV | 0.001460 | 0.001779 | 0.000861 | 0.000738 | 0.002104 | 5 | 0.000775 | 0.001822 | 0.000195 |
| HAR_tqv5 | HAR_tqv5_conc | -0.004737 | -0.007458 | 0.000379 | -0.024582 | 0.000722 | 3 | -0.005593 | 0.000236 | -0.005838 |
| HAR_tqv5 | HAR_tqv5_gift | 0.001230 | 0.001800 | 0.000159 | -0.000254 | 0.003593 | 4 | 0.000361 | 0.001458 | -0.000045 |
| Gaussian_EGARCH | HAR_tqv5 | -0.002726 | -0.004578 | 0.000758 | -0.005642 | -0.001486 | 0 | -0.003633 | 0.000113 | -0.000019 |
| Gaussian_EGARCH | RealEGARCH_tqv5 | -0.001772 | -0.002763 | 0.000091 | -0.003111 | -0.001005 | 0 | -0.002355 | 0.001086 | 0.001721 |
| Gaussian_EGARCH | RealGARCH_tqv5 | -0.002841 | -0.005166 | 0.001530 | -0.005657 | -0.001108 | 0 | -0.003827 | 0.001173 | 0.000885 |
| Gaussian_EGARCH | RealEGARCH_dailysq | -0.010389 | -0.012461 | -0.006493 | -0.014832 | -0.007497 | 0 | -0.011351 | -0.007055 | -0.007418 |
| RealEGARCH_dailysq | RealEGARCH_tqv5 | 0.008617 | 0.009698 | 0.006584 | 0.005266 | 0.013827 | 5 | 0.005674 | 0.009388 | 0.009139 |
| Gaussian_EGARCH | POOL_GaussEGARCH_HARtqv5 | 0.000241 | -0.000829 | 0.002252 | -0.000922 | 0.000993 | 4 | -0.000358 | 0.001281 | 0.001276 |
| Gaussian_EGARCH | POOL_GaussEGARCH_RealEGARCH | 0.000163 | -0.000046 | 0.000556 | -0.000489 | 0.000659 | 3 | -0.000158 | 0.001163 | 0.001525 |
| Gaussian_EGARCH | POOL_GaussEGARCH_StudentEGARCH | -0.000232 | -0.000333 | -0.000043 | -0.000427 | 0.000059 | 1 | -0.000335 | -0.000061 | 0.000029 |
| Gaussian_EGARCH | F02_Gparams_Gstate_t6_consistent | 0.000214 | 0.000014 | 0.000590 | -0.000205 | 0.000678 | 3 | -0.000114 | 0.000574 | 0.000780 |
| Student6_EGARCH | Gaussian_EGARCH | 0.000815 | 0.001087 | 0.000303 | 0.000263 | 0.001165 | 5 | 0.000420 | 0.001026 | 0.000251 |
| Student6_EGARCH | F06_Sparams_Gstate_t6 | 0.000989 | 0.001044 | 0.000885 | 0.000796 | 0.001526 | 5 | 0.000705 | 0.001240 | 0.000984 |
| Student6_EGARCH | F05_Gparams_Sstate_normal | -0.000663 | -0.000472 | -0.001021 | -0.001408 | 0.000004 | 1 | -0.001119 | -0.000332 | -0.001312 |
| raw_IV_Student6 | HAR_tqv5_IV | -0.002356 | -0.003225 | -0.000721 | -0.003528 | -0.000443 | 0 | -0.002730 | -0.001413 | -0.001219 |
| HAR_dailysq | HAR_range | 0.001249 | 0.001493 | 0.000791 | -0.000106 | 0.002837 | 4 | 0.000711 | 0.002052 | 0.001399 |

## Sensitivities (sampling, missing bars, special sessions, delayed HF, as-announced calendar)

| horizon | model | rv_crps | variance_qlike | rv_mae | expand25_brier | variant |
|---|---|---|---|---|---|---|
| 5 | HAR_RS | 0.029503 | 0.376370 | 0.041532 | 0.167767 | baseline |
| 5 | HAR_comp | 0.030238 | 0.393511 | 0.042592 | 0.167449 | baseline |
| 5 | HAR_tqv5 | 0.029641 | 0.364858 | 0.042050 | 0.159541 | baseline |
| 21 | HAR_RS | 0.028076 | 0.297681 | 0.038959 | 0.227535 | baseline |
| 21 | HAR_comp | 0.029756 | 0.354446 | 0.040550 | 0.250665 | baseline |
| 21 | HAR_tqv5 | 0.028684 | 0.308743 | 0.039503 | 0.233834 | baseline |
| 5 | HAR_RS | 0.029540 | 0.377354 | 0.041585 | 0.168023 | budget_as_announced |
| 5 | HAR_comp | 0.030245 | 0.393659 | 0.042611 | 0.167522 | budget_as_announced |
| 5 | HAR_tqv5 | 0.029648 | 0.365041 | 0.042064 | 0.159555 | budget_as_announced |
| 21 | HAR_RS | 0.028115 | 0.298637 | 0.038993 | 0.228062 | budget_as_announced |
| 21 | HAR_comp | 0.029773 | 0.355373 | 0.040549 | 0.251192 | budget_as_announced |
| 21 | HAR_tqv5 | 0.028692 | 0.309122 | 0.039497 | 0.234002 | budget_as_announced |
| 5 | HAR_RS | 0.029159 | 0.384614 | 0.040905 | 0.162940 | delayed5 |
| 5 | HAR_comp | 0.030320 | 0.401408 | 0.042801 | 0.163726 | delayed5 |
| 5 | HAR_tqv5 | 0.030450 | 0.395713 | 0.043194 | 0.162894 | delayed5 |
| 21 | HAR_RS | 0.030119 | 0.348645 | 0.040883 | 0.249765 | delayed5 |
| 21 | HAR_comp | 0.031483 | 0.393496 | 0.042645 | 0.264913 | delayed5 |
| 21 | HAR_tqv5 | 0.030139 | 0.354922 | 0.040555 | 0.251770 | delayed5 |
| 5 | HAR_RS | 0.029410 | 0.373890 | 0.041412 | 0.167553 | missing_bar_interp |
| 5 | HAR_comp | 0.030156 | 0.392782 | 0.042448 | 0.167201 | missing_bar_interp |
| 5 | HAR_tqv5 | 0.029572 | 0.364044 | 0.041927 | 0.159310 | missing_bar_interp |
| 21 | HAR_RS | 0.028073 | 0.297848 | 0.038929 | 0.227500 | missing_bar_interp |
| 21 | HAR_comp | 0.029814 | 0.357640 | 0.040528 | 0.251783 | missing_bar_interp |
| 21 | HAR_tqv5 | 0.028638 | 0.307792 | 0.039394 | 0.233265 | missing_bar_interp |
| 5 | HAR_RS | 0.029669 | 0.380862 | 0.041772 | 0.168497 | special_session_carry |
| 5 | HAR_comp | 0.030369 | 0.397204 | 0.042823 | 0.167889 | special_session_carry |
| 5 | HAR_tqv5 | 0.029734 | 0.367415 | 0.042238 | 0.159914 | special_session_carry |
| 21 | HAR_RS | 0.028138 | 0.300730 | 0.039015 | 0.228622 | special_session_carry |
| 21 | HAR_comp | 0.029827 | 0.357894 | 0.040613 | 0.251578 | special_session_carry |
| 21 | HAR_tqv5 | 0.028737 | 0.311405 | 0.039527 | 0.234798 | special_session_carry |

Frequency and offset variants are in [frequency-offset-summary](validation/frequency-offset-summary.csv).

## Implementation checks

- **Exact-copy invariance:** duplicating a regressor changes forecasts by at most 1.78e-14.
- **Future-information sentinel:** randomly rescaling every feature value on or after the origin changes the origin forecast by at most 0.00e+00 across 11 tested origins.
- **Exact reproduction:** V26 paths regenerate byte-identically. V25/V26 simulators and laws are imported read-only.
- **Predecessor integrity:** 1052/1052 V26 manifest files re-hash identically, and git reports 0 modified tracked files (V1–V23).

These checks verify code and arithmetic, not future market skill. Retrospective cohorts (early/later), all h disjoint-window phases, leave-month-out and leave-top-decile-volatility-out results are reported for transparency. With 11 non-overlapping monthly windows, monthly conclusions rest on very little independent information.
