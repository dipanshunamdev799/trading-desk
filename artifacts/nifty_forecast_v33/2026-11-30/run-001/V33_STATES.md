# NIFTY V33 — Conditional market states and D8 behavior

Past-known states define diagnostics; future-defined session classes are labels only.

State cuts use development-period prior cash volatility and past momentum; expiry proximity is known contract metadata. No state is defined from the same future outcome and then fed into its forecast. The high/low known volatility split is the 2025 median prior log SD, fixed for 2026.

| target | model | state | n | brier | correct | crps |
| --- | --- | --- | --- | --- | --- | --- |
| daily | control | known_high_vol | 167 | 0.183039 | 0.742515 | 0.004184 |
| daily | control | known_low_vol | 50 | 0.206743 | 0.720000 | 0.003287 |
| daily | selected_ridge | known_high_vol | 167 | 0.188009 | 0.736527 | 0.004386 |
| daily | selected_ridge | known_low_vol | 50 | 0.225515 | 0.560000 | 0.003431 |
| daily | selected_tree | known_high_vol | 167 | 0.185764 | 0.724551 | 0.004433 |
| daily | selected_tree | known_low_vol | 50 | 0.236694 | 0.560000 | 0.003599 |
| gap | control | known_high_vol | 167 | 0.078122 | 0.922156 | 0.001565 |
| gap | control | known_low_vol | 50 | 0.110746 | 0.840000 | 0.001342 |
| gap | selected_ridge | known_high_vol | 167 | 0.078122 | 0.922156 | 0.001565 |
| gap | selected_ridge | known_low_vol | 50 | 0.110746 | 0.840000 | 0.001342 |
| gap | selected_tree | known_high_vol | 167 | 0.088357 | 0.922156 | 0.001930 |
| gap | selected_tree | known_low_vol | 50 | 0.147170 | 0.780000 | 0.001474 |
| logrange | control | known_high_vol | 167 | 0.000000 | 1.000000 | 0.002465 |
| logrange | control | known_low_vol | 50 | 0.000000 | 1.000000 | 0.002320 |
| logrange | selected_ridge | known_high_vol | 167 | 0.000000 | 1.000000 | 0.002394 |
| logrange | selected_ridge | known_low_vol | 50 | 0.000000 | 1.000000 | 0.002232 |
| logrange | selected_tree | known_high_vol | 167 | 0.000000 | 1.000000 | 0.002396 |
| logrange | selected_tree | known_low_vol | 50 | 0.000000 | 1.000000 | 0.002330 |
| logrv | control | known_high_vol | 167 | 0.000000 | 1.000000 | 0.000017 |
| logrv | control | known_low_vol | 50 | 0.000000 | 1.000000 | 0.000014 |
| logrv | selected_ridge | known_high_vol | 167 | 0.000000 | 1.000000 | 0.000016 |
| logrv | selected_ridge | known_low_vol | 50 | 0.000000 | 1.000000 | 0.000012 |
| logrv | selected_tree | known_high_vol | 167 | 0.000000 | 1.000000 | 0.000016 |
| logrv | selected_tree | known_low_vol | 50 | 0.000000 | 1.000000 | 0.000013 |
| regular | control | known_high_vol | 167 | 0.255316 | 0.508982 | 0.004082 |
| regular | control | known_low_vol | 50 | 0.241815 | 0.520000 | 0.003308 |
| regular | selected_ridge | known_high_vol | 167 | 0.257897 | 0.502994 | 0.004126 |
| regular | selected_ridge | known_low_vol | 50 | 0.257026 | 0.580000 | 0.003497 |
| regular | selected_tree | known_high_vol | 167 | 0.261407 | 0.502994 | 0.004114 |
| regular | selected_tree | known_low_vol | 50 | 0.266817 | 0.500000 | 0.003598 |

