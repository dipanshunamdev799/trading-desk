# NIFTY V33 — Commodities and currencies

The tested oil, metal and FX block does not establish a daily directional increment.

## Fixed feature head

Brent, gold, copper, silver, USD/INR, DXY, USD/JPY and EUR/USD form the compact head; WTI and 1/5 day changes are stored. V28 raw availability clocks, contract-chain limitations and source vintages are retained. No revised macro series or consensus surprise is manufactured. Contract-chain changes are observed price proxies when dated rolls cannot be identified. Oil/FX and global covariance prevent causal interpretation of a coefficient.

The exact tested inputs are `cross_brent_front_r1, cross_gold_front_r1, cross_copper_front_r1, cross_silver_front_r1, cross_usdinr_r1, cross_dxy_r1, cross_usdjpy_r1, cross_eurusd_r1`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.009868 | -0.008683 | -0.011334 | -0.000138 | 0.686636 |
| gap | 217 | -0.014576 | -0.018197 | -0.010097 | -0.000075 | 0.884793 |
| logrange | 217 | -0.001058 | -0.004582 | 0.003302 | 0.000011 | 1.000000 |
| logrv | 217 | 0.002151 | -0.009253 | 0.016259 | -2.348e-07 | 1.000000 |
| regular | 217 | -0.004562 | -0.003784 | -0.005526 | -0.000061 | 0.483871 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
