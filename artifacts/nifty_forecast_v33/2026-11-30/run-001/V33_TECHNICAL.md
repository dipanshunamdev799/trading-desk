# NIFTY V33 — Moving averages and technical indicators

The fixed technical head does not establish incremental daily direction beyond recent returns and current GIFT.

## Fixed feature head

The database computes SMA/EMA at 5,9,10,20,21,50,100,200 sessions. Each has one-step and five-step log slopes, ATR/volatility normalization, acceleration and distance; SMA log-linear slope is separately calculated. MACD 12/26, RSI14, ADX14,20 day Bollinger position/width, Donchian distance, ATR14, past return persistence and support extrema are mechanical. The bounded 12 input head uses EMA5/21/50 and SMA21 plus fixed oscillator/trend measures; untested stored periods are not optimized discoveries. Recent 1/5/21 returns, risk and GIFT remain controls.

The exact tested inputs are `ema5_slope, ema21_slope, ema50_slope, sma21_lrslope, ema21_accel, ema21_distance, cross5_21, macd, rsi14, adx14, bbpos20, donchian20`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.008150 | -0.014574 | -0.000203 | -0.000188 | 0.695853 |
| gap | 217 | -0.003113 | -0.004402 | -0.001519 | -0.000031 | 0.894009 |
| logrange | 217 | 0.002640 | 0.007966 | -0.003949 | 0.000044 | 1.000000 |
| logrv | 217 | -0.008598 | 0.044875 | -0.074750 | 3.52554e-07 | 1.000000 |
| regular | 217 | -0.003787 | -0.004705 | -0.002651 | -0.000047 | 0.497696 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. Removal-of-technical sensitivity and shorter 126 history are retained in the ablation report. A different period chosen after viewing 2026 would remain a new exposed experiment.

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
