# NIFTY V33 — D4 unknown remaining session and next full session

The still-unknown suffix remains difficult even when the final full-day outcome is easy to nowcast.

D4 uses the latest authenticated cash minuteclose whose close+60 seconds is no later than issue. The target is official close / buffered mark−1. Full-day sign/range laws, unknown suffix laws, and next-full-session laws are separate. The jointprefix_onlylaw keeps the exact observed opening/close path/high/low and draws only a historical unknown suffix. It is the relevant observed-prefix baseline.

| clock | model | n | brier | correct | balanced_accuracy | crps | cover80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1020 | neutral | 216 | 0.250000 | 0.490741 | 0.500000 | 0.003094 | 0.736111 |
| 1020 | historical | 216 | 0.251157 | 0.449074 | 0.445712 | 0.003105 | 0.731481 |
| 1020 | Gaussian | 216 | 0.251502 | 0.490741 | 0.487822 | 0.003099 | 0.759259 |
| 1020 | Gaussian_EGARCH | 216 | 0.251737 | 0.467593 | 0.465094 | 0.003065 | 0.833333 |
| 1020 | Student_EGARCH | 216 | 0.251768 | 0.476852 | 0.474185 | 0.003054 | 0.814815 |
| 1020 | GARCH | 216 | 0.252180 | 0.476852 | 0.474185 | 0.003088 | 0.787037 |
| 1020 | Student | 216 | 0.252315 | 0.490741 | 0.487822 | 0.003101 | 0.731481 |
| 1020 | gap_conditional | 216 | 0.254412 | 0.472222 | 0.472041 | 0.003103 | 0.800926 |
| 1020 | price | 216 | 0.260871 | 0.481481 | 0.481818 | 0.003150 | 0.796296 |
| 1020 | control | 216 | 0.262126 | 0.462963 | 0.463293 | 0.003149 | 0.791667 |
| 1020 | equal_pool | 216 | 0.266837 | 0.462963 | 0.463808 | 0.003208 | 0.810185 |
| 1020 | best_single | 216 | 0.270003 | 0.453704 | 0.455232 | 0.003199 | 0.791667 |
| 1020 | selected_tree | 216 | 0.270650 | 0.481481 | 0.482504 | 0.003229 | 0.791667 |
| 1020 | reversal | 216 | 0.275341 | 0.513889 | 0.513979 | 0.003298 | 0.717593 |
| 1020 | selected_ridge | 216 | 0.276387 | 0.462963 | 0.463293 | 0.003309 | 0.796296 |
| 1020 | momentum | 216 | 0.290496 | 0.486111 | 0.486192 | 0.003359 | 0.722222 |
| 1500 | neutral | 216 | 0.250000 | 0.513889 | 0.500000 | 0.001121 | 0.634259 |
| 1500 | best_single | 216 | 0.250286 | 0.564815 | 0.569884 | 0.001099 | 0.745370 |
| 1500 | equal_pool | 216 | 0.251929 | 0.537037 | 0.541570 | 0.001098 | 0.754630 |
| 1500 | historical | 216 | 0.252482 | 0.518519 | 0.528700 | 0.001128 | 0.634259 |
| 1500 | selected_tree | 216 | 0.253228 | 0.500000 | 0.503475 | 0.001096 | 0.763889 |
| 1500 | price | 216 | 0.253721 | 0.532407 | 0.535006 | 0.001110 | 0.745370 |
| 1500 | Gaussian | 216 | 0.254134 | 0.486111 | 0.497169 | 0.001107 | 0.722222 |
| 1500 | control | 216 | 0.254470 | 0.541667 | 0.544015 | 0.001112 | 0.750000 |
| 1500 | selected_ridge | 216 | 0.254816 | 0.555556 | 0.560103 | 0.001104 | 0.763889 |
| 1500 | gap_conditional | 216 | 0.254888 | 0.504630 | 0.506692 | 0.001115 | 0.745370 |
| 1500 | GARCH | 216 | 0.254910 | 0.486111 | 0.497169 | 0.001119 | 0.717593 |
| 1500 | Student | 216 | 0.255481 | 0.486111 | 0.497169 | 0.001116 | 0.675926 |
| 1500 | Gaussian_EGARCH | 216 | 0.256674 | 0.481481 | 0.492407 | 0.001141 | 0.754630 |
| 1500 | Student_EGARCH | 216 | 0.257398 | 0.481481 | 0.492664 | 0.001140 | 0.726852 |
| 1500 | reversal | 216 | 0.365776 | 0.486111 | 0.486100 | 0.001771 | 0.467593 |
| 1500 | momentum | 216 | 0.373694 | 0.513889 | 0.513900 | 0.001714 | 0.467593 |

Native domestic/breadth/opening-surprise secondary checks, plus next full session:

