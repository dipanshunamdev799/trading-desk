# NIFTY V29 — Information clock

## Executive Summary

Later clocks do not deliver a monotonic directional improvement. The weekly 12:30 point gain is uncertain and does not beat stronger same-date references; monthly updates are worse.

![Clock comparison](figures/clock-direction.png)

| horizon | clock | model | n | active | brier | crps | log_loss | correct | balanced_accuracy | ECE 5 | cover 80 | width 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | clock_update | 263 | 219 | 0.240227 | 0.010441 | 0.675808 | 0.577947 | 0.561016 | 0.055193 | 0.768061 | 0.041019 |
| 5 | 0925 | native_reference | 263 | 0 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 | 0.821293 | 0.045796 |
| 5 | 0925 | no_update | 263 | 0 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 | 0.764259 | 0.041989 |
| 5 | 0925 | price_only | 263 | 219 | 0.239521 | 0.010441 | 0.673408 | 0.581749 | 0.565364 | 0.058593 | 0.756654 | 0.041174 |
| 5 | 1020 | clock_update | 263 | 219 | 0.241497 | 0.010473 | 0.678537 | 0.577947 | 0.563925 | 0.079288 | 0.749049 | 0.041169 |
| 5 | 1020 | native_reference | 263 | 0 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 | 0.821293 | 0.045796 |
| 5 | 1020 | no_update | 263 | 0 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 | 0.764259 | 0.041989 |
| 5 | 1020 | price_only | 263 | 219 | 0.238880 | 0.010417 | 0.672434 | 0.585551 | 0.570682 | 0.061374 | 0.749049 | 0.041086 |
| 5 | 1230 | clock_update | 263 | 219 | 0.231289 | 0.010170 | 0.655398 | 0.593156 | 0.577438 | 0.056550 | 0.764259 | 0.041016 |
| 5 | 1230 | native_reference | 263 | 0 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 | 0.821293 | 0.045796 |
| 5 | 1230 | no_update | 263 | 0 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 | 0.764259 | 0.041989 |
| 5 | 1230 | price_only | 263 | 219 | 0.234768 | 0.010295 | 0.663494 | 0.581749 | 0.571181 | 0.061336 | 0.752852 | 0.040861 |
| 5 | 1500 | clock_update | 263 | 219 | 0.234759 | 0.010262 | 0.662220 | 0.589354 | 0.574060 | 0.068470 | 0.752852 | 0.040842 |
| 5 | 1500 | native_reference | 263 | 0 | 0.219187 | 0.010149 | 0.629173 | 0.646388 | 0.647033 | 0.054847 | 0.821293 | 0.045796 |
| 5 | 1500 | no_update | 263 | 0 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 | 0.764259 | 0.041989 |
| 5 | 1500 | price_only | 263 | 219 | 0.234317 | 0.010268 | 0.662210 | 0.600760 | 0.590012 | 0.064617 | 0.756654 | 0.040817 |
| 5 | preauction_0855 | no_update | 263 | 0 | 0.238756 | 0.010355 | 0.669836 | 0.577947 | 0.576528 | 0.089264 | 0.764259 | 0.041989 |
| 21 | 0925 | clock_update | 217 | 157 | 0.275783 | 0.026183 | 0.749597 | 0.405530 | 0.392105 | 0.143004 | 0.677419 | 0.078091 |
| 21 | 0925 | native_reference | 217 | 0 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 | 0.723502 | 0.071730 |
| 21 | 0925 | no_update | 217 | 0 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 | 0.700461 | 0.081016 |
| 21 | 0925 | price_only | 217 | 157 | 0.265764 | 0.026014 | 0.725294 | 0.391705 | 0.369327 | 0.108895 | 0.682028 | 0.078994 |
| 21 | 1020 | clock_update | 217 | 157 | 0.281625 | 0.026105 | 0.767936 | 0.447005 | 0.439474 | 0.207624 | 0.654378 | 0.077375 |
| 21 | 1020 | native_reference | 217 | 0 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 | 0.723502 | 0.071730 |
| 21 | 1020 | no_update | 217 | 0 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 | 0.700461 | 0.081016 |
| 21 | 1020 | price_only | 217 | 157 | 0.265164 | 0.025957 | 0.724233 | 0.414747 | 0.393313 | 0.110310 | 0.682028 | 0.078984 |
| 21 | 1230 | clock_update | 217 | 157 | 0.269992 | 0.025573 | 0.744880 | 0.470046 | 0.463460 | 0.149791 | 0.668203 | 0.076736 |
| 21 | 1230 | native_reference | 217 | 0 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 | 0.723502 | 0.071730 |
| 21 | 1230 | no_update | 217 | 0 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 | 0.700461 | 0.081016 |
| 21 | 1230 | price_only | 217 | 157 | 0.259833 | 0.025756 | 0.713103 | 0.414747 | 0.396808 | 0.098218 | 0.677419 | 0.078854 |
| 21 | 1500 | clock_update | 217 | 157 | 0.270375 | 0.025639 | 0.742658 | 0.470046 | 0.459965 | 0.149630 | 0.677419 | 0.077181 |
| 21 | 1500 | native_reference | 217 | 0 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.111350 | 0.723502 | 0.071730 |
| 21 | 1500 | no_update | 217 | 0 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 | 0.700461 | 0.081016 |
| 21 | 1500 | price_only | 217 | 157 | 0.260379 | 0.025788 | 0.714385 | 0.433180 | 0.414366 | 0.097717 | 0.682028 | 0.078694 |
| 21 | preauction_0855 | no_update | 217 | 0 | 0.250000 | 0.025543 | 0.693147 | 0.437788 | 0.500000 | 0.062212 | 0.700461 | 0.081016 |

