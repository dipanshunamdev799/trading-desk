# NIFTY V33 — Forecast-clock comparison

Earlier clocks answer an information-arrival question; later clocks also incorporate already observed cash outcomes.

| clock | target | n | brier | correct | crps | cover80 |
| --- | --- | --- | --- | --- | --- | --- |
| 0700 | daily | 217 | 0.194887 | 0.728111 | 0.004020 | 0.774194 |
| 0700 | gap | 217 | 0.121023 | 0.829493 | 0.001703 | 0.820276 |
| 0700 | logrange | 217 | 0.000000 | 1.000000 | 0.002428 | 0.788018 |
| 0700 | logrv | 217 | 0.000000 | 1.000000 | 0.000016 | 0.778802 |
| 0700 | regular | 217 | 0.251079 | 0.543779 | 0.003892 | 0.751152 |
| 0830 | daily | 217 | 0.188300 | 0.737327 | 0.004004 | 0.751152 |
| 0830 | gap | 217 | 0.088266 | 0.880184 | 0.001529 | 0.857143 |
| 0830 | logrange | 217 | 0.000000 | 1.000000 | 0.002419 | 0.774194 |
| 0830 | logrv | 217 | 0.000000 | 1.000000 | 0.000016 | 0.792627 |
| 0830 | regular | 217 | 0.251049 | 0.511521 | 0.003893 | 0.755760 |
| 0845 | daily | 217 | 0.186978 | 0.751152 | 0.003963 | 0.746544 |
| 0845 | gap | 217 | 0.086414 | 0.894009 | 0.001518 | 0.852535 |
| 0845 | logrange | 217 | 0.000000 | 1.000000 | 0.002436 | 0.778802 |
| 0845 | logrv | 217 | 0.000000 | 1.000000 | 0.000016 | 0.797235 |
| 0845 | regular | 217 | 0.250817 | 0.557604 | 0.003888 | 0.760369 |
| 0855 | daily | 217 | 0.188501 | 0.737327 | 0.003978 | 0.755760 |
| 0855 | gap | 217 | 0.085639 | 0.903226 | 0.001514 | 0.843318 |
| 0855 | logrange | 217 | 0.000000 | 1.000000 | 0.002432 | 0.778802 |
| 0855 | logrv | 217 | 0.000000 | 1.000000 | 0.000016 | 0.811060 |
| 0855 | regular | 217 | 0.252205 | 0.511521 | 0.003904 | 0.755760 |
| 0910 | daily | 217 | 0.186187 | 0.732719 | 0.003931 | 0.755760 |
| 0910 | gap | 217 | 0.075415 | 0.921659 | 0.001339 | 0.820276 |
| 0910 | logrange | 217 | 0.000000 | 1.000000 | 0.002434 | 0.783410 |
| 0910 | logrv | 217 | 0.000000 | 1.000000 | 0.000016 | 0.811060 |
| 0910 | regular | 217 | 0.251373 | 0.520737 | 0.003904 | 0.760369 |
| 0925 | daily | 216 | 0.166609 | 0.782407 | 0.003717 | 0.745370 |
| 0925 | logrange | 216 | 0.000000 | 1.000000 | 0.002365 | 0.810185 |
| 0925 | remaining | 216 | 0.246819 | 0.555556 | 0.003660 | 0.750000 |
| 0925 | suffix_logrv | 216 | 0.000000 | 1.000000 | 0.000011 | 0.777778 |
| 1005 | daily | 216 | 0.140757 | 0.814815 | 0.003309 | 0.773148 |
| 1005 | logrange | 216 | 0.000000 | 1.000000 | 0.002278 | 0.796296 |
| 1005 | remaining | 216 | 0.250322 | 0.546296 | 0.003239 | 0.791667 |
| 1005 | suffix_logrv | 216 | 0.000000 | 1.000000 | 8.91918e-06 | 0.800926 |
| 1020 | daily | 216 | 0.130361 | 0.814815 | 0.003236 | 0.782407 |
| 1020 | logrange | 216 | 0.000000 | 1.000000 | 0.002286 | 0.763889 |
| 1020 | remaining | 216 | 0.262126 | 0.462963 | 0.003149 | 0.791667 |
| 1020 | suffix_logrv | 216 | 0.000000 | 1.000000 | 8.98827e-06 | 0.800926 |
| 1130 | daily | 216 | 0.116457 | 0.842593 | 0.002958 | 0.777778 |
| 1130 | logrange | 216 | 0.000000 | 1.000000 | 0.002235 | 0.782407 |
| 1130 | remaining | 216 | 0.252682 | 0.537037 | 0.002916 | 0.754630 |
| 1130 | suffix_logrv | 216 | 0.000000 | 1.000000 | 7.53648e-06 | 0.800926 |
| 1230 | daily | 216 | 0.097812 | 0.865741 | 0.002511 | 0.722222 |
| 1230 | logrange | 216 | 0.000000 | 1.000000 | 0.002158 | 0.777778 |
| 1230 | remaining | 216 | 0.257403 | 0.476852 | 0.002485 | 0.731481 |
| 1230 | suffix_logrv | 216 | 0.000000 | 1.000000 | 6.16668e-06 | 0.810185 |
| 1400 | daily | 216 | 0.071021 | 0.893519 | 0.001945 | 0.768519 |
| 1400 | logrange | 216 | 0.000000 | 1.000000 | 0.002054 | 0.787037 |
| 1400 | remaining | 216 | 0.270566 | 0.486111 | 0.001896 | 0.754630 |
| 1400 | suffix_logrv | 216 | 0.000000 | 1.000000 | 3.87903e-06 | 0.814815 |
| 1500 | daily | 216 | 0.042804 | 0.939815 | 0.001168 | 0.787037 |
| 1500 | logrange | 216 | 0.000000 | 1.000000 | 0.002043 | 0.791667 |
| 1500 | remaining | 216 | 0.254470 | 0.541667 | 0.001112 | 0.750000 |
| 1500 | suffix_logrv | 216 | 0.000000 | 1.000000 | 2.47756e-06 | 0.768519 |
| previous_1700 | daily | 217 | 0.247664 | 0.539171 | 0.005287 | 0.769585 |
| previous_1700 | gap | 217 | 0.264326 | 0.506912 | 0.003548 | 0.755760 |
| previous_1700 | logrange | 217 | 0.000000 | 1.000000 | 0.002467 | 0.751152 |
| previous_1700 | logrv | 217 | 0.000000 | 1.000000 | 0.000017 | 0.760369 |
| previous_1700 | regular | 217 | 0.249902 | 0.557604 | 0.003872 | 0.769585 |
| previous_1815 | daily | 217 | 0.243803 | 0.543779 | 0.005224 | 0.755760 |
| previous_1815 | gap | 217 | 0.251209 | 0.525346 | 0.003489 | 0.751152 |
| previous_1815 | logrange | 217 | 0.000000 | 1.000000 | 0.002490 | 0.774194 |
| previous_1815 | logrv | 217 | 0.000000 | 1.000000 | 0.000017 | 0.783410 |
| previous_1815 | regular | 217 | 0.251528 | 0.516129 | 0.003887 | 0.774194 |

![Clock comparison](figures/clock-direction.png)

All morning full-direction control populations have 217 confirmation dates; current-GIFT-required alternatives may have fewer. Intraday populations have 216 complete-prefix dates. The 10:05 clock is supported by actual cash minutes, with no fabricated interpolated stock/option chain. Native 09:10 is in the auction period and remains separately labeled. Neither the best point clock nor a later high full-day accuracy is selected as a new independent discovery.

Previous 17:00 excludes the just-finished 18:00 mature label, whereas 18:15 can train on it. The evening-to-morning gap effect is useful but inherited from V16/V17. Source-specific timing, actual global market DST and holidays are retained. Full-day and suffix outcomes have different base rates and variances; their raw accuracies cannot be compared as equivalent prediction tasks. Unknown next-full-session secondary results are separate.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
