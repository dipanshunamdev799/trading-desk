# NIFTY V35 — Option-relevant physical movement diagnostics

This track compares the physical expected magnitude/range from HAR scenarios with movements implied by explicitly assumed IV time conversions. The input is prior-EOD annual **decimal IV**, not a current option premium. A value 0.13 means 13%. Two assumptions are retained: trading time sigma=IV×sqrt(minutes/(252×375)), and calendar time sigma=IV×sqrt(minutes/(365×1440)). Neither is silently declared the true intraday option clock.

For comparison only, Gaussian expected absolute return is sqrt(2/pi)×sigma, and Brownian expected high-low range is sqrt(8/pi)×sigma. These are model assumptions with distinct quantities and units, not observed straddles. The archive stores physical E|return|, E range, sqrt(E QV), physical/implied variance ratio and probability/actual event |return|≥assumed sigma at every primary clock/horizon.

| IV_clock_assumption | clock | horizon | prior_EOD_annual_decimal_IV | implied_sd | physical_QV_sd | physical_E_abs | physical_E_range | physical_to_implied_variance | brier | n_dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calendar_time_365x1440 | 0925 | 0 | 0.141267 | 0.003723 | 0.005745 | 0.004500 | 0.008726 | 2.792254 | 0.260926 | 216 |
| calendar_time_365x1440 | 0925 | 15 | 0.141267 | 0.000755 | 0.001631 | 0.001262 | 0.002461 | 5.453981 | 0.231720 | 216 |
| calendar_time_365x1440 | 0925 | 30 | 0.141267 | 0.001067 | 0.002163 | 0.001649 | 0.003240 | 4.816352 | 0.233502 | 216 |
| calendar_time_365x1440 | 0925 | 60 | 0.141267 | 0.001509 | 0.002774 | 0.002042 | 0.004206 | 3.966821 | 0.243098 | 216 |
| calendar_time_365x1440 | 1020 | 0 | 0.141267 | 0.003431 | 0.004890 | 0.003681 | 0.007344 | 2.349283 | 0.262705 | 216 |
| calendar_time_365x1440 | 1020 | 15 | 0.141267 | 0.000755 | 0.001083 | 0.000847 | 0.001598 | 2.374655 | 0.246306 | 216 |
| calendar_time_365x1440 | 1020 | 30 | 0.141267 | 0.001067 | 0.001494 | 0.001143 | 0.002234 | 2.248250 | 0.247271 | 216 |
| calendar_time_365x1440 | 1020 | 60 | 0.141267 | 0.001509 | 0.002026 | 0.001487 | 0.003016 | 2.061008 | 0.252210 | 216 |
| calendar_time_365x1440 | 1230 | 0 | 0.141267 | 0.002614 | 0.003843 | 0.002661 | 0.005588 | 2.493200 | 0.261913 | 216 |
| calendar_time_365x1440 | 1230 | 15 | 0.141267 | 0.000755 | 0.001011 | 0.000633 | 0.001283 | 2.073292 | 0.235406 | 216 |
| calendar_time_365x1440 | 1230 | 30 | 0.141267 | 0.001067 | 0.001394 | 0.000913 | 0.001881 | 1.960676 | 0.246368 | 216 |
| calendar_time_365x1440 | 1230 | 60 | 0.141267 | 0.001509 | 0.001942 | 0.001302 | 0.002687 | 1.883414 | 0.230714 | 216 |
| calendar_time_365x1440 | 1400 | 0 | 0.141267 | 0.001849 | 0.002942 | 0.001959 | 0.004231 | 2.950990 | 0.261257 | 216 |
| calendar_time_365x1440 | 1400 | 15 | 0.141267 | 0.000755 | 0.001080 | 0.000701 | 0.001517 | 2.357958 | 0.233242 | 216 |
| calendar_time_365x1440 | 1400 | 30 | 0.141267 | 0.001067 | 0.001554 | 0.000991 | 0.002187 | 2.430755 | 0.232338 | 216 |
| calendar_time_365x1440 | 1400 | 60 | 0.141267 | 0.001509 | 0.002251 | 0.001510 | 0.003173 | 2.519811 | 0.262971 | 216 |
| trading_time_252x375 | 0925 | 0 | 0.141267 | 0.008780 | 0.005745 | 0.004500 | 0.008726 | 0.502032 | 0.130234 | 216 |
| trading_time_252x375 | 0925 | 15 | 0.141267 | 0.001780 | 0.001631 | 0.001262 | 0.002461 | 0.980596 | 0.194855 | 216 |
| trading_time_252x375 | 0925 | 30 | 0.141267 | 0.002517 | 0.002163 | 0.001649 | 0.003240 | 0.865954 | 0.168677 | 216 |
| trading_time_252x375 | 0925 | 60 | 0.141267 | 0.003560 | 0.002774 | 0.002042 | 0.004206 | 0.713213 | 0.145082 | 216 |
| trading_time_252x375 | 1020 | 0 | 0.141267 | 0.008091 | 0.004890 | 0.003681 | 0.007344 | 0.422388 | 0.103323 | 216 |
| trading_time_252x375 | 1020 | 15 | 0.141267 | 0.001780 | 0.001083 | 0.000847 | 0.001598 | 0.426950 | 0.114629 | 216 |
| trading_time_252x375 | 1020 | 30 | 0.141267 | 0.002517 | 0.001494 | 0.001143 | 0.002234 | 0.404223 | 0.075872 | 216 |
| trading_time_252x375 | 1020 | 60 | 0.141267 | 0.003560 | 0.002026 | 0.001487 | 0.003016 | 0.370558 | 0.075907 | 216 |
| trading_time_252x375 | 1230 | 0 | 0.141267 | 0.006165 | 0.003843 | 0.002661 | 0.005588 | 0.448264 | 0.115577 | 216 |
| trading_time_252x375 | 1230 | 15 | 0.141267 | 0.001780 | 0.001011 | 0.000633 | 0.001283 | 0.372767 | 0.096351 | 216 |
| trading_time_252x375 | 1230 | 30 | 0.141267 | 0.002517 | 0.001394 | 0.000913 | 0.001881 | 0.352519 | 0.093131 | 216 |
| trading_time_252x375 | 1230 | 60 | 0.141267 | 0.003560 | 0.001942 | 0.001302 | 0.002687 | 0.338628 | 0.105302 | 216 |
| trading_time_252x375 | 1400 | 0 | 0.141267 | 0.004360 | 0.002942 | 0.001959 | 0.004231 | 0.530572 | 0.139012 | 216 |
| trading_time_252x375 | 1400 | 15 | 0.141267 | 0.001780 | 0.001080 | 0.000701 | 0.001517 | 0.423948 | 0.087650 | 216 |
| trading_time_252x375 | 1400 | 30 | 0.141267 | 0.002517 | 0.001554 | 0.000991 | 0.002187 | 0.437036 | 0.080546 | 216 |
| trading_time_252x375 | 1400 | 60 | 0.141267 | 0.003560 | 0.002251 | 0.001510 | 0.003173 | 0.453048 | 0.095423 | 216 |

Threshold-event probabilities are assessed against their actual frequencies under each assumption. A high or low physical/implied ratio can reflect the clock, IV risk premia, target mismatch, source staleness or model error; it is not evidence that a specific option is cheap or expensive. No bid/ask, Greeks, tradable premium, transaction cost or execution history was fabricated, and no option trade, capital allocation or profit claim follows.

[option-movement-diagnostics.csv.gz](../scores/option-movement-diagnostics.csv.gz) · [option-movement-summary.csv](../evidence/option-movement-summary.csv) · [options-receipt.json](../secondary/options-receipt.json) · [absolute-return-HAR.csv.gz](../scores/absolute-return-HAR.csv.gz) · [extreme-absolute-summary.csv](../evidence/extreme-absolute-summary.csv) · [extreme-range-summary.csv](../evidence/extreme-range-summary.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
