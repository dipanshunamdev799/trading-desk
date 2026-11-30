# NIFTY V35 — Futures and options movement intelligence

The registered H5 asks whether corrected prior-EOD next-live-expiry OI/volume information adds to magnitude ≥0.5% prediction after volatility/compression controls. It scores **0.063524357** versus the stronger non-OI conditional **0.063419139**: gain **−0.000105218**, with negative later performance and adjusted rank 1. It fails. HAR-derived magnitude discrimination remains stronger than the old V34 rich classifier (Brier **0.063886** versus **0.076503**).

Secondary derivative readouts reach expansion **0.148364**, contraction **0.161049**, magnitude **0.063524** and direction **0.255684**. These differ by target and are not four newly qualified findings. In particular, the expansion readout cannot inherit H5's magnitude rank.

Outward strike tests add exact HAR-derived touch probability before testing OI. Strong controls include strike distance and its square, distance relative to HAR risk, prior-EOD IV, IV/HAR ratio, remaining time, expiry, round-number proximity, gap and known prefix. Genuine chain strikes and round-number levels are retained as placebos/alternative barriers.

| kind | model | brier | logloss | n_rows | n_dates |
| --- | --- | --- | --- | --- | --- |
| OI_peak | HAR_distance_IV | 0.023276 | 0.099614 | 6520 | 216 |
| OI_peak | HAR_distance_IV_OI | 0.023120 | 0.097758 | 6520 | 216 |
| OI_peak | HAR_empirical_touch | 0.012597 | 0.042783 | 6520 | 216 |
| chain_random | HAR_distance_IV | 0.009096 | 0.050884 | 6732 | 216 |
| chain_random | HAR_distance_IV_OI | 0.009096 | 0.050857 | 6732 | 216 |
| chain_random | HAR_empirical_touch | 0.005710 | 0.021247 | 6732 | 216 |
| round_number | HAR_distance_IV | 0.081379 | 0.277468 | 4300 | 216 |
| round_number | HAR_distance_IV_OI | 0.081335 | 0.277452 | 4300 | 216 |
| round_number | HAR_empirical_touch | 0.061123 | 0.195799 | 4300 | 216 |

The simple coherent HAR touch law scores **0.0125966** at OI peaks, much better than HAR/distance/IV/OI logistic **0.0231200**. Adding OI to the latter yields only a small point gain, while its paired case-then-date OI increment is **0.000119391** with 21/42-session lower bounds below zero. The source summary first averages all eligible strike rows within date; the paired test first averages the matched sides within case and then date. Both weighting definitions are saved and must not be numerically interchanged. No OI-support/resistance mechanism is established.

| kind | gain | late_gain | low21 | high21 | low42 | high42 |
| --- | --- | --- | --- | --- | --- | --- |
| OI_peak | 0.000119 | 0.000226 | -6.79663e-06 | 0.000244 | -0.000034 | 0.000233 |
| chain_random | 8.13347e-08 | -1.36147e-06 | -2.50512e-06 | 2.36602e-06 | -1.8566e-06 | 1.99852e-06 |
| round_number | 0.000053 | -0.000068 | -0.000249 | 0.000381 | -0.000259 | 0.000374 |

A separate sensitivity rebuilds the threshold-attainment target from only the physically future cash-minute highs/lows, excluding the issue-price point, the unpublished interval and official-close reconciliation. No inherited actual labels change in this dataset. It refits both logistic controls with the strict HAR cash-touch probability and preserves all old targets/results; the separate scores below prevent elapsed-only movement from being credited as new future intelligence. Threshold attainment is not an invented first-crossing side order.

| kind | model | brier | logloss | n_rows | n_dates |
| --- | --- | --- | --- | --- | --- |
| OI_peak | HAR_distance_IV | 0.023276 | 0.099612 | 6520 | 216 |
| OI_peak | HAR_distance_IV_OI | 0.023120 | 0.097757 | 6520 | 216 |
| OI_peak | HAR_empirical_touch | 0.012598 | 0.042786 | 6520 | 216 |
| chain_random | HAR_distance_IV | 0.009096 | 0.050883 | 6732 | 216 |
| chain_random | HAR_distance_IV_OI | 0.009096 | 0.050856 | 6732 | 216 |
| chain_random | HAR_empirical_touch | 0.005710 | 0.021247 | 6732 | 216 |
| round_number | HAR_distance_IV | 0.081379 | 0.277468 | 4300 | 216 |
| round_number | HAR_distance_IV_OI | 0.081335 | 0.277452 | 4300 | 216 |
| round_number | HAR_empirical_touch | 0.061122 | 0.195797 | 4300 | 216 |

[strict-cash-barriers.csv.gz](../scores/strict-cash-barriers.csv.gz) · [strict-cash-barrier-paired.csv](../evidence/strict-cash-barrier-paired.csv) · [strict-cash-barrier-receipt.json](../secondary/strict-cash-barrier-receipt.json)

The source remains an authentic prior-EOD next-live chain with expiry eligibility, rather than a fabricated current intraday chain. Historical Greeks, dealer positions, signed order flow, bid/ask and unavailable intraday volatility surfaces are data-blocked. Current front-futures columns retain their original lagged context meaning; no fresh observation is inferred.

[barrier-increments.csv.gz](../scores/barrier-increments.csv.gz) · [barrier-features.csv.gz](../database/barrier-features.csv.gz) · [barrier-summary.csv](../evidence/barrier-summary.csv) · [barrier-paired.csv](../evidence/barrier-paired.csv) · [options-receipt.json](../secondary/options-receipt.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
