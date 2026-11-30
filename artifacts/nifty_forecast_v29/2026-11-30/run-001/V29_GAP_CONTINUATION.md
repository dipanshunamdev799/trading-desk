# NIFTY V29 — Gap, continuation and reversal

## Executive Summary

Opening information is strongly useful for the opening-gap target, but that historical success cannot be stretched into a reliable multi-session direction claim.

The 248-case GIFT opening replay remains 0.100841 Brier/88.71% accuracy. Actual gap, first 5/15/30/60-minute return, rest-of-session, next overnight and next completed session are separate quantities. A first 60-minute feature is never available at 09:25. All opening-state 20/80-percentile thresholds use earlier eligible training cases.

| clock | target_kind | signal | n | gain | later_gain | low 21 | high 21 | low 42 | high 42 |
|---|---|---|---|---|---|---|---|---|---|
| 1230 | next_overnight | gap | 263 | 0.000000 | 0.000000 | -0.000001 | 0.000001 | -0.000000 | 0.000001 |
| 1500 | next_overnight | gap | 263 | 0.000000 | 0.000000 | -0.000001 | 0.000001 | -0.000000 | 0.000001 |
| 0925 | next_overnight | gap | 263 | 0.000000 | 0.000000 | -0.000000 | 0.000001 | -0.000000 | 0.000001 |
| 1020 | next_overnight | gap | 263 | 0.000000 | 0.000000 | -0.000000 | 0.000001 | -0.000000 | 0.000001 |
| 1500 | remaining_regular | first 30 | 263 | 0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1500 | remaining_regular | first 15 | 263 | 0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1500 | remaining_regular | first 60 | 263 | 0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1500 | remaining_regular | first 5 | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1500 | remaining_regular | gap | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1230 | remaining_regular | first 5 | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1230 | remaining_regular | gap | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1020 | remaining_regular | first 5 | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1020 | remaining_regular | gap | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |
| 1230 | next_full_session | gap | 263 | -0.000000 | -0.000001 | -0.000001 | 0.000002 | -0.000001 | 0.000002 |
| 1500 | next_full_session | gap | 263 | -0.000000 | -0.000001 | -0.000001 | 0.000002 | -0.000001 | 0.000002 |
| 0925 | next_full_session | gap | 263 | -0.000000 | -0.000001 | -0.000001 | 0.000002 | -0.000001 | 0.000002 |
| 1020 | next_full_session | gap | 263 | -0.000000 | -0.000001 | -0.000001 | 0.000002 | -0.000001 | 0.000002 |
| 1230 | remaining_regular | first 60 | 263 | -0.000000 | -0.000000 | -0.000000 | 0.000000 | -0.000000 | 0.000000 |

The table is descriptive ordering across registered controls, not an independently selected strategy. [Every opening comparison](comparison/opening-intervals.csv), [gap-state counts/means](comparison/opening-metrics.csv), [actual segment definitions/timing](database/opening-segments.csv), [all fitted rows](opening/continuation-cases.csv.gz), [99 refit worlds](validation/opening-refit-nulls.csv). Global agreement uses the existing 08:55 signed global return, not an invented consensus. Daily breadth/sector values do not become fresh intraday confirmation. No single continuation/reversal sign is presumed across conditions.

[Research index](README.md).
