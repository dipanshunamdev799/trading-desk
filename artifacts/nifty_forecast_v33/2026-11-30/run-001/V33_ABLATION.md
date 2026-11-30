# NIFTY V33 — Feature removal, redundancy and falsification

Useful-looking combinations weaken when compared with removals, timing controls and strong parents.

Development-only group nominations are fixed. The 2026 ablation family removes each nominated group, delays only added group inputs 5 sessions, replaces only added inputs with seeded earlier rows, and changes the historical fit window from 252 to 126. Baseline price/GIFT/prefix information stays contemporaneous. Randomized timing uses only previously available rows, not future data. Complete-case-origin flags preserve missing-data sensitivity without silently changing the main population.

| target | model | n | gain | crps_gain | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| daily | delay5 | 217 | 0.001523 | 0.000073 | -0.006670 | 0.009399 | -0.006493 | 0.008267 |
| daily | history126 | 217 | -0.004075 | -0.000028 | -0.014983 | 0.006607 | -0.015590 | 0.005646 |
| daily | remove_technical | 217 | 0.008150 | 0.000188 | -0.000020 | 0.016017 | 0.001708 | 0.016462 |
| daily | timing_randomized | 217 | 0.006328 | 0.000143 | -0.004654 | 0.017410 | -0.003442 | 0.017607 |
| gap | delay5 | 217 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| gap | history126 | 217 | -0.014357 | -0.000181 | -0.029000 | -0.002929 | -0.031837 | -0.003069 |
| gap | timing_randomized | 217 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| logrange | delay5 | 217 | -0.014231 | -0.000071 | -0.036232 | 0.006140 | -0.033679 | 0.006071 |
| logrange | history126 | 217 | 0.001319 | 9.41997e-06 | -0.011585 | 0.013717 | -0.011049 | 0.013315 |
| logrange | remove_global | 217 | -0.000640 | 0.000015 | -0.013406 | 0.010529 | -0.014326 | 0.012117 |
| logrange | remove_hf | 217 | -0.009998 | -0.000069 | -0.017681 | -0.003272 | -0.016537 | -0.004241 |
| logrange | remove_iv | 217 | -0.003663 | -0.000020 | -0.008366 | 0.000492 | -0.007808 | 0.000026 |
| logrange | timing_randomized | 217 | -0.022506 | -0.000127 | -0.045686 | -0.002643 | -0.041677 | -0.002020 |
| logrv | delay5 | 217 | -0.077380 | -1.12013e-06 | -0.124686 | -0.029558 | -0.118286 | -0.026721 |
| logrv | history126 | 217 | -0.012603 | -6.53069e-07 | -0.061522 | 0.027760 | -0.062503 | 0.026240 |
| logrv | remove_global | 217 | 0.002729 | 3.09588e-07 | -0.031245 | 0.027404 | -0.025303 | 0.026289 |
| logrv | remove_hf | 217 | -0.054809 | -1.09336e-06 | -0.092629 | -0.017668 | -0.092853 | -0.018441 |
| logrv | remove_iv | 217 | -0.006132 | -1.44848e-07 | -0.026564 | 0.015650 | -0.020828 | 0.012011 |
| logrv | timing_randomized | 217 | -0.092198 | -1.27179e-06 | -0.173484 | -0.023465 | -0.157970 | -0.028355 |
| regular | delay5 | 217 | -0.000479 | -0.000064 | -0.013698 | 0.012733 | -0.011318 | 0.010756 |
| regular | history126 | 217 | -0.011242 | -0.000060 | -0.026716 | 0.003654 | -0.023698 | 0.001569 |
| regular | remove_global | 217 | 0.000853 | 0.000026 | -0.006564 | 0.007605 | -0.006722 | 0.007271 |
| regular | remove_previous | 217 | -0.000827 | -9.75865e-06 | -0.007954 | 0.005939 | -0.005100 | 0.004457 |
| regular | remove_technical | 217 | 0.005444 | 0.000048 | 0.001769 | 0.009582 | 0.002203 | 0.009486 |
| regular | timing_randomized | 217 | -0.005060 | -0.000023 | -0.017126 | 0.006614 | -0.014106 | 0.005225 |

