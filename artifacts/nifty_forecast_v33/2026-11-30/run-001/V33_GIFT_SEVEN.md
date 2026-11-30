# NIFTY V33 — Seven-session GIFT weighting

The five predetermined seven-session weights do not establish a superior replacement for the latest eligible GIFT signal.

Each history uses sessions t−7…t−1 and keeps current eligible GIFT separate. Raw price levels are never averaged. The source signal is the vendor alias log change against the previous matched 15:30 anchor. Equal weights are 1/7; linear weights are 1…7 normalized; exponential weights are 0.5^6…1 normalized. Volatility weights use inverse past 21 session signal SD, minimum 10 valid observations and 0.0005 floor. Reliability weights use inverse mean absolute past 42 session matured opening errors, minimum 10 and 0.0005 floor, estimated before each historical signal. If the seven source observations/weights are incomplete the aggregate is missing and the model falls back through the training-only scaler. Basislevel is diagnostic because dated GIFTcontract mapping is unavailable.

## Exact protected references

V16:248 mornings, Brier 0.100841452503,accuracy 88.70967742%,CRPS 0.001458802494; maximum replay error 8.67 e-19. V17 raw-overnight remains a distinct 0.100795063107 recipe on 248 mornings. Both are 08:55 same-session official opening gaps, not regular-session or monthly forecasts.

## Added historical GIFT head,2026

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy | scheme |
| --- | --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.002890 | -0.003837 | -0.001718 | -0.000059 | 0.737327 | equal |
| gap | 217 | 0.000724 | 0.000481 | 0.001023 | 0.000026 | 0.894009 | equal |
| logrange | 217 | 0.000762 | 0.000728 | 0.000805 | -0.000021 | 1.000000 | equal |
| logrv | 217 | 0.006299 | 0.005132 | 0.007744 | -1.04358e-08 | 1.000000 | equal |
| regular | 217 | -0.000150 | 0.001965 | -0.002767 | -0.000028 | 0.534562 | equal |
| daily | 217 | 0.001391 | 0.003069 | -0.000685 | -0.000026 | 0.737327 | linear |
| gap | 217 | -0.000709 | -0.002249 | 0.001197 | 0.000028 | 0.894009 | linear |
| logrange | 217 | 0.001257 | 0.000646 | 0.002012 | -5.88752e-06 | 1.000000 | linear |
| logrv | 217 | 0.005420 | 0.003064 | 0.008335 | 1.75951e-09 | 1.000000 | linear |
| regular | 217 | 0.000745 | 0.003050 | -0.002107 | 5.22727e-06 | 0.543779 | linear |
| daily | 217 | -0.000695 | -0.001893 | 0.000788 | -0.000014 | 0.751152 | exponential |
| gap | 217 | -0.001158 | -0.002102 | 8.85954e-06 | 0.000024 | 0.903226 | exponential |
| logrange | 217 | -0.001016 | -0.002431 | 0.000734 | -0.000016 | 1.000000 | exponential |
| logrv | 217 | 0.005768 | 0.004223 | 0.007679 | -1.02356e-08 | 1.000000 | exponential |
| regular | 217 | -0.001338 | -0.000543 | -0.002321 | -7.98577e-06 | 0.520737 | exponential |
| daily | 217 | -0.001549 | -0.001064 | -0.002148 | -0.000041 | 0.746544 | volnorm |
| gap | 217 | 0.000298 | -0.000301 | 0.001040 | 0.000022 | 0.903226 | volnorm |
| logrange | 217 | -0.001152 | -0.002733 | 0.000802 | -0.000037 | 1.000000 | volnorm |
| logrv | 217 | 0.011666 | 0.012014 | 0.011236 | 4.67798e-08 | 1.000000 | volnorm |
| regular | 217 | -0.000465 | 0.000539 | -0.001708 | -0.000015 | 0.534562 | volnorm |
| daily | 217 | -0.000307 | 0.001151 | -0.002111 | -0.000034 | 0.741935 | reliability |
| gap | 217 | 0.000400 | -0.000020 | 0.000919 | 0.000025 | 0.898618 | reliability |
| logrange | 217 | -0.001872 | -0.003977 | 0.000733 | -0.000038 | 1.000000 | reliability |
| logrv | 217 | 0.009249 | 0.010851 | 0.007266 | 4.02363e-08 | 1.000000 | reliability |
| regular | 217 | 0.000060 | 0.002108 | -0.002475 | -0.000010 | 0.525346 | reliability |