## Correct reference price

The principal event is always endpoint price above the original previous official close. The original law stays in those units. A no-update law at a later clock is the same endpoint-price law, rebased atom by atom as(1+return)×previousclose/mark−1. It has a different probability of being up **from the new mark**, because the event threshold changed. That probability change is not itself new information. Clock-relative means, medians, probabilities and proper scores are saved separately.

## Paired uncertainty

| horizon | clock | n | gain | later_gain | low 21 | high 21 | low 42 | high 42 | positive_phase_fraction |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 0925 | 263 | -0.001471 | 0.006440 | -0.010865 | 0.006456 | -0.008235 | 0.005909 | 0.600000 |
| 5 | 1020 | 263 | -0.002741 | 0.004924 | -0.012221 | 0.005773 | -0.009460 | 0.004499 | 0.400000 |
| 5 | 1230 | 263 | 0.007467 | 0.018724 | -0.006475 | 0.021620 | -0.004153 | 0.019307 | 0.800000 |
| 5 | 1500 | 263 | 0.003997 | 0.014926 | -0.006247 | 0.014796 | -0.004719 | 0.012542 | 0.800000 |
| 21 | 0925 | 217 | -0.025783 | -0.012136 | -0.073648 | 0.011039 | -0.080226 | 0.009672 | 0.095238 |
| 21 | 1020 | 217 | -0.031625 | -0.013230 | -0.094795 | 0.018297 | -0.111030 | 0.019470 | 0.047619 |
| 21 | 1230 | 217 | -0.019992 | 0.009827 | -0.083357 | 0.030384 | -0.099528 | 0.029765 | 0.238095 |
| 21 | 1500 | 217 | -0.020375 | 0.006717 | -0.078594 | 0.028202 | -0.094106 | 0.027307 | 0.190476 |

The 09:25/10:20/12:30/15:00 prefixes contain only bars completed by the decision minus one minute. Missing/incomplete regular prefixes and special-session schedules are unavailable, not filled. No genuine volume, VWAP or current intraday breadth exists in this archive. [Snapshot/availability receipt](database/receipt.json), [all clock snapshots](database/clock-snapshots.csv.gz), [exact law definitions](endpoints/law-definition.json).

Five-clock and six-clock matched tables retain separate denominators. Previous 17:00 uses its own archived law; it never borrows tomorrow morning’s GIFT/positioning/native parent. Native protected laws are held constant as stronger later-clock controls; V29 does not claim to have exhausted every possible update fitted directly to each protected native parent.

[Research index](README.md).
