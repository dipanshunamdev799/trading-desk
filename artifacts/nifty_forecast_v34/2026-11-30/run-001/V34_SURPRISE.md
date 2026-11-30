# NIFTY V34 — Opening surprise, continuation and reversal

A surprise is actual arithmetic gap minus the 08:55 predicted gap; it is usable only after the opening.

The normalized V34 surprise divides by the preceding 60 eligible forecast errors' standard deviation, requires 20 past errors and has a 0.0005 floor. It differs from V17's predictive-SD-based 0.001 floor; the original recipe is replayed separately. Primary heads add surprise, absolute surprise, trend/prefix/volatility interactions beyond an already observed-gap/raw-price parent.

The original V17 forecasts (7,602) and V33 forecasts (864) reproduce with zero Brier difference; maximum CRPS error is 3.47e-18. V17 already found weak/mixed residual directional results. V34 pooled surprise return Brier 0.253700 is worse than control 0.253299. An isolated 09:25/15 minute improvement versus neutral 0.001536 does not reach the frozen practical threshold or the corrected null/21/42 block requirements.

| clock | horizon | regime | n_dates | episodes | up_fraction | return_bps | mean_absolute_bps | mean_future_qv |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0925 | 15 | positive_tail | 37 | 30 | 0.432432 | -0.731836 | 12.948819 | 2.5806e-06 |
| 0925 | 15 | negative_tail | 31 | 26 | 0.548387 | 0.487893 | 13.959574 | 3.28133e-06 |
| 0925 | 15 | central | 148 | 41 | 0.527027 | -0.574743 | 13.262327 | 2.83364e-06 |
| 0925 | 30 | positive_tail | 37 | 30 | 0.432432 | -0.368551 | 17.676221 | 5.09788e-06 |
| 0925 | 30 | negative_tail | 31 | 26 | 0.580645 | 2.714669 | 19.252047 | 5.59907e-06 |
| 0925 | 30 | central | 148 | 41 | 0.554054 | 2.393053 | 17.801801 | 4.84102e-06 |
| 0925 | 60 | positive_tail | 37 | 30 | 0.405405 | -4.543937 | 19.003323 | 8.77254e-06 |
| 0925 | 60 | negative_tail | 31 | 26 | 0.548387 | 3.928302 | 23.994176 | 9.02139e-06 |
| 0925 | 60 | central | 148 | 41 | 0.554054 | 3.933197 | 22.499356 | 7.94296e-06 |
| 0925 | 0 | positive_tail | 37 | 30 | 0.540541 | 6.619194 | 55.103996 | 0.000037 |
| 0925 | 0 | negative_tail | 31 | 26 | 0.354839 | 0.074371 | 51.703870 | 0.000036 |
| 0925 | 0 | central | 148 | 41 | 0.513514 | -0.388867 | 48.462651 | 0.000036 |
| 1020 | 15 | positive_tail | 37 | 30 | 0.540541 | 1.856008 | 9.543653 | 1.83914e-06 |
| 1020 | 15 | negative_tail | 31 | 26 | 0.322581 | -2.093478 | 7.651433 | 1.21729e-06 |
| 1020 | 15 | central | 148 | 41 | 0.533784 | -0.047705 | 8.910014 | 1.39497e-06 |
| 1020 | 30 | positive_tail | 37 | 30 | 0.675676 | 2.019569 | 11.651206 | 3.14662e-06 |
| 1020 | 30 | negative_tail | 31 | 26 | 0.354839 | -4.375250 | 10.395589 | 2.71204e-06 |
| 1020 | 30 | central | 148 | 41 | 0.466216 | -1.085452 | 11.362940 | 2.66766e-06 |
| 1020 | 60 | positive_tail | 37 | 30 | 0.513514 | -0.990458 | 15.642240 | 5.37615e-06 |
| 1020 | 60 | negative_tail | 31 | 26 | 0.387097 | -6.249252 | 15.963582 | 5.19753e-06 |
| 1020 | 60 | central | 148 | 41 | 0.506757 | -0.557931 | 15.551423 | 4.91805e-06 |
| 1020 | 0 | positive_tail | 37 | 30 | 0.594595 | 10.947051 | 45.500857 | 0.000029 |
| 1020 | 0 | negative_tail | 31 | 26 | 0.451613 | -4.360583 | 41.667055 | 0.000028 |
| 1020 | 0 | central | 148 | 41 | 0.479730 | -4.009461 | 40.335564 | 0.000028 |

Tail groups use fixed±0.75 z thresholds. Episode counts avoid treating a run of adjacent surprise dates as unrelated mechanisms. Positive/negative averages and continuation/reversal frequencies are descriptive conditional summaries, not forecasts fit on future-defined regimes.

[Exact original-target replays](replay/opening-surprise-exact-checks.csv.gz) · [New conditional heads](evidence/conditional-source-results.csv) · [Regimes](evidence/opening-surprise-regimes.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
