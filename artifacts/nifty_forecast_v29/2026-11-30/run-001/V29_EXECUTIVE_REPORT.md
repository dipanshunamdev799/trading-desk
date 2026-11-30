# NIFTY V29 — Executive report

## Executive Summary

**V29 finds useful same-session risk updating, but no dependable new weekly/monthly directional edge. No model is promoted.** The 12:30 weekly sign update reduces matched Brier from 0.238756 to 0.231289, yet its 21-session block gain interval [−0.006475,+0.021620] includes zero and the valid later-clock native V23 reference is stronger at 0.219187. Monthly clock updates worsen Brier from 0.250000 to 0.269992–0.281625. The 15:00 weekly risk bridge improves RV CRPS 0.026930→0.024103; versus the stronger raw-IV reference, the gain 0.001719 has a 21-session interval [−0.002147,+0.005721]. Monthly 15:00 RV CRPS 0.021846→0.021524 is a 0.000323 gain, below the registered 0.0005 practical threshold. The bridge leaves future-session increments unchanged, so its gains reflect observing today's component. Reliability/abstention does not establish a stable way to identify better forecasts.

## What this means

Think of a forecast as a weather map. Seeing more of today can help estimate today’s contribution to a five-day total. It does not automatically teach us where the next four days will go. V29 distinguishes those questions. Confidence is also a prediction that must be checked: a model sounding more certain does not make it more accurate.

## What is new and what was already known

V17 already tested 09:25/10:20 suffix forecasts, GIFT opening information, and same-clock decomposition. V23/V24 already tested pooling, error warnings, disagreement and calibration. V25/V28 already investigated horizon aggregation and risk lifetimes. New V29 attribution keeps one endpoint and one price reference across clocks, measures adjacent revisions, tests conditional error prediction and chronological retention, and checks shared-scenario coherence. [Novelty matrix](audit/novelty-matrix.csv).

## Evidence and limits

| horizon | five_cash_clocks | six_clocks | original |
|---|---|---|---|
| 5 | 263 | 261 | 265 |
| 21 | 217 | 216 | 217 |

The original 265 weekly and 217 monthly origins remain intact; common cash-clock subsets are 263/217, and six-clock intersections 261/216. Original earlier/later counts remain 173/92 and 141/76; matched weekly counts are 172/91. Only 53 weekly and 11 monthly non-overlapping outcome windows underpin the full original samples. All dates have already been examined across earlier versions.

![Direction by information clock](figures/clock-direction.png)

![Risk by information clock](figures/clock-risk.png)

## Registered decisions

| hypothesis | comparisons | all_gates_pass |
|---|---|---|
| H01 | 64 | 0 |
| H02 | 51 | 0 |
| H03_direction | 56 | 0 |
| H03_risk | 56 | 0 |
| H04 | 16 | 0 |
| H05 | 10 | 0 |
| H06 | 6 | 0 |
| H07 | 50 | 0 |
| H08 | 8 | 0 |

0 comparisons clear every fixed gate. Every result remains research only; deployment was forbidden regardless. [All individual gates](validation/fixed-rule-verdicts.csv), [conditional ranks](validation/reselection-ranks.csv), [complete scores](V29_COMPLETE_MODEL_COMPARISON.md).

[Research index](README.md).