For the selected daily technical model, removingtechnical improves Brier by 0.008150. Delay/randomization therefore does not leave a robust case for the added technical mechanism. Risk groups provide more favorable own-control changes, but complementarity must survive removals and all strong parents.

| group1 | group2 | max_abs_pair_correlation | feature1 | feature2 |
| --- | --- | --- | --- | --- |
| previous | technical | 0.728208 | a_consecutive_closes | b_ema5_slope |
| domestic | technical | 0.316907 | a_dom_niftymidcap150_r5 | b_ema5_slope |
| domestic | previous | 0.254023 | a_dom_niftymidcap150_r5 | b_consecutive_closes |
| domestic | futures | 0.191764 | a_dom_niftymetal | b_front_basis |
| domestic | options | 0.171258 | a_dom_niftynext50_r5 | b_call_peak_moneyness |
| domestic | global | 0.249179 | a_dom_niftymetal | b_global_uk_r1 |
| domestic | participants | 0.258564 | a_dom_niftymidcap150_r5 | b_DII_index_futures_own_ratio |
| domestic | hf | 0.196387 | a_dom_niftysmallcap250_r5 | b_hf_logrv |
| domestic | iv | 0.283056 | a_dom_niftymidcap150_r5 | b_iv_gap |
| domestic | gift_detail | 0.196314 | a_dom_niftyfinancialservices | b_gift_past_divergence |
| domestic | gift7_equal | 0.315558 | a_dom_niftyit | b_gift7_equal |
| domestic | gift7_linear | 0.325160 | a_dom_niftysmallcap250_r5 | b_gift7_linear |
| domestic | gift7_exponential | 0.190605 | a_dom_niftysmallcap250_r5 | b_gift7_exponential |
| domestic | gift7_volnorm | 0.279116 | a_dom_niftysmallcap250_r5 | b_gift7_volnorm |
| domestic | gift7_reliability | 0.277568 | a_dom_niftysmallcap250_r5 | b_gift7_reliability |
| futures | technical | 0.399845 | a_curve_30d | b_macd |
| futures | previous | 0.198238 | a_curve_30d | b_consecutive_closes |
| futures | options | 0.357680 | a_roll_event | b_call_vol_oi |
| futures | global | 0.101939 | a_front_oi_change_over_volume | b_global_hong_kong_r1 |
| futures | participants | 0.483076 | a_curve_30d | b_Client_index_futures_own_ratio |
| futures | hf | 0.163575 | a_front_volume_share | b_hf_logrv5 |
| futures | iv | 0.525906 | a_curve_30d | b_iv_prev |
| futures | gift_detail | 0.765846 | a_front_basis | b_gift_cash_basis |
| futures | gift7_equal | 0.170402 | a_ordinary_oi_5 | b_gift7_equal |
| futures | gift7_linear | 0.278353 | a_ordinary_oi_5 | b_gift7_linear |
| futures | gift7_exponential | 0.201689 | a_ordinary_oi_5 | b_gift7_exponential |
| futures | gift7_volnorm | 0.208723 | a_ordinary_oi_5 | b_gift7_volnorm |
| futures | gift7_reliability | 0.210793 | a_ordinary_oi_5 | b_gift7_reliability |
| options | technical | 0.680661 | a_oi_pc | b_ema5_slope |
| options | previous | 0.698044 | a_oi_pc_change | b_close_location |
| options | participants | 0.411294 | a_oi_pc | b_FII_index_futures_d1 |
| global | technical | 0.431933 | a_global_hong_kong_r1 | b_ema21_accel |
| global | previous | 0.578074 | a_global_hong_kong_r1 | b_prior_gap |
| global | options | 0.206201 | a_global_hong_kong_r1 | b_oi_pc_change |
| global | participants | 0.170944 | a_global_us_r1 | b_FII_index_futures_d5 |

[All pairwise group redundancies](evaluation/redundancy.csv), [training-only hierarchical correlation clusters](evaluation/feature-correlation-clusters.csv), [exact duplicate-invariance checks](audit/poison-duplicate-checks.csv), [strict-grid sensitivity](evaluation/strict-minute-sensitivity.csv), [raw technical source poison](audit/raw-technical-source-poison.csv). Correlation is a descriptive redundancy diagnostic, not a full-period feature-selection rule.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
