# NIFTY V33 — Dated constituent weights and market breadth

Broad exchange participation and dated NIFTY contribution proxies are distinct research inputs.

## Fixed feature head

The primary head uses authentic exchange advance/dispersion/concentration/activity and equal-weight information where present. A separate secondary head aggregates 21,999 dated constituent rows using 22 official snapshots applied only after the archived guarded lag. Weighted advance, dispersion, contribution concentration and equal-minus-weighted returns use completed prior sessions and next 08:15 availability. Future membership is not borrowed.

The exact tested inputs are `allEQ_advance, allEQ_dispersion, eq500_spread5, stock_equal, seed300_advance`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.001663 | -0.005283 | 0.002816 | -0.000038 | 0.728111 |
| gap | 217 | -0.000196 | 0.004279 | -0.005733 | 0.000014 | 0.889401 |
| logrange | 217 | -0.000587 | 0.002232 | -0.004075 | 2.91019e-06 | 1.000000 |
| logrv | 217 | 0.023172 | 0.037945 | 0.004896 | 1.8268e-07 | 1.000000 |
| regular | 217 | -0.000738 | -0.001441 | 0.000131 | -0.000017 | 0.548387 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

The weighted proxy covers 438 source sessions; exact daily float weights and corporate-action drift remain unavailable. This limitation does not erase the authentic dated snapshots.

| target | model | n | brier | crps | primary_loss |
| --- | --- | --- | --- | --- | --- |
| daily | control | 217 | 0.188501 | 0.003978 | 0.188501 |
| daily | dated_weighted_breadth | 217 | 0.194058 | 0.004076 | 0.194058 |
| gap | control | 217 | 0.085639 | 0.001514 | 0.085639 |
| gap | dated_weighted_breadth | 217 | 0.088336 | 0.001530 | 0.088336 |
| logrange | control | 217 | 0.000000 | 0.002432 | 0.179120 |
| logrange | dated_weighted_breadth | 217 | 0.000000 | 0.002425 | 0.179192 |
| logrv | control | 217 | 0.000000 | 0.000016 | 0.432265 |
| logrv | dated_weighted_breadth | 217 | 0.000000 | 0.000016 | 0.422541 |
| regular | control | 217 | 0.252205 | 0.003904 | 0.252205 |
| regular | dated_weighted_breadth | 217 | 0.253262 | 0.003907 | 0.253262 |

Native intraday breadth comes only from source-supported snapshots. The original 3,200 rows/400 days are reused as prior evidence; the new secondary same-clock suffix/next-session target is clearly identified.

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
