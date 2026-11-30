# NIFTY V33 — Futures OI and contract volume

Contract OI and volume do not establish trader intent or a qualified daily directional edge.

## Fixed feature head

Underlying-unit OI is divided by the dated lot and checked against integral contracts, using V19 unit reconciliation; traded volume remains contracts. Front basis, front/next curve, roll flag, front volume share, OI-change/volume,5 session ordinary OI, relative contract volume and price/OI sign interaction are tested. Expiry and roll metadata remain attached; zero activity is not a fresh quote. Publication is next session 08:15.

The exact tested inputs are `front_basis, curve_30d, roll_event, front_volume_share, front_oi_change_over_volume, ordinary_oi_5, fut_volume_z, price_oi_interaction`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.001122 | -0.002308 | 0.000345 | -0.000028 | 0.728111 |
| gap | 217 | -0.003544 | 0.000778 | -0.008892 | -0.000053 | 0.875576 |
| logrange | 217 | -0.000366 | -0.006314 | 0.006993 | -6.23226e-06 | 1.000000 |
| logrv | 217 | -0.009621 | -0.019304 | 0.002358 | -7.67654e-08 | 1.000000 |
| regular | 217 | -0.002575 | -0.001254 | -0.004209 | -0.000045 | 0.525346 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

Prior one-session cash price × ordinary one-session OI quadrants:

| state | n | mean_daily | daily_up | regular_up |
| --- | --- | --- | --- | --- |
| price_down_OI_down | 22 | -0.000300 | 0.500000 | 0.454545 |
| price_down_OI_up | 84 | -0.000281 | 0.523810 | 0.547619 |
| price_up_OI_down | 73 | 0.000547 | 0.534247 | 0.520548 |
| price_up_OI_up | 34 | -0.000525 | 0.411765 | 0.352941 |

Every contract has both a long and a short side. Priceup/OIup and other conventional classifications are heuristics, not evidence of aggressive buyer identity, short covering or forced liquidation.

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
