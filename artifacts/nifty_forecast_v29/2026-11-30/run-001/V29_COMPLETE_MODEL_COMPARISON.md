# NIFTY V29 — Complete model comparison

## Executive Summary

The complete tables retain controls, failures, exact fallback rows, native-clock benchmarks, matched populations and conditional decisions. No single pooled leaderboard mixes incompatible targets or clocks.

- [Direction](comparison/endpoint-metrics.csv)
- [Distribution](comparison/endpoint-metrics.csv)
- [Risk](comparison/risk-metrics.csv)
- [Updating/revisions](comparison/adjacent-revision-intervals.csv)
- [Calibration](comparison/reliability-diagrams.csv)
- [Reliability](comparison/reliability-metrics.csv)
- [Selective forecasts](comparison/selective-metrics.csv)

| horizon | clock | model | n | brier | crps | log_loss | correct | balanced_accuracy | ECE 5 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | clock_update | 263 | 0.240227 | 0.010441 | 0.675808 | 0.577947 | 0.561016 | 0.055193 |
| 5 | 0925 | native_reference | 263 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 |
| 5 | 0925 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 |
| 5 | 0925 | price_only | 263 | 0.239521 | 0.010441 | 0.673408 | 0.581749 | 0.565364 | 0.058593 |
| 5 | 1020 | clock_update | 263 | 0.241497 | 0.010473 | 0.678537 | 0.577947 | 0.563925 | 0.079288 |
| 5 | 1020 | native_reference | 263 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 |
| 5 | 1020 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 |
| 5 | 1020 | price_only | 263 | 0.238880 | 0.010417 | 0.672434 | 0.585551 | 0.570682 | 0.061374 |
| 5 | 1230 | clock_update | 263 | 0.231289 | 0.010170 | 0.655398 | 0.593156 | 0.577438 | 0.056550 |
| 5 | 1230 | native_reference | 263 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 |
| 5 | 1230 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 |
| 5 | 1230 | price_only | 263 | 0.234768 | 0.010295 | 0.663494 | 0.581749 | 0.571181 | 0.061336 |
| 5 | 1500 | clock_update | 263 | 0.234759 | 0.010262 | 0.662220 | 0.589354 | 0.574060 | 0.068470 |
| 5 | 1500 | native_reference | 263 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 |
| 5 | 1500 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 |
| 5 | 1500 | price_only | 263 | 0.234317 | 0.010268 | 0.662210 | 0.600760 | 0.590012 | 0.064617 |
| 5 | preauction_0855 | no_update | 263 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 |
| 21 | 0925 | clock_update | 217 | 0.275783 | 0.026183 | 0.749597 | 0.405530 | 0.392105 | 0.143004 |
| 21 | 0925 | native_reference | 217 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 |
| 21 | 0925 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 |
| 21 | 0925 | price_only | 217 | 0.265764 | 0.026014 | 0.725294 | 0.391705 | 0.369327 | 0.108895 |
| 21 | 1020 | clock_update | 217 | 0.281625 | 0.026105 | 0.767936 | 0.447005 | 0.439474 | 0.207624 |
| 21 | 1020 | native_reference | 217 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 |
| 21 | 1020 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 |
| 21 | 1020 | price_only | 217 | 0.265164 | 0.025957 | 0.724233 | 0.414747 | 0.393313 | 0.110310 |
| 21 | 1230 | clock_update | 217 | 0.269992 | 0.025573 | 0.744880 | 0.470046 | 0.463460 | 0.149791 |
| 21 | 1230 | native_reference | 217 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 |
| 21 | 1230 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 |
| 21 | 1230 | price_only | 217 | 0.259833 | 0.025756 | 0.713103 | 0.414747 | 0.396808 | 0.098218 |
| 21 | 1500 | clock_update | 217 | 0.270375 | 0.025639 | 0.742658 | 0.470046 | 0.459965 | 0.149630 |
| 21 | 1500 | native_reference | 217 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 |
| 21 | 1500 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 |
| 21 | 1500 | price_only | 217 | 0.260379 | 0.025788 | 0.714385 | 0.433180 | 0.414366 | 0.097717 |
| 21 | preauction_0855 | no_update | 217 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 |

## Risk

