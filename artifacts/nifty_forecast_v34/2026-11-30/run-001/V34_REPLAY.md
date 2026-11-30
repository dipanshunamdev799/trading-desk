# NIFTY V34 — Exact V33 daily baseline replay

All 217 original 2026 daily laws replay with maximum atom error 0.0; the old model specification remains unchanged.

V33A6 is the original 08:55 price/GIFT full-day arithmetic return distribution, not an after-open model. Its past label maturity, source availability, original numerical fit and 160 atoms are preserved. The earliest old inner-fold 31-label behavior is preserved only to reproduce protected history; every new V34 fit uses at least 32 distinct inner-training dates. No current official open enters these premarket forecasts.

The same 217 dates have mean accuracy 0.737327189, Brier 0.188501044067, CRPS 0.003977699455. Only 210 dates have a genuinely observed eligible current GIFT quote; seven dates use the protected missing-input behavior. The 210-date observed-GIFT sensitivity is separately scored.

| support | model | n | correct | brier | log_loss | crps | mean_ae | close_absolute_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all217 | A0_neutral | 217 | 0.502304 | 0.250000 | 0.693147 | 0.005273 | 0.007204 | 172.666208 |
| all217 | A1_history | 217 | 0.460829 | 0.251847 | 0.696844 | 0.005309 | 0.007217 | 172.988098 |
| all217 | A2_GIFT_sign | 217 | 0.714286 | 0.204450 | 0.599489 | 0.004726 | 0.006423 | 154.016402 |
| all217 | A3_gap_neutral_RTH | 217 | 0.714286 | 0.191918 | 0.561876 | 0.003966 | 0.005492 | 131.793878 |
| all217 | A4_gap_historical_RTH | 217 | 0.718894 | 0.192158 | 0.562942 | 0.003982 | 0.005527 | 132.594090 |
| all217 | A5_gap_conditioned_RTH | 217 | 0.709677 | 0.192240 | 0.563323 | 0.003981 | 0.005526 | 132.545996 |
| all217 | A6_exact_V33 | 217 | 0.737327 | 0.188501 | 0.556827 | 0.003978 | 0.005415 | 129.774497 |
| all217 | A7_joint | 217 | 0.732719 | 0.189842 | 0.559896 | 0.003948 | 0.005400 | 129.435139 |
| observed_GIFT | A0_neutral | 210 | 0.509524 | 0.250000 | 0.693147 | 0.005311 | 0.007270 | 174.088153 |
| observed_GIFT | A1_history | 210 | 0.461905 | 0.251814 | 0.696778 | 0.005345 | 0.007281 | 174.349895 |
| observed_GIFT | A2_GIFT_sign | 210 | 0.723810 | 0.202837 | 0.596178 | 0.004742 | 0.006460 | 154.745808 |
| observed_GIFT | A3_gap_neutral_RTH | 210 | 0.723810 | 0.189984 | 0.557504 | 0.003965 | 0.005502 | 131.874274 |
| observed_GIFT | A4_gap_historical_RTH | 210 | 0.723810 | 0.190401 | 0.558944 | 0.003982 | 0.005539 | 132.734507 |
| observed_GIFT | A5_gap_conditioned_RTH | 210 | 0.714286 | 0.190605 | 0.559581 | 0.003983 | 0.005541 | 132.750548 |
| observed_GIFT | A6_exact_V33 | 210 | 0.738095 | 0.187164 | 0.553712 | 0.003977 | 0.005431 | 129.988899 |
| observed_GIFT | A7_joint | 210 | 0.733333 | 0.188258 | 0.556280 | 0.003947 | 0.005410 | 129.523602 |

[Per-date exact replay](replay/V33-exact-replay.csv) · [Receipt](decomposition/receipt.json) · [All retained laws](decomposition/law-index.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
