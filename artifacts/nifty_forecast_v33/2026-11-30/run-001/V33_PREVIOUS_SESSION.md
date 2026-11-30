# NIFTY V33 — Previous-session closing behavior

Previous closing structure has isolated point changes; it does not yield a qualified new forecast.

## Fixed feature head

Close location, upper/lower wicks, signed body/range, prior gap/RTH, last 15/30/60 minute movement, closing acceleration, consecutive closes and range compression use completed prior sessions. Mechanical 5 session high/low and pivots are stored; no retrospectively identified unconfirmed swing is an input.

The exact tested inputs are `close_location, upper_wick, lower_wick, body_range, prior_gap, prior_rth, last15, last30, last60, closing_accel, consecutive_closes, range_compression`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.002842 | -0.000778 | -0.005395 | -0.000087 | 0.718894 |
| gap | 217 | 0.005291 | 0.012908 | -0.004132 | -0.000010 | 0.898618 |
| logrange | 217 | -0.000376 | -0.001453 | 0.000956 | -0.000034 | 1.000000 |
| logrv | 217 | 0.032931 | 0.029088 | 0.037686 | 4.67519e-07 | 1.000000 |
| regular | 217 | 0.001771 | 0.002971 | 0.000285 | 4.51336e-06 | 0.548387 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