Positive gain favors the history head beyond the same current-GIFT/price control. No seven-session head was nominated for the primary family in development. Picking a favorable 2026 weight after seeing this table would be a new exposed selection.

Gap continuation/reversal are separately predicted labels:

| target | model | n | brier |
| --- | --- | --- | --- |
| gap_continuation | control | 217 | 0.253062 |
| gap_continuation | gift7_equal | 217 | 0.251678 |
| gap_continuation | gift7_exponential | 217 | 0.253668 |
| gap_continuation | gift7_linear | 217 | 0.252924 |
| gap_continuation | gift7_reliability | 217 | 0.252077 |
| gap_continuation | gift7_volnorm | 217 | 0.252298 |
| gap_reversal | control | 217 | 0.253062 |
| gap_reversal | gift7_equal | 217 | 0.251678 |
| gap_reversal | gift7_exponential | 217 | 0.253668 |
| gap_reversal | gift7_linear | 217 | 0.252924 |
| gap_reversal | gift7_reliability | 217 | 0.252077 |
| gap_reversal | gift7_volnorm | 217 | 0.252298 |

[Calendar roll sensitivity](evaluation/GIFT-calendar-roll-sensitivity.csv) uses the inherited broad final 7/first 2 session guard; it is not exact rollover identification. Freshness, absent original vendor receipts, and alias/expiry ambiguity persist. The strongest opening evidence is inherited and exactly reproduced, not a new seven-session discovery.

## Strict observed support and simpler GIFT-only control

A separate exposed sensitivity keeps only origins and training rows with an observed latest signal and all seven lagged signals. There are 171 confirmation dates per scheme. Directional additions generally worsen the simpler latest-only ridge. Risk is a different result:equal weighting reduces RV log point loss 0.439610→0.373279;past reliability 0.439804→0.364913;volatility normalization 0.439804→0.368636. Their paired 21/42 bounds versus the GIFT-only risk model are positive. Those are secondary risk findings, not opening/daily-direction improvements or proof of superiority to HF/HAR/IVrisk.

| target | scheme | n | baseline | candidate | gain | CRPS_gain | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| daily | gift7_equal | 171 | 0.191353 | 0.192084 | -0.000731 | -0.000025 | -0.003970 | 0.001954 | -0.003482 | 0.001788 |
| daily | gift7_exponential | 171 | 0.191353 | 0.192870 | -0.001517 | -0.000035 | -0.004115 | 0.000566 | -0.004466 | 0.000762 |
| daily | gift7_linear | 171 | 0.191353 | 0.192278 | -0.000925 | -0.000020 | -0.002228 | 0.000269 | -0.002137 | 0.000143 |
| daily | gift7_reliability | 171 | 0.191182 | 0.191944 | -0.000762 | -0.000017 | -0.002978 | 0.000812 | -0.002721 | 0.000818 |
| daily | gift7_volnorm | 171 | 0.191182 | 0.191847 | -0.000664 | -0.000014 | -0.002576 | 0.000838 | -0.002314 | 0.000990 |
| gap | gift7_equal | 171 | 0.085731 | 0.086025 | -0.000294 | 0.000011 | -0.002630 | 0.001737 | -0.002237 | 0.001594 |
| gap | gift7_exponential | 171 | 0.085731 | 0.087091 | -0.001360 | -0.000031 | -0.005381 | 0.002609 | -0.004925 | 0.002640 |
| gap | gift7_linear | 171 | 0.085731 | 0.086565 | -0.000834 | -7.85242e-06 | -0.003487 | 0.001678 | -0.003618 | 0.002112 |
| gap | gift7_reliability | 171 | 0.086925 | 0.087443 | -0.000518 | -1.20734e-06 | -0.002111 | 0.001050 | -0.001758 | 0.000599 |
| gap | gift7_volnorm | 171 | 0.086925 | 0.086884 | 0.000041 | 8.20672e-06 | -0.001995 | 0.001876 | -0.001797 | 0.001641 |
| logrange | gift7_equal | 171 | 0.211034 | 0.192591 | 0.018444 | 0.000138 | -0.001879 | 0.043324 | -0.001654 | 0.042413 |
| logrange | gift7_exponential | 171 | 0.211034 | 0.199062 | 0.011972 | 0.000074 | -0.002812 | 0.027723 | -0.000667 | 0.024176 |
| logrange | gift7_linear | 171 | 0.211034 | 0.190234 | 0.020801 | 0.000138 | -0.000508 | 0.044695 | -0.001436 | 0.042124 |
| logrange | gift7_reliability | 171 | 0.211133 | 0.192343 | 0.018790 | 0.000148 | -0.002712 | 0.044707 | -0.001738 | 0.044117 |
| logrange | gift7_volnorm | 171 | 0.211133 | 0.192838 | 0.018295 | 0.000140 | -0.001953 | 0.041284 | -0.000178 | 0.041792 |
| logrv | gift7_equal | 171 | 0.439610 | 0.373279 | 0.066331 | 1.11011e-06 | 0.007282 | 0.135412 | 0.001020 | 0.133879 |
| logrv | gift7_exponential | 171 | 0.439610 | 0.402904 | 0.036706 | 5.01584e-07 | -0.002607 | 0.080098 | -0.003496 | 0.075471 |
| logrv | gift7_linear | 171 | 0.439610 | 0.379115 | 0.060495 | 9.15737e-07 | 0.003969 | 0.126877 | -0.003819 | 0.124905 |
| logrv | gift7_reliability | 171 | 0.439804 | 0.364913 | 0.074891 | 1.28884e-06 | 0.011138 | 0.151213 | 0.002686 | 0.151490 |
| logrv | gift7_volnorm | 171 | 0.439804 | 0.368636 | 0.071168 | 1.24787e-06 | 0.014000 | 0.135585 | 0.008101 | 0.136709 |
| regular | gift7_equal | 171 | 0.252098 | 0.255003 | -0.002905 | -0.000025 | -0.007332 | 0.000969 | -0.005654 | -0.000332 |
| regular | gift7_exponential | 171 | 0.252098 | 0.253026 | -0.000928 | -0.000012 | -0.003238 | 0.001235 | -0.003278 | 0.001401 |
| regular | gift7_linear | 171 | 0.252098 | 0.253664 | -0.001566 | -0.000017 | -0.003752 | 0.000711 | -0.003550 | 0.000918 |
| regular | gift7_reliability | 171 | 0.251612 | 0.253838 | -0.002226 | -0.000014 | -0.006248 | 0.002167 | -0.005016 | 0.000493 |
| regular | gift7_volnorm | 171 | 0.251612 | 0.252459 | -0.000847 | -8.25901e-06 | -0.005148 | 0.003831 | -0.003566 | 0.002351 |

