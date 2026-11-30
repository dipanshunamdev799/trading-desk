# NIFTY V35 — Complete model comparison and clock planes

The complete comparison is keyed by target and forecast plane. There is no meaningful single leaderboard combining Brier, QLIKE and CRPS, or current-session, next-session and monthly outcomes. Every table retains its clock, target definition, independent date count and appropriate eligibility. Primary loss means first average clock/horizon rows within date; additional missing-strike tables state their own weighting.

[complete-model-leaderboard.csv.gz](../evidence/complete-model-leaderboard.csv.gz) · [event-clock-horizons.csv](../evidence/event-clock-horizons.csv) · [all-clock-horizon-events.csv](../evidence/all-clock-horizon-events.csv) · [movement-source-summary.csv](../evidence/movement-source-summary.csv) · [joint-summary.csv](../evidence/joint-summary.csv) · [HAR-extension-summary.csv](../evidence/HAR-extension-summary.csv) · [behavior-summary.csv](../evidence/behavior-summary.csv) · [barrier-summary.csv](../evidence/barrier-summary.csv)

The complete interval grid has 32,914 authentic supported cases. Only 09:25/10:20/12:30/14:00 and 15/30/60/remaining regular-session horizons enter the six primary comparisons. Next 5/90/120-minute and additional clock results are secondary and never extend beyond actual session end. Two special sessions retain their observed schedules; no evening bars or missing-minute interpolation are invented.

The full-cash-session secondary study uses 08:55 information for the current session and current intraday information for the **next full cash session's open-to-close/range/QV1**. It is not next-close return measured from today's mark and excludes the intervening overnight gap from its cash QV. Next-session open is a label reference only, never an input. Its outcome matures next date 18:00 before reuse in outer/inner training.

| plane | clock | target | model | qlike | crps | cover80 | cover90 | n_dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| intraday_next_full_cash_session | 0925 | arithmetic_range | HAR | — | 0.002608 | 0.748837 | 0.883721 | 215 |
| intraday_next_full_cash_session | 0925 | arithmetic_range | HAR_IV_GIFT | — | 0.002557 | 0.753488 | 0.851163 | 215 |
| intraday_next_full_cash_session | 0925 | logvar | HAR | 0.180128 | 0.000016 | 0.786047 | 0.883721 | 215 |
| intraday_next_full_cash_session | 0925 | logvar | HAR_IV_GIFT | 0.184479 | 0.000015 | 0.772093 | 0.865116 | 215 |
| intraday_next_full_cash_session | 1020 | arithmetic_range | HAR | — | 0.002608 | 0.748837 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1020 | arithmetic_range | HAR_IV_GIFT | — | 0.002546 | 0.762791 | 0.860465 | 215 |
| intraday_next_full_cash_session | 1020 | logvar | HAR | 0.180128 | 0.000016 | 0.786047 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1020 | logvar | HAR_IV_GIFT | 0.183312 | 0.000015 | 0.772093 | 0.869767 | 215 |
| intraday_next_full_cash_session | 1230 | arithmetic_range | HAR | — | 0.002608 | 0.748837 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1230 | arithmetic_range | HAR_IV_GIFT | — | 0.002517 | 0.772093 | 0.874419 | 215 |
| intraday_next_full_cash_session | 1230 | logvar | HAR | 0.180128 | 0.000016 | 0.786047 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1230 | logvar | HAR_IV_GIFT | 0.181891 | 0.000014 | 0.781395 | 0.879070 | 215 |
| intraday_next_full_cash_session | 1400 | arithmetic_range | HAR | — | 0.002608 | 0.748837 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1400 | arithmetic_range | HAR_IV_GIFT | — | 0.002520 | 0.776744 | 0.874419 | 215 |
| intraday_next_full_cash_session | 1400 | logvar | HAR | 0.180128 | 0.000016 | 0.786047 | 0.883721 | 215 |
| intraday_next_full_cash_session | 1400 | logvar | HAR_IV_GIFT | 0.184755 | 0.000015 | 0.776744 | 0.879070 | 215 |
| premarket_current_cash_session | 0855 | arithmetic_range | HAR | — | 0.002496 | 0.769585 | 0.866359 | 217 |
| premarket_current_cash_session | 0855 | arithmetic_range | HAR_IV_GIFT | — | 0.002420 | 0.764977 | 0.875576 | 217 |
| premarket_current_cash_session | 0855 | logvar | HAR | 0.159901 | 0.000015 | 0.764977 | 0.880184 | 217 |
| premarket_current_cash_session | 0855 | logvar | HAR_IV_GIFT | 0.197803 | 0.000014 | 0.764977 | 0.870968 | 217 |

The newly fitted three-HF-input 08:55 cash-QV1 HAR has QLIKE **0.159901**, versus IV/GIFT-rich **0.197803**, while arithmetic-range CRPS is **0.002495708/0.002420389**. On 215 next-session dates, QV1 HAR is **0.180128** versus rich **0.181891–0.184755**. These are different targets and specifications from protected V33 daily **RTH RV5 HAR 0.178833**, so cross-target point comparisons cannot establish a replacement. The historical V27 total-QV GIFT model likewise remains separate.

[full-session-cases.csv.gz](../database/full-session-cases.csv.gz) · [full-session-receipt.json](../database/full-session-receipt.json) · [full-session-complete.csv.gz](../scores/full-session-complete.csv.gz) · [full-session-summary.csv](../evidence/full-session-summary.csv) · [full-session-maturity.csv](../audit/full-session-maturity.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
