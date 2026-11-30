# NIFTY V34 — Executive summary

**0/417 new primary candidates qualify**: 0/416 intraday cells and 0/1 daily joint candidate. V34 distinguishes opening-gap prediction from predicting the unknown post-opening market.

The frozen research population contains **466 sessions**, **5,108 clock snapshots**, **525 stored feature/metadata columns** and **32,914 complete future intervals**. Development has 249 dates through 2025-12-31; confirmation has 217 dates through 2026-11-17. Primary regular-session comparisons use **216 dates and 3,456 interval cases**, equally represented across 16 clock/horizon cells. The 217th daily date is a special session; it is not fabricated into a normal morning observation.

The exact V33 daily law again reaches **160/217 =73.7327% accuracy, Brier 0.188501**. A protected predicted-gap law plus an independent historical RTH distribution reaches **156/217 =71.8894%, Brier 0.192158**. The incremental four correct days do not establish a reliable post-opening directional edge: the paired 21-session Brier-gain interval is **[-0.002718,0.011157]**. The new joint law is **159/217 =73.2719%, Brier 0.189842**, behind V33; its conditional component rank is 0.05 within family and 0.10 after the registered two-family correction.

Across 16 primary cells, the raw-price return control has Brier **0.253299**, the development-selected MTF/linear-memory combination **0.254358**, and neutral **0.250000**. No added group improves pooled directional Brier over the control. HAR future-risk QLIKE is **0.219028**; the selected structure/volatility-memory combination is **0.226667**. A context head has a small pooled QLIKE advantage 0.217710, but the individual cells fail qualification.

Useful scale information remains visible. A coherent HAR-scaled path law reduces future-range CRPS from **0.00112002 to 0.00092320** versus unchanged historical paths; directional Brier remains **0.253465**. Secondary expansion probability improves from historical Brier **0.172599 to 0.158886** using the base state, and to **0.156405** with richer features. These secondary comparisons have no primary selection-adjusted rank. Correct prior-EOD next-live OI gives only a small future-strike-touch increment, **0.02784465→0.02770901**; no intraday chain or dealer-flow history is invented.

All **43,168 predecessor files hash-match**. The archive retains 872,762 scored primary/control law rows, 270,666 simple law rows, compact exact recipes, fitted states, 99 selection-refitted intraday null worlds, 99 daily component worlds and 10,368 coherent joint laws. There were no credentials read, market-data API requests, orders, operational forecast writes, scheduler edits or model promotions.

![Daily direction decomposition](figures/daily-decomposition.png)

![Registered model comparisons](figures/primary-models.png)

[Detailed candidate gates](V34_CANDIDATES.md) · [Complete comparisons](V34_COMPARISON.md) · [All 18 answers](V34_CONCLUSIONS.md)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