| target | scheme | parent | n | candidate | parent_loss | gain | CRPS_gain | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logrv | gift7_equal | Gaussian_EGARCH | 171 | 0.373279 | 0.394573 | 0.021294 | -2.07103e-06 | -0.090062 | 0.122294 | -0.091785 | 0.106658 |
| logrv | gift7_equal | HAR | 171 | 0.373279 | 0.263601 | -0.109677 | -3.86289e-06 | -0.216999 | -0.010498 | -0.209041 | -0.007094 |
| logrv | gift7_equal | Student_EGARCH | 171 | 0.373279 | 0.426116 | 0.052838 | -2.84216e-06 | -0.066226 | 0.161259 | -0.061363 | 0.142949 |
| logrv | gift7_equal | control | 171 | 0.373279 | 0.355144 | -0.018135 | -3.29365e-06 | -0.122223 | 0.090236 | -0.105181 | 0.060307 |
| logrv | gift7_equal | price | 171 | 0.373279 | 0.352128 | -0.021151 | -3.23207e-06 | -0.124791 | 0.089777 | -0.107382 | 0.062499 |
| logrv | gift7_equal | raw_IV_mapped | 171 | 0.373279 | 0.432921 | 0.059642 | 2.73824e-07 | -0.114180 | 0.205264 | -0.097385 | 0.209034 |
| logrv | gift7_exponential | Gaussian_EGARCH | 171 | 0.402904 | 0.394573 | -0.008332 | -2.67956e-06 | -0.117764 | 0.081204 | -0.111808 | 0.074081 |
| logrv | gift7_exponential | HAR | 171 | 0.402904 | 0.263601 | -0.139303 | -4.47142e-06 | -0.251212 | -0.029038 | -0.238656 | -0.021749 |
| logrv | gift7_exponential | Student_EGARCH | 171 | 0.402904 | 0.426116 | 0.023212 | -3.45069e-06 | -0.098894 | 0.140751 | -0.093285 | 0.126570 |
| logrv | gift7_exponential | control | 171 | 0.402904 | 0.355144 | -0.047760 | -3.90218e-06 | -0.154323 | 0.060749 | -0.125668 | 0.033217 |
| logrv | gift7_exponential | price | 171 | 0.402904 | 0.352128 | -0.050776 | -3.8406e-06 | -0.159142 | 0.061095 | -0.130579 | 0.035273 |
| logrv | gift7_exponential | raw_IV_mapped | 171 | 0.402904 | 0.432921 | 0.030017 | -3.34706e-07 | -0.127716 | 0.164464 | -0.112813 | 0.162322 |
| logrv | gift7_linear | Gaussian_EGARCH | 171 | 0.379115 | 0.394573 | 0.015458 | -2.2654e-06 | -0.096310 | 0.109295 | -0.100063 | 0.096342 |
| logrv | gift7_linear | HAR | 171 | 0.379115 | 0.263601 | -0.115514 | -4.05727e-06 | -0.223322 | -0.012003 | -0.217755 | -0.005018 |
| logrv | gift7_linear | Student_EGARCH | 171 | 0.379115 | 0.426116 | 0.047001 | -3.03653e-06 | -0.075350 | 0.157364 | -0.069677 | 0.142927 |
| logrv | gift7_linear | control | 171 | 0.379115 | 0.355144 | -0.023971 | -3.48802e-06 | -0.124122 | 0.084513 | -0.109032 | 0.051352 |
| logrv | gift7_linear | price | 171 | 0.379115 | 0.352128 | -0.026987 | -3.42645e-06 | -0.129325 | 0.083928 | -0.113091 | 0.053571 |
| logrv | gift7_linear | raw_IV_mapped | 171 | 0.379115 | 0.432921 | 0.053806 | 7.94477e-08 | -0.117233 | 0.195968 | -0.105293 | 0.204331 |
| logrv | gift7_reliability | Gaussian_EGARCH | 171 | 0.364913 | 0.394573 | 0.029660 | -1.9247e-06 | -0.085086 | 0.130086 | -0.088564 | 0.118502 |
| logrv | gift7_reliability | HAR | 171 | 0.364913 | 0.263601 | -0.101312 | -3.71656e-06 | -0.211971 | -0.004906 | -0.202305 | 0.000691 |
| logrv | gift7_reliability | Student_EGARCH | 171 | 0.364913 | 0.426116 | 0.061204 | -2.69582e-06 | -0.056154 | 0.168393 | -0.056016 | 0.149499 |
| logrv | gift7_reliability | control | 171 | 0.364913 | 0.355144 | -0.009769 | -3.14732e-06 | -0.113321 | 0.098355 | -0.100071 | 0.069614 |
| logrv | gift7_reliability | price | 171 | 0.364913 | 0.352128 | -0.012785 | -3.08574e-06 | -0.117676 | 0.094931 | -0.101558 | 0.074188 |
| logrv | gift7_reliability | raw_IV_mapped | 171 | 0.364913 | 0.432921 | 0.068008 | 4.20155e-07 | -0.108102 | 0.210603 | -0.090979 | 0.223023 |
| logrv | gift7_volnorm | Gaussian_EGARCH | 171 | 0.368636 | 0.394573 | 0.025936 | -1.96567e-06 | -0.086126 | 0.122987 | -0.090355 | 0.115103 |
| logrv | gift7_volnorm | HAR | 171 | 0.368636 | 0.263601 | -0.105035 | -3.75754e-06 | -0.210374 | -0.007685 | -0.203010 | -0.004690 |
| logrv | gift7_volnorm | Student_EGARCH | 171 | 0.368636 | 0.426116 | 0.057480 | -2.7368e-06 | -0.062392 | 0.164517 | -0.061110 | 0.147928 |
| logrv | gift7_volnorm | control | 171 | 0.368636 | 0.355144 | -0.013492 | -3.18829e-06 | -0.118929 | 0.096316 | -0.100091 | 0.068291 |
| logrv | gift7_volnorm | price | 171 | 0.368636 | 0.352128 | -0.016508 | -3.12671e-06 | -0.122847 | 0.094615 | -0.102989 | 0.071163 |
| logrv | gift7_volnorm | raw_IV_mapped | 171 | 0.368636 | 0.432921 | 0.064285 | 3.79181e-07 | -0.106078 | 0.202290 | -0.089144 | 0.210600 |

The stronger-parent rows use the exact same 171 dates:HARlog RVpoint loss 0.263601 is better than every weighted-history model, and the price/GIFTcontrol 0.355144 also remains better. These extra checks were not used to change development nominations or the 72 cell primary family. [Direct GIFT-centered daily baseline](secondary/GIFT-only-daily-scores.csv.gz) scores 0.187683 Brier/72.86% accuracy on 210 dates; compare its sample with the 217 date control before ranking.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
