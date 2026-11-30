# NIFTY V35 — Exact V34 risk-result reproduction

Before testing extensions, V35 independently refit V34 HAR and the participant/event context risk model from their original chronological training sets. Saved coefficients, normalizers, forecast means and empirical residual quantiles reproduce within 1e−10. The V34 base/rich classifiers reproduce every probability for expansion, contraction and magnitude 0.5%; their original Brier calculations were also independently reconstructed across 138,240 classifier rows.

All **10,368** original historical, HAR and return-plus-HAR path laws were rebuilt from the authentic cash profiles, the original 128 donor choices, scale and drift recipes. This checks **1,327,104** atoms and all nine original functionals, with maximum atom error **1.39e-17**. It preserves source clocks, same-clock/horizon support, buffered mark lag, closing reconciliation, donor eligibility and the original runup definition.

Original log-range CRPS improves from **0.001120022** for historical paths to **0.000923198** for HAR paths; future QV1 path QLIKE improves from **0.431349** to **0.219560134**. These remain useful historical volatility-scaling results. New V35 arithmetic-range CRPS for the identical HAR law is **0.000929189**, a distinct target and unit. Direct HAR variance-law QLIKE **0.219027895** and path-law QLIKE **0.219560134** differ because finite donor selection and scale clipping do not exactly reproduce the direct residual law.

The direct HAR 80%/90% variance coverage is **80.6134%/90.2199%**; the coherent path variance coverage is **89.5833%/96.1227%**; the range coverage is **85.3299%/93.2581%**. The broad path variance intervals do not imply identical range miscalibration.

The original context point QLIKE **0.217710** versus HAR **0.219028** is retained as a small uncertain V34 finding, not promoted. Exact score, law and fit receipts below make replay separate from the new empirical tests.

[HAR-context-fit-reconstruction.csv](../replay/HAR-context-fit-reconstruction.csv) · [HAR-path-reconstruction.csv](../replay/HAR-path-reconstruction.csv) · [classifier-reconstruction.csv](../replay/classifier-reconstruction.csv) · [classifier-score-receipt.json](../replay/classifier-score-receipt.json) · [all-V34-path-laws.csv.gz](../replay/all-V34-path-laws.csv.gz) · [full-path-receipt.json](../replay/full-path-receipt.json)

[Original V34 path scores](../../../../nifty_forecast_v34/2026-11-30/run-001/paths/scores.csv.gz) · [Original V34 classifications](../../../../nifty_forecast_v34/2026-11-30/run-001/secondary/classifications.csv.gz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
