# NIFTY V34 — Gap-only versus full-day models

Most full-day directional performance is retained by the predicted opening gap plus a simple RTH distribution.

A0 is a symmetric neutral empirical law. A1 uses past daily returns. A2 conditions historical daily returns on current GIFT sign, with 20 unconditional pseudo-observations and a 15 matching-date minimum. A3 adds a symmetric zero-median historical RTH distribution to the protected predicted gap. A4 adds ordinary historical RTH independently. A5 integrates a gap-conditioned RTH kernel over predicted gap atoms; bandwidth=max (0.75 past gapSD, 0.0005), with 30 unconditional pseudo-observations. **No actual current open or gap is used in A0–A7 premarket inputs.** A6 is exactV33. A7 fits joint gap/RTH components and pairs historical residuals.

| model | n | correct | brier | log_loss | crps | cover80 | cover90 | width90 | close_absolute_error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0_neutral | 217 | 0.502304 | 0.250000 | 0.693147 | 0.005273 | 0.709677 | 0.815668 | 0.024703 | 172.666208 |
| A1_history | 217 | 0.460829 | 0.251847 | 0.696844 | 0.005309 | 0.709677 | 0.811060 | 0.024892 | 172.988098 |
| A2_GIFT_sign | 217 | 0.714286 | 0.204450 | 0.599489 | 0.004726 | 0.695853 | 0.838710 | 0.022862 | 154.016402 |
| A3_gap_neutral_RTH | 217 | 0.714286 | 0.191918 | 0.561876 | 0.003966 | 0.760369 | 0.870968 | 0.022437 | 131.793878 |
| A4_gap_historical_RTH | 217 | 0.718894 | 0.192158 | 0.562942 | 0.003982 | 0.746544 | 0.857143 | 0.022500 | 132.594090 |
| A5_gap_conditioned_RTH | 217 | 0.709677 | 0.192240 | 0.563323 | 0.003981 | 0.751152 | 0.857143 | 0.022235 | 132.545996 |
| A6_exact_V33 | 217 | 0.737327 | 0.188501 | 0.556827 | 0.003978 | 0.755760 | 0.843318 | 0.022693 | 129.774497 |
| A7_joint | 217 | 0.732719 | 0.189842 | 0.559896 | 0.003948 | 0.755760 | 0.852535 | 0.022818 | 129.435139 |

A6 has a point advantage over A4, but its paired 21/42 block intervals include zero. A7's Brier gain versus A4 is 0.002316, below 0.0025, and A7 is worse than A6 by 0.001341. Its within-family component rank 0.05 becomes 0.10 after the registered two-family correction. Gap-only is a distribution of opening plus unknown RTH, not an assumption that the market stops at the open.

[Exact laws and fits](decomposition/) · [Conditional component nulls](nulls/daily-receipt.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
