# NIFTY V33 — Complementarity and multi-factor models

Development-selected combinations do not beat every strong eligible same-clock benchmark.

The development nominations were frozen before 2026 scoring:

| target | groups |
| --- | --- |
| gap | None; exact control |
| regular | technical + global + previous |
| daily | technical |
| logrv | iv + hf + global |
| logrange | global + iv + hf |

Each of 18 source heads was screened at 08:55 on 2025 walk-forward observations for five primitive objectives. At most the top 3 positive groups were retained. Confirmatory candidates areselected_ridge,selected_tree,best_single,and fixed 50/50 selected/control pool at four core clocks; intraday uses unknownremaining in place ofregular and suffix 1 mrisk in place offull RV5. There are 72 candidate target/clock/model cells. Ten other clocks use only frozen control/selected_ridge/historical and strong baseline diagnostics. Eighteen individual-head 2026 screens and all broader mechanisms remain exposed secondary evidence.

| clock | target | model | gain_vs_control | later_gain | paired_parent_count | beat_every_eligible_parent_with_basic_gates | family_max_p | status | qualifies |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0855 | daily | best_single | -0.008150 | -0.000203 | 11 | False | 1.000000 | Failed hypothesis | False |
| 0855 | daily | equal_pool | -0.002947 | 0.000594 | 11 | False | 1.000000 | Failed hypothesis | False |
| 0855 | daily | selected_ridge | -0.008150 | -0.000203 | 11 | False | 1.000000 | Failed hypothesis | False |
| 0855 | daily | selected_tree | -0.008998 | -0.012546 | 11 | False | 1.000000 | Failed hypothesis | False |
| 0855 | gap | best_single | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| 0855 | gap | equal_pool | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| 0855 | gap | selected_ridge | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| 0855 | gap | selected_tree | -0.016269 | -0.027858 | 13 | False | 1.000000 | Failed hypothesis | False |
| 0855 | logrange | best_single | -0.003828 | -0.000343 | 10 | False | 1.000000 | Failed hypothesis | False |
| 0855 | logrange | equal_pool | 0.011811 | 0.016754 | 10 | False | 0.640000 | Small uncertain improvement | False |
| 0855 | logrange | selected_ridge | 0.016353 | 0.025780 | 10 | False | 0.510000 | Small uncertain improvement | False |
| 0855 | logrange | selected_tree | 0.008865 | 0.022796 | 10 | False | 0.770000 | Small uncertain improvement | False |
| 0855 | logrv | best_single | 0.047018 | 0.055758 | 10 | False | 0.420000 | Small uncertain improvement | False |
| 0855 | logrv | equal_pool | 0.062780 | 0.054552 | 10 | False | 0.200000 | Small uncertain improvement | False |
| 0855 | logrv | selected_ridge | 0.096883 | 0.080557 | 10 | False | 0.080000 | Promising retrospective evidence | False |
| 0855 | logrv | selected_tree | 0.103533 | 0.092783 | 10 | False | 0.050000 | Promising retrospective evidence | False |
| 0855 | regular | best_single | -0.003787 | -0.002651 | 12 | False | 1.000000 | Failed hypothesis | False |
| 0855 | regular | equal_pool | -0.000718 | -0.001200 | 12 | False | 1.000000 | Failed hypothesis | False |
| 0855 | regular | selected_ridge | -0.005492 | -0.007086 | 12 | False | 1.000000 | Failed hypothesis | False |
| 0855 | regular | selected_tree | -0.010449 | -0.009595 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1020 | daily | best_single | -0.005234 | -0.001229 | 11 | False | 1.000000 | Failed hypothesis | False |
| 1020 | daily | equal_pool | -0.002111 | -0.000483 | 11 | False | 1.000000 | Failed hypothesis | False |
| 1020 | daily | selected_ridge | -0.005234 | -0.001229 | 11 | False | 1.000000 | Failed hypothesis | False |
| 1020 | daily | selected_tree | -0.008426 | -0.009128 | 11 | False | 1.000000 | Failed hypothesis | False |
| 1020 | logrange | best_single | -0.002846 | 0.000023 | 10 | False | 1.000000 | Failed hypothesis | False |
| 1020 | logrange | equal_pool | 0.008001 | 0.015713 | 10 | False | 0.810000 | Small uncertain improvement | False |
| 1020 | logrange | selected_ridge | 0.009959 | 0.025308 | 10 | False | 0.740000 | Small uncertain improvement | False |
| 1020 | logrange | selected_tree | 0.023013 | 0.046333 | 10 | False | 0.240000 | Small uncertain improvement | False |
| 1020 | remaining | best_single | -0.007878 | -0.008940 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1020 | remaining | equal_pool | -0.004712 | -0.012218 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1020 | remaining | selected_ridge | -0.014262 | -0.028810 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1020 | remaining | selected_tree | -0.008525 | -0.018508 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1020 | suffix_logrv | best_single | 0.023766 | 0.046878 | 10 | False | 0.760000 | Small uncertain improvement | False |
| 1020 | suffix_logrv | equal_pool | 0.032518 | 0.053704 | 10 | False | 0.610000 | Small uncertain improvement | False |
| 1020 | suffix_logrv | selected_ridge | 0.044313 | 0.087126 | 10 | False | 0.470000 | Small uncertain improvement | False |
| 1020 | suffix_logrv | selected_tree | 0.068161 | 0.096652 | 10 | False | 0.150000 | Small uncertain improvement | False |
| 1500 | daily | best_single | 0.001066 | 9.76563e-06 | 11 | False | 1.000000 | Small uncertain improvement | False |
| 1500 | daily | equal_pool | 0.000654 | 0.000185 | 11 | False | 1.000000 | Small uncertain improvement | False |
| 1500 | daily | selected_ridge | 0.001066 | 9.76563e-06 | 11 | False | 1.000000 | Small uncertain improvement | False |
| 1500 | daily | selected_tree | -0.013485 | -0.000444 | 11 | False | 1.000000 | Failed hypothesis | False |
| 1500 | logrange | best_single | -0.000307 | 0.000541 | 10 | False | 1.000000 | Failed hypothesis | False |
| 1500 | logrange | equal_pool | 0.003572 | 0.007468 | 10 | False | 0.980000 | Small uncertain improvement | False |
| 1500 | logrange | selected_ridge | 0.003858 | 0.011250 | 10 | False | 0.980000 | Small uncertain improvement | False |
| 1500 | logrange | selected_tree | 0.023771 | 0.043918 | 10 | False | 0.230000 | Small uncertain improvement | False |
| 1500 | remaining | best_single | 0.004184 | 0.006324 | 12 | False | 0.910000 | Small uncertain improvement | False |
| 1500 | remaining | equal_pool | 0.002541 | 0.007266 | 12 | False | 0.980000 | Small uncertain improvement | False |
| 1500 | remaining | selected_ridge | -0.000345 | 0.009046 | 12 | False | 1.000000 | Failed hypothesis | False |
| 1500 | remaining | selected_tree | 0.001242 | 0.010262 | 12 | False | 1.000000 | Small uncertain improvement | False |
| 1500 | suffix_logrv | best_single | -0.026386 | -0.010515 | 10 | False | 1.000000 | Failed hypothesis | False |
| 1500 | suffix_logrv | equal_pool | -0.003277 | 0.006355 | 10 | False | 1.000000 | Failed hypothesis | False |
| 1500 | suffix_logrv | selected_ridge | -0.022706 | 0.003256 | 10 | False | 1.000000 | Failed hypothesis | False |
| 1500 | suffix_logrv | selected_tree | -0.021390 | -0.080096 | 10 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | daily | best_single | -0.003967 | -0.001243 | 11 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | daily | equal_pool | -0.001750 | -0.000450 | 11 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | daily | selected_ridge | -0.003967 | -0.001243 | 11 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | daily | selected_tree | -0.014319 | -0.012409 | 11 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | gap | best_single | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | gap | equal_pool | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | gap | selected_ridge | 0.000000 | 0.000000 | 13 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | gap | selected_tree | 0.009100 | 0.006709 | 13 | False | 0.590000 | Small uncertain improvement | False |
| previous_1815 | logrange | best_single | -0.000345 | -0.001729 | 10 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | logrange | equal_pool | 0.010427 | 0.011897 | 10 | False | 0.700000 | Small uncertain improvement | False |
| previous_1815 | logrange | selected_ridge | 0.015319 | 0.018595 | 10 | False | 0.520000 | Small uncertain improvement | False |
| previous_1815 | logrange | selected_tree | 0.011907 | 0.019291 | 10 | False | 0.640000 | Small uncertain improvement | False |
| previous_1815 | logrv | best_single | 0.056407 | 0.035322 | 10 | False | 0.260000 | Small uncertain improvement | False |
| previous_1815 | logrv | equal_pool | 0.078790 | 0.053122 | 10 | False | 0.120000 | Small uncertain improvement | False |
| previous_1815 | logrv | selected_ridge | 0.135175 | 0.082081 | 10 | False | 0.050000 | Promising retrospective evidence | False |
| previous_1815 | logrv | selected_tree | 0.152999 | 0.104171 | 10 | False | 0.030000 | Promising retrospective evidence | False |
| previous_1815 | regular | best_single | -0.004766 | -0.006741 | 12 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | regular | equal_pool | -0.003217 | -0.002556 | 12 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | regular | selected_ridge | -0.009242 | -0.008903 | 12 | False | 1.000000 | Failed hypothesis | False |
| previous_1815 | regular | selected_tree | -0.010570 | -0.010784 | 12 | False | 1.000000 | Failed hypothesis | False |

The combination of IV/HF/global improves some daily risk point scores relative to the compact control. Removingglobal can improve its 2026 point score; the selected combination is not proof of genuine complementarity. Technicals nominated in 2025 fail to retain a daily directional gain in 2026. [Removal and placebo contrasts](evaluation/secondary-matched.csv), [group redundancy](evaluation/redundancy.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