| horizon | clock | model | n | rv_mae | rv_crps | variance_qlike | expand 25_brier | contract 20_brier | rv_cover 80 | rv_width 80 |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | Gaussian_no_update | 263.000000 | 0.038520 | 0.026930 | 0.358249 | 0.173227 | 0.131614 | 0.802281 | 0.121863 |
| 5 | 0925 | prefix_bridge | 263.000000 | 0.038857 | 0.026886 | 0.333379 | 0.173610 | 0.132182 | 0.790875 | 0.123039 |
| 5 | 1020 | Gaussian_no_update | 263.000000 | 0.038520 | 0.026930 | 0.358249 | 0.173227 | 0.131614 | 0.802281 | 0.121863 |
| 5 | 1020 | prefix_bridge | 263.000000 | 0.038110 | 0.026306 | 0.321642 | 0.170700 | 0.129635 | 0.783270 | 0.120398 |
| 5 | 1230 | Gaussian_no_update | 263.000000 | 0.038520 | 0.026930 | 0.358249 | 0.173227 | 0.131614 | 0.802281 | 0.121863 |
| 5 | 1230 | prefix_bridge | 263.000000 | 0.036910 | 0.025631 | 0.305295 | 0.161212 | 0.128996 | 0.779468 | 0.116605 |
| 5 | 1500 | Gaussian_no_update | 263.000000 | 0.038520 | 0.026930 | 0.358249 | 0.173227 | 0.131614 | 0.802281 | 0.121863 |
| 5 | 1500 | prefix_bridge | 263.000000 | 0.034927 | 0.024103 | 0.292520 | 0.154973 | 0.122300 | 0.794677 | 0.110687 |
| 5 | preauction_0855 | Gaussian_no_update | 265.000000 | 0.038528 | 0.026916 | 0.362260 | 0.172050 | 0.131786 | 0.800000 | 0.121489 |
| 21 | 0925 | Gaussian_no_update | 217.000000 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.104417 | 0.806452 | 0.101345 |
| 21 | 0925 | prefix_bridge | 217.000000 | 0.032931 | 0.022026 | 0.170604 | 0.150451 | 0.107386 | 0.783410 | 0.101036 |
| 21 | 1020 | Gaussian_no_update | 217.000000 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.104417 | 0.806452 | 0.101345 |
| 21 | 1020 | prefix_bridge | 217.000000 | 0.032807 | 0.021972 | 0.170173 | 0.150380 | 0.107496 | 0.788018 | 0.100756 |
| 21 | 1230 | Gaussian_no_update | 217.000000 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.104417 | 0.806452 | 0.101345 |
| 21 | 1230 | prefix_bridge | 217.000000 | 0.032538 | 0.021837 | 0.168254 | 0.149342 | 0.107346 | 0.783410 | 0.100549 |
| 21 | 1500 | Gaussian_no_update | 217.000000 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.104417 | 0.806452 | 0.101345 |
| 21 | 1500 | prefix_bridge | 217.000000 | 0.031925 | 0.021524 | 0.166484 | 0.147251 | 0.104163 | 0.811060 | 0.100119 |
| 21 | preauction_0855 | Gaussian_no_update | 217.000000 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.104417 | 0.806452 | 0.101345 |

Further complete tables: [endpoint paired intervals](comparison/endpoint-intervals.csv), [strong endpoint controls](comparison/strong-endpoint-reference-deltas.csv), [risk paired intervals](comparison/risk-intervals.csv), [strong risk controls](comparison/strong-risk-reference-deltas.csv), [lifetime intervals](comparison/lifetime-intervals.csv), [opening states](comparison/opening-metrics.csv), [B fixed horizons](comparison/fixed-remaining-horizon-metrics.csv), [conditional reliability](comparison/conditional-reliability.csv), [revision magnitudes](comparison/revision-metrics.csv). Full distributions, source rows and fitted parameters are linked from the index.

Protected original-population references remain: weekly V23 Brier .218097/CRPS .010116; V26 risk-stackBrier .217366; V25 direct/VARCRPS .010063532. Monthly V23.210496/.022751; V26 schedule-position .210420398/.022663472. Monthly Gaussian RV MAE .032533/CRPS .021846/QLIKE .170057. GIFT opening .100841/88.71%/248 is a separate target. [Exact references](audit/exact-parent-replay.csv), [additional reference rows](audit/protected-reference-cases.csv.gz), [risk reference metrics](audit/protected-risk-references.csv).

[Research index](README.md).