Exact D8 labels:trend if|log(C/O)|/log(H/L)≥0.65 and|C/O−1|≥0.25%;range-bound if the ratio≤0.25;reversal if the first 60 minute move has magnitude≥0.25% and its remaining-to-close move has the opposite sign;gapcontinuation if gaplog×RTHlog>0;gapreversal if<0. High/low RVuses the upper/lower past 60 matured RV5 tertile, minimum 40 observations. Expansion means annualized realizedvol≥1.25 times the prior 21 session RMS RV5 anchor. These are overlapping event probabilities, not an exhaustive mutually exclusive market-state classification.

| clock | target | model | n | brier |
| --- | --- | --- | --- | --- |
| 0855 | gap_continuation | control_joint | 216 | 0.254678 |
| 0855 | gap_continuation | historical_joint | 216 | 0.248936 |
| 0855 | gap_continuation | selected_joint | 216 | 0.260128 |
| 0855 | gap_reversal | control_joint | 216 | 0.254678 |
| 0855 | gap_reversal | historical_joint | 216 | 0.248936 |
| 0855 | gap_reversal | selected_joint | 216 | 0.260128 |
| 0855 | high_volatility | control_joint | 216 | 0.168590 |
| 0855 | high_volatility | historical_joint | 216 | 0.234281 |
| 0855 | high_volatility | selected_joint | 216 | 0.150944 |
| 0855 | low_volatility | control_joint | 216 | 0.178619 |
| 0855 | low_volatility | historical_joint | 216 | 0.214727 |
| 0855 | low_volatility | selected_joint | 216 | 0.159747 |
| 0855 | range_bound | control_joint | 216 | 0.189003 |
| 0855 | range_bound | historical_joint | 216 | 0.189977 |
| 0855 | range_bound | selected_joint | 216 | 0.190001 |
| 0855 | reversal | control_joint | 216 | 0.190019 |
| 0855 | reversal | historical_joint | 216 | 0.193386 |
| 0855 | reversal | selected_joint | 216 | 0.190168 |
| 0855 | trend | control_joint | 216 | 0.221660 |
| 0855 | trend | historical_joint | 216 | 0.218998 |
| 0855 | trend | selected_joint | 216 | 0.223434 |
| 0855 | volatility_expansion | control_joint | 216 | 0.146945 |
| 0855 | volatility_expansion | historical_joint | 216 | 0.183918 |
| 0855 | volatility_expansion | selected_joint | 216 | 0.135537 |
| 1020 | gap_continuation | control_joint | 216 | 0.189888 |
| 1020 | gap_continuation | prefix_only | 216 | 0.191649 |
| 1020 | gap_continuation | selected_joint | 216 | 0.204156 |
| 1020 | gap_reversal | control_joint | 216 | 0.189888 |
| 1020 | gap_reversal | prefix_only | 216 | 0.191649 |
| 1020 | gap_reversal | selected_joint | 216 | 0.204156 |
| 1020 | high_volatility | control_joint | 216 | 0.107353 |
| 1020 | high_volatility | prefix_only | 216 | 0.133111 |
| 1020 | high_volatility | selected_joint | 216 | 0.104690 |
| 1020 | low_volatility | control_joint | 216 | 0.132703 |
| 1020 | low_volatility | prefix_only | 216 | 0.143422 |
| 1020 | low_volatility | selected_joint | 216 | 0.123773 |
| 1020 | range_bound | control_joint | 216 | 0.187751 |
| 1020 | range_bound | prefix_only | 216 | 0.190501 |
| 1020 | range_bound | selected_joint | 216 | 0.191784 |
| 1020 | reversal | control_joint | 216 | 0.134414 |
| 1020 | reversal | prefix_only | 216 | 0.128822 |
| 1020 | reversal | selected_joint | 216 | 0.138828 |
| 1020 | trend | control_joint | 216 | 0.209850 |
| 1020 | trend | prefix_only | 216 | 0.209008 |
| 1020 | trend | selected_joint | 216 | 0.221468 |
| 1020 | volatility_expansion | control_joint | 216 | 0.100303 |
| 1020 | volatility_expansion | prefix_only | 216 | 0.135579 |
| 1020 | volatility_expansion | selected_joint | 216 | 0.095004 |
| 1500 | gap_continuation | control_joint | 216 | 0.051874 |
| 1500 | gap_continuation | prefix_only | 216 | 0.050437 |
| 1500 | gap_continuation | selected_joint | 216 | 0.050977 |
| 1500 | gap_reversal | control_joint | 216 | 0.051874 |
| 1500 | gap_reversal | prefix_only | 216 | 0.050437 |
| 1500 | gap_reversal | selected_joint | 216 | 0.050977 |
| 1500 | high_volatility | control_joint | 216 | 0.053188 |
| 1500 | high_volatility | prefix_only | 216 | 0.053446 |
| 1500 | high_volatility | selected_joint | 216 | 0.052029 |
| 1500 | low_volatility | control_joint | 216 | 0.032490 |
| 1500 | low_volatility | prefix_only | 216 | 0.033866 |
| 1500 | low_volatility | selected_joint | 216 | 0.031016 |
| 1500 | range_bound | control_joint | 216 | 0.113650 |
| 1500 | range_bound | prefix_only | 216 | 0.113335 |
| 1500 | range_bound | selected_joint | 216 | 0.117704 |
| 1500 | reversal | control_joint | 216 | 0.022940 |
| 1500 | reversal | prefix_only | 216 | 0.022825 |
| 1500 | reversal | selected_joint | 216 | 0.025783 |
| 1500 | trend | control_joint | 216 | 0.113989 |
| 1500 | trend | prefix_only | 216 | 0.113208 |
| 1500 | trend | selected_joint | 216 | 0.113819 |
| 1500 | volatility_expansion | control_joint | 216 | 0.040994 |
| 1500 | volatility_expansion | prefix_only | 216 | 0.046472 |
| 1500 | volatility_expansion | selected_joint | 216 | 0.039719 |
| previous_1815 | gap_continuation | control_joint | 216 | 0.251491 |
| previous_1815 | gap_continuation | historical_joint | 216 | 0.248936 |
| previous_1815 | gap_continuation | selected_joint | 216 | 0.248800 |
| previous_1815 | gap_reversal | control_joint | 216 | 0.251491 |
| previous_1815 | gap_reversal | historical_joint | 216 | 0.248936 |
| previous_1815 | gap_reversal | selected_joint | 216 | 0.248800 |
| previous_1815 | high_volatility | control_joint | 216 | 0.180154 |
| previous_1815 | high_volatility | historical_joint | 216 | 0.234281 |
| previous_1815 | high_volatility | selected_joint | 216 | 0.153043 |
| previous_1815 | low_volatility | control_joint | 216 | 0.177983 |
| previous_1815 | low_volatility | historical_joint | 216 | 0.214727 |
| previous_1815 | low_volatility | selected_joint | 216 | 0.161807 |
| previous_1815 | range_bound | control_joint | 216 | 0.189530 |
| previous_1815 | range_bound | historical_joint | 216 | 0.189977 |
| previous_1815 | range_bound | selected_joint | 216 | 0.189296 |
| previous_1815 | reversal | control_joint | 216 | 0.191188 |
| previous_1815 | reversal | historical_joint | 216 | 0.193386 |
| previous_1815 | reversal | selected_joint | 216 | 0.191158 |
| previous_1815 | trend | control_joint | 216 | 0.224114 |
| previous_1815 | trend | historical_joint | 216 | 0.218998 |
| previous_1815 | trend | selected_joint | 216 | 0.225300 |
| previous_1815 | volatility_expansion | control_joint | 216 | 0.148374 |
| previous_1815 | volatility_expansion | historical_joint | 216 | 0.183918 |
| previous_1815 | volatility_expansion | selected_joint | 216 | 0.135057 |

Conditional subsamples are smaller than 217 and have no separate promotion family. [Monthly/candidate stability](evaluation/months.csv), [ESS and disjoint counts](evaluation/nonoverlap-and-ESS.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
