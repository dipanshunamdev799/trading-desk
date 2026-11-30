# NIFTY V33 — Participant and institutional positioning

Exchange-wide participant positioning is not NIFTY-specific participant identity.

## Fixed feature head

FII/DII/Pro/Client index-futures own-side ratios, FII 1/5 changes, concentration and participant volume activity are delayed until next session 08:15. The source covers exchange-wide index derivatives; it cannot identify NIFTY-only holdings, dealer positions or signed aggressive flow. Gross/net ratios and changes are mechanically distinct from cash net flow; publication allowance is an assumption retained from V19/V20.

The exact tested inputs are `FII_index_futures_own_ratio, FII_index_futures_d1, FII_index_futures_d5, DII_index_futures_own_ratio, Pro_index_futures_own_ratio, Client_index_futures_own_ratio, index_futures_detail_hhi, participant_volume_z`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.009445 | -0.004235 | -0.015890 | -0.000152 | 0.682028 |
| gap | 217 | -0.002454 | -0.005122 | 0.000845 | -0.000033 | 0.866359 |
| logrange | 217 | -0.009012 | -0.013474 | -0.003491 | -0.000058 | 1.000000 |
| logrv | 217 | -0.026484 | -0.013999 | -0.041930 | -3.11947e-07 | 1.000000 |
| regular | 217 | -0.003731 | -0.002935 | -0.004715 | -0.000019 | 0.520737 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
