# NIFTY V33 — Corporate and event intelligence

Publications and already known reactions are timestamped context; small daily point changes remain uncertain.

## Fixed feature head

Only archived as-of announcement/report/reaction aggregates enter. The compact head includes publication/earnings counts, financial surprise proxy, fixed lexical/sector weighting and known reaction summaries where supported. Missing historical consensus is not replaced with hindsight. This is an aggregate event head, not a new full text language-model search. V18 publication identities, report vintages and publication clocks remain authoritative.

The exact tested inputs are `count9, earnings9, fund_surprise, weighted_sign, reaction_mean, reaction_dispersion`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | 0.000198 | -0.007269 | 0.009435 | 7.09068e-06 | 0.700461 |
| gap | 217 | -0.000119 | -0.001143 | 0.001147 | -6.55292e-06 | 0.903226 |
| logrange | 217 | 0.004768 | -0.004866 | 0.016687 | 9.33274e-06 | 1.000000 |
| logrv | 217 | 0.005476 | -0.007096 | 0.021030 | 3.04229e-07 | 1.000000 |
| regular | 217 | -0.001124 | -0.000584 | -0.001792 | -9.42778e-06 | 0.562212 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
