# NIFTY V30 — Implied versus realized risk

## Executive Summary

Implied-realized disagreement helps the Gaussian weekly point score modestly, but it does not qualify against the strongest references, and it worsens the raw-IV parent and monthly forecasts.

| horizon | parent | clock | gain | later_gain | low21 | high21 | low42 | high42 |
|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 1500 | 0.000319 | 0.000542 | -0.000554 | 0.001357 | -0.000595 | 0.001313 |
| 5 | Gaussian_EGARCH | 1815 | 0.000234 | 0.000543 | -0.000780 | 0.001290 | -0.000772 | 0.001261 |
| 5 | raw_IV | 1500 | -0.000362 | -0.000739 | -0.001116 | 0.000331 | -0.001168 | 0.000337 |
| 5 | raw_IV | 1815 | -0.000415 | -0.000665 | -0.001289 | 0.000297 | -0.001181 | 0.000292 |
| 21 | Gaussian_EGARCH | 1500 | -0.000939 | -0.001607 | -0.002917 | 0.000965 | -0.003424 | 0.001035 |
| 21 | Gaussian_EGARCH | 1815 | -0.000931 | -0.001612 | -0.002961 | 0.001046 | -0.003418 | 0.001057 |
| 21 | raw_IV | 1500 | -0.000531 | -0.001232 | -0.002029 | 0.000917 | -0.002284 | 0.001002 |
| 21 | raw_IV | 1815 | -0.000528 | -0.001243 | -0.002064 | 0.000972 | -0.002309 | 0.001081 |

At 15:00 the weekly Gaussian gain is about 0.000319, below 0.0005, with 21-session interval [−0.000554,+0.001357]. On the raw-IV weekly parent the same design worsens CRPS 0.026553→0.026915. Monthly Gaussian worsens 0.022500→0.023439. Features are the inherited prior/as-of-08:55 IV level, term and skew proxies, calibrated to later physical outcomes using matured labels. No fresh intraday IV, bid/ask, depth or option surface is manufactured. EOD traded marks and priced risk-neutral distributions are not physical probabilities. Original expiry/liquidity/quality restrictions remain those of the frozen V12–V25 extraction; unknown historical receipt vintages are not upgraded to genuine contemporaneous captures.

[Research index](README.md).
