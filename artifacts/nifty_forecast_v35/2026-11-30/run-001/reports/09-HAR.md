# NIFTY V35 — Bounded HAR enhancement

Seven predetermined extensions predict the protected HAR's future log-QV error: seasonality, overnight decomposition, positive/negative variation, statistical jump proxies, realized range, eligible IV context and participant/event context. All retain the fixed nested penalty family and past-only monthly training. Development-only 2025 nomination selects `realized_range` at QLIKE **0.199940987** before the new 2026 secondary fit. The target is future cash-minute QV1, not daily RV5 or V27 total QV.

| model | qlike | crps | cover80 | cover90 | width90 | n_dates |
| --- | --- | --- | --- | --- | --- | --- |
| HAR | 0.219028 | 2.64421e-06 | 0.806134 | 0.902199 | 0.000013 | 216 |
| IV | 0.248462 | 2.9113e-06 | 0.789641 | 0.890336 | 0.000013 | 216 |
| V34_context | 0.217710 | 2.71897e-06 | 0.790799 | 0.890336 | 0.000014 | 216 |
| V34_control | 0.228305 | 2.75993e-06 | 0.786169 | 0.888021 | 0.000013 | 216 |
| V34_static | 0.229844 | 2.72336e-06 | 0.798900 | 0.895255 | 0.000012 | 216 |
| context | 0.232841 | 2.81681e-06 | 0.790509 | 0.894676 | 0.000014 | 216 |
| jump_proxy | 0.238941 | 2.82937e-06 | 0.801215 | 0.891493 | 0.000014 | 216 |
| overnight | 0.246728 | 2.8813e-06 | 0.791956 | 0.892361 | 0.000013 | 216 |
| realized_range | 0.206249 | 2.73818e-06 | 0.791377 | 0.890625 | 0.000013 | 216 |
| seasonality | 0.244680 | 2.8559e-06 | 0.793113 | 0.896123 | 0.000013 | 216 |
| semivariance | 0.243974 | 2.85857e-06 | 0.791377 | 0.893808 | 0.000013 | 216 |
| static60 | 0.238268 | — | — | — | — | 216 |
| static_all | 0.229107 | — | — | — | — | 216 |

Realized-range features are Donchian width, Bollinger width, opening-range/ATR, prior-session range and lagged Parkinson. Direct QLIKE improves by **0.012779346** versus HAR and **0.01146163** versus V34 context, exceeding a 0.01 point-gain floor, with a positive later mean and three of four positive quarters. However, paired 21/42-session lower bounds are negative for both strong parents. Its CRPS is worse than HAR by **9.39716e−8**, and its nominal 80%/90% coverage is **79.1377%/89.0625%**, compared with HAR **80.6134%/90.2199%**.

| control | metric | gain | early_gain | late_gain | positive_quarter_fraction | low21 | high21 | low42 | high42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HAR | qlike | 0.012779 | 0.013264 | 0.012173 | 0.750000 | -0.022561 | 0.055959 | -0.017752 | 0.044518 |
| HAR | crps | -9.39716e-08 | -1.7425e-07 | 6.37637e-09 | 0.250000 | -2.41058e-07 | 1.49352e-08 | -2.69163e-07 | 1.87134e-08 |
| V34_context | qlike | 0.011462 | 0.002927 | 0.022130 | 0.750000 | -0.013359 | 0.034235 | -0.011503 | 0.031771 |
| V34_context | crps | -1.92129e-08 | -1.15638e-07 | 1.01318e-07 | 0.750000 | -1.81664e-07 | 1.09077e-07 | -1.87404e-07 | 1.03183e-07 |
| V34_static | qlike | 0.023595 | 0.031625 | 0.013558 | 1.000000 | -0.012358 | 0.074975 | -0.007977 | 0.062900 |
| V34_static | crps | -1.48258e-08 | -5.72112e-08 | 3.8156e-08 | 0.500000 | -1.23595e-07 | 7.27282e-08 | -1.4435e-07 | 6.49551e-08 |
| V34_control | qlike | 0.022056 | 0.022960 | 0.020926 | 1.000000 | 0.004805 | 0.043223 | 0.008071 | 0.040681 |
| V34_control | crps | 2.17468e-08 | -1.49464e-08 | 6.76133e-08 | 0.750000 | -7.73852e-08 | 1.07861e-07 | -6.28948e-08 | 9.48987e-08 |
| static60 | qlike | 0.032019 | 0.040220 | 0.021768 | 1.000000 | -0.013834 | 0.093185 | -0.007489 | 0.078192 |
| static_all | qlike | 0.022859 | 0.028092 | 0.016318 | 1.000000 | -0.013825 | 0.073755 | -0.009093 | 0.060484 |

The most influential date is **2026-02-01**; its gain **4.211158** represents **152.56%** of the total net gain across dates. The mean gain would be **-0.006748** if that one date were omitted. This is an influence diagnostic, not an excuse to omit it. All dates, including adverse dates, remain in every headline score.

An explicitly post-hoc secondary follow-up repeats all seven nested fits and development nomination in 199 conditional variance-PIT date-block worlds. Selected-model rank is **0.005** versus direct HAR, static 60 and static all-history point calibration; a conservative sevenfold maximum-family diagnostic is **0.035**. Parents and raw source covariates are fixed; this does not recreate raw-market histories, prove prospective performance, or overturn failed paired intervals and CRPS.

Risk point gains also fail to transfer automatically to the joint remaining-session path law: scaling coherent cash variance with the nominated mean gives QLIKE **0.213362** versus original path **0.184987** on the distinct remaining-only population, with worse range/drawdown/low CRPS. The direct all-horizon and remaining-path scores must not be pooled.

![HAR extensions](../figures/HAR-extensions.png)

[specifications.json](../secondary/specifications.json) · [HAR-nomination.json](../secondary/HAR-nomination.json) · [HAR-followup-registration.json](../secondary/HAR-followup-registration.json) · [HAR-followup-ranks.csv](../evidence/HAR-followup-ranks.csv) · [HAR-date-influence.csv](../evidence/HAR-date-influence.csv) · [timing-joint-summary.csv](../evidence/timing-joint-summary.csv) · [protected-HAR-direct-variance.npz](../laws/protected-HAR-direct-variance.npz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