| clock | target | model | parent | n | gain | crps_gain | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0925 | next_daily | native_breadth | control | 215 | 0.000249 | -0.000030 | -0.005241 | 0.005053 | -0.005945 | 0.005621 |
| 0925 | next_daily | native_domestic | control | 215 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | next_daily | open_surprise | control | 215 | 0.000082 | -2.75963e-06 | -0.002386 | 0.002456 | -0.002488 | 0.002548 |
| 0925 | next_logrv | native_breadth | control | 215 | 0.000000 | -4.83703e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | next_logrv | native_domestic | control | 215 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | next_logrv | open_surprise | control | 215 | 0.000000 | -1.67585e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | remaining | native_breadth | control | 216 | -0.002062 | -9.68985e-06 | -0.004683 | -0.000036 | -0.004102 | -0.000470 |
| 0925 | remaining | native_domestic | control | 216 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | remaining | open_surprise | control | 216 | -0.003604 | -0.000012 | -0.008062 | 0.000147 | -0.007907 | 0.000112 |
| 0925 | suffix_logrv | native_breadth | control | 216 | 0.000000 | -8.00728e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | suffix_logrv | native_domestic | control | 216 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 0925 | suffix_logrv | open_surprise | control | 216 | 0.000000 | 8.35165e-09 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1005 | next_daily | open_surprise | control | 215 | -0.000705 | -4.41142e-06 | -0.002860 | 0.001481 | -0.002701 | 0.001442 |
| 1005 | next_logrv | open_surprise | control | 215 | 0.000000 | -4.87755e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1005 | remaining | open_surprise | control | 216 | -0.003334 | -0.000032 | -0.007781 | -0.000036 | -0.007164 | -0.000479 |
| 1005 | suffix_logrv | open_surprise | control | 216 | 0.000000 | 2.5388e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | next_daily | native_breadth | control | 215 | -0.003866 | -0.000040 | -0.007510 | -0.000399 | -0.007279 | 3.53834e-06 |
| 1020 | next_daily | native_domestic | control | 215 | 0.004116 | 0.000026 | -0.000092 | 0.008560 | 0.000417 | 0.007638 |
| 1020 | next_daily | open_surprise | control | 215 | 0.000106 | -4.31122e-06 | -0.002186 | 0.002164 | -0.001945 | 0.001863 |
| 1020 | next_logrv | native_breadth | control | 215 | 0.000000 | -2.13505e-06 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | next_logrv | native_domestic | control | 215 | 0.000000 | -2.14585e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | next_logrv | open_surprise | control | 215 | 0.000000 | -3.31484e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | remaining | native_breadth | control | 216 | 0.000034 | -4.53697e-06 | -0.005564 | 0.005616 | -0.005359 | 0.005410 |
| 1020 | remaining | native_domestic | control | 216 | -0.000476 | -5.07828e-06 | -0.003725 | 0.002767 | -0.003456 | 0.002344 |
| 1020 | remaining | open_surprise | control | 216 | -0.000495 | -0.000015 | -0.003982 | 0.003180 | -0.003495 | 0.002262 |
| 1020 | suffix_logrv | native_breadth | control | 216 | 0.000000 | -4.78298e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | suffix_logrv | native_domestic | control | 216 | 0.000000 | -2.38525e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1020 | suffix_logrv | open_surprise | control | 216 | 0.000000 | 1.10813e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | next_daily | native_breadth | control | 215 | -0.000046 | 4.6871e-06 | -0.005486 | 0.004707 | -0.006322 | 0.004835 |
| 1130 | next_daily | native_domestic | control | 215 | 0.001940 | 0.000016 | -0.005523 | 0.009578 | -0.005018 | 0.008220 |
| 1130 | next_daily | open_surprise | control | 215 | -0.000556 | -4.65676e-06 | -0.003168 | 0.001637 | -0.002851 | 0.001171 |
| 1130 | next_logrv | native_breadth | control | 215 | 0.000000 | -3.6427e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | next_logrv | native_domestic | control | 215 | 0.000000 | -4.4117e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | next_logrv | open_surprise | control | 215 | 0.000000 | -2.01329e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | remaining | native_breadth | control | 216 | 0.000602 | -2.3767e-06 | -0.004843 | 0.005583 | -0.004346 | 0.005780 |
| 1130 | remaining | native_domestic | control | 216 | 0.002532 | -5.3572e-06 | -0.003383 | 0.008501 | -0.002047 | 0.006722 |
| 1130 | remaining | open_surprise | control | 216 | 0.000204 | -9.00581e-06 | -0.002804 | 0.003475 | -0.002478 | 0.002960 |
| 1130 | suffix_logrv | native_breadth | control | 216 | 0.000000 | 9.58027e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | suffix_logrv | native_domestic | control | 216 | 0.000000 | -2.07378e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1130 | suffix_logrv | open_surprise | control | 216 | 0.000000 | -3.54269e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | next_daily | native_breadth | control | 215 | -0.002453 | -0.000021 | -0.005991 | 0.001139 | -0.005453 | 0.000401 |
| 1230 | next_daily | native_domestic | control | 215 | 0.002101 | -5.92113e-06 | -0.005557 | 0.010889 | -0.005322 | 0.010000 |
| 1230 | next_daily | open_surprise | control | 215 | -0.000744 | -3.0112e-06 | -0.003162 | 0.001438 | -0.002940 | 0.001069 |
| 1230 | next_logrv | native_breadth | control | 215 | 0.000000 | -1.07537e-06 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | next_logrv | native_domestic | control | 215 | 0.000000 | -7.82412e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | next_logrv | open_surprise | control | 215 | 0.000000 | -2.59491e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | remaining | native_breadth | control | 216 | -0.000659 | -0.000012 | -0.005226 | 0.003463 | -0.004414 | 0.002722 |
| 1230 | remaining | native_domestic | control | 216 | 0.000958 | 6.63092e-06 | -0.005019 | 0.006812 | -0.004322 | 0.006264 |
| 1230 | remaining | open_surprise | control | 216 | -0.000167 | -1.33834e-06 | -0.001311 | 0.001052 | -0.000984 | 0.000847 |
| 1230 | suffix_logrv | native_breadth | control | 216 | 0.000000 | -2.41279e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | suffix_logrv | native_domestic | control | 216 | 0.000000 | -8.90111e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1230 | suffix_logrv | open_surprise | control | 216 | 0.000000 | -1.61374e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | next_daily | native_breadth | control | 215 | -0.003130 | -0.000024 | -0.005453 | -0.000561 | -0.005061 | -0.000963 |
| 1400 | next_daily | native_domestic | control | 215 | -0.001868 | -0.000015 | -0.008673 | 0.004783 | -0.008083 | 0.004190 |
| 1400 | next_daily | open_surprise | control | 215 | -0.000702 | -2.26267e-06 | -0.003359 | 0.001606 | -0.003120 | 0.001211 |
| 1400 | next_logrv | native_breadth | control | 215 | 0.000000 | -8.52595e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | next_logrv | native_domestic | control | 215 | 0.000000 | -2.97977e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | next_logrv | open_surprise | control | 215 | 0.000000 | -3.87376e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | remaining | native_breadth | control | 216 | -0.004241 | -0.000011 | -0.009684 | -0.000034 | -0.009596 | 0.000087 |
| 1400 | remaining | native_domestic | control | 216 | 0.003959 | 3.43325e-07 | -0.004500 | 0.012102 | -0.003830 | 0.012068 |
| 1400 | remaining | open_surprise | control | 216 | -0.000509 | -6.55962e-06 | -0.003415 | 0.001984 | -0.003133 | 0.001902 |
| 1400 | suffix_logrv | native_breadth | control | 216 | 0.000000 | -1.50523e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | suffix_logrv | native_domestic | control | 216 | 0.000000 | -6.2678e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1400 | suffix_logrv | open_surprise | control | 216 | 0.000000 | -1.19464e-08 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | next_daily | native_breadth | control | 215 | -0.004018 | -0.000035 | -0.007803 | -0.000496 | -0.006954 | -0.000915 |
| 1500 | next_daily | native_domestic | control | 215 | -0.002704 | -0.000029 | -0.007947 | 0.002082 | -0.007714 | 0.002168 |
| 1500 | next_daily | open_surprise | control | 215 | -0.001374 | -7.90543e-06 | -0.003775 | 0.000843 | -0.003496 | 0.000653 |
| 1500 | next_logrv | native_breadth | control | 215 | 0.000000 | -1.44404e-06 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | next_logrv | native_domestic | control | 215 | 0.000000 | -4.29693e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | next_logrv | open_surprise | control | 215 | 0.000000 | -1.3774e-07 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | remaining | native_breadth | control | 216 | -0.002583 | -2.3802e-06 | -0.008054 | 0.003311 | -0.008307 | 0.003510 |
| 1500 | remaining | native_domestic | control | 216 | -0.001933 | -1.7368e-07 | -0.007126 | 0.003307 | -0.005895 | 0.002324 |
| 1500 | remaining | open_surprise | control | 216 | -0.000763 | -3.61389e-06 | -0.003916 | 0.001970 | -0.003570 | 0.002002 |
| 1500 | suffix_logrv | native_breadth | control | 216 | 0.000000 | 7.85907e-09 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | suffix_logrv | native_domestic | control | 216 | 0.000000 | 2.08061e-09 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| 1500 | suffix_logrv | open_surprise | control | 216 | 0.000000 | -6.31391e-09 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |

The 10:20 next-daily native-domestic gain 0.004116 has a 21 day interval crossing zero, even though its 42 day interval is positive; selecting the favorable block length would be misleading. These cases number 215 because a next-session label must also end inside November 17. The 10:05 test has only genuine NIFTYprice history; no current native sector/breadth observation is invented. [Coverage](secondary/native-coverage.csv).

[Exact prefix-only joint comparisons](evaluation/joint-paired.csv) separate mechanical full-day improvement from unknownremaining improvement. No wholly future weekly/monthly promotion follows from these daily nowcasts.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
