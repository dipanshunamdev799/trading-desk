# V28 — Reproduction And Prior Research Audit

## Executive Summary

The V27 controls reproduce, including **1,325 exact reference path hashes**. The no-leverage arm remains an exposed retrospective ablation. Oil/currency and yield/financial mediation were already tested in V8; V28's new questions concern prequential innovations, interactions, post-response diffusion and temporary versus persistent risk. This is not the first investigation of these assets.

| horizon | model | n | rv_mae | rv_crps | variance_qlike | expand25_brier | rv_cover80 |
|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 265 | 0.038528 | 0.026916 | 0.362260 | 0.172050 | 0.800000 |
| 5 | NO_LEVERAGE_exposed_ablation | 265 | 0.038096 | 0.026881 | 0.361977 | 0.172368 | 0.800000 |
| 5 | Student6_EGARCH | 265 | 0.039131 | 0.027730 | 0.419032 | 0.172771 | 0.845283 |
| 5 | Student6_GJR | 265 | 0.040896 | 0.029683 | 0.410870 | 0.180859 | 0.811321 |
| 5 | V27_persistent_GIFT | 265 | 0.047912 | 0.031971 | 0.352349 | 0.182239 | 0.720755 |
| 5 | V27_persistent_HFHAR | 265 | 0.044934 | 0.030194 | 0.338703 | 0.178062 | 0.750943 |
| 21 | Gaussian_EGARCH | 217 | 0.032533 | 0.021846 | 0.170057 | 0.151577 | 0.806452 |
| 21 | NO_LEVERAGE_exposed_ablation | 217 | 0.031337 | 0.021745 | 0.171587 | 0.146048 | 0.677419 |
| 21 | Student6_EGARCH | 217 | 0.036720 | 0.024021 | 0.209993 | 0.166967 | 0.829493 |
| 21 | Student6_GJR | 217 | 0.037332 | 0.028213 | 0.289476 | 0.195035 | 0.774194 |
| 21 | V27_persistent_GIFT | 217 | 0.047853 | 0.032458 | 0.274957 | 0.229646 | 0.635945 |
| 21 | V27_persistent_HFHAR | 217 | 0.041385 | 0.027337 | 0.220638 | 0.197776 | 0.718894 |

The monthly protected Gaussian row is MAE 0.032533, CRPS 0.021846, QLIKE 0.170057, expansion Brier 0.151577, coverage 80.6452%. Protected point GJR MAE 0.033179/QLIKE 0.199677, Student-EGARCH point expansion Brier 0.172872, weekly offshore/domestic MAE 0.036469 and IV/RV Brier 0.152707 remain separate constructions. They are not combined into one model. Direction references are weekly V23.218097 Brier, V26 risk stack.217366, V25 direct/VAR CRPS.010063532; monthly V23.210496/.022751 and V26 schedule interaction.210420398/.022663472.

Gaussian filtering/innovations use E|Z|=sqrt(2/pi); standardized Student 6 uses.75. The unchanged simulator is compensated by mu_sim=mu+alpha(.75−E|Z|)/(1−beta). V27's full 8 cell forensic completion and corrected component label construction are retained; the old component score.030617 has corrected counterpart.030586. Full-precision original HAR/GIFT predictions are recomputed for hash reproduction; a rounded CSV state is not silently substituted.

| record | already_tested | unfavorable_or_limited_evidence | material_V28_difference |
|---|---|---|---|
| V8 | Oil/INR → defensive/cyclical and US yields → financial-sector mediation; Nasdaq/VIX/Asian signals | All five intermediate MAEs worsened at both horizons; later weekly direct Brier.242160 vs matched.227906; mediated.223419 with worse CRPS. Monthly downstream only53origins/3disjoint. | Innovation-versus-change controls, predefined interactions, stronger V23–26 parents, authentic bond-price proxies and explicit release/availability rules. |
| V9 | Global direct, location, conditional law and reliability gates; domestic/global risk regression | Later global gate Brier.189435 vs domestic.188234; earlier risk gains reversed later. | Preserve global-equity/common-market relationships in economic nulls; do not treat foreign-price context itself as novel. |
| V20 | 21 first-release US CPI documents and release-date associations | Five-session rank correlation.110133, monthly−.017144; descriptive, not a consensus-surprise forecast. | Post-release completed reaction followed by next-native-clock forecasts, pooled with separate episode counts. |
| V21 | Dated weights, common-market/sector/stock decomposition and aggregation | Authentic reconstruction did not establish stable aggregate direction; stocks share market outcomes. | Economic active-return exposure using authentic weights and39date-preserving within-sector permutations. |
| V22 | Global equity transfer with FX, yields, Brent and VIX context | Direct/analogue direction generally weaker; monthly foreign-tail mixture Brier.223431 vs parent.223819, small uncertain gain. | Explicit low-dimensional economic repricing and statistical innovation mechanisms, not merely more foreign rows. |
| V25–27 | Daily conditional dynamics, HF state substitution and Gaussian/Student forensics | HF/GIFT current states can improve one-day risk yet worsen monthly forecasts; V27 corrections preserved. | Transient component decays independently of the persistent latent path, with fixed controls and conditional state nulls. |

Sources: [V8 global mechanisms](../../../nifty_forecast_v8/2026-11-24/run-001/V8_GLOBAL_CONDITIONAL_SIGNALS.md), [V9 global intelligence](../../../nifty_forecast_v9/2026-11-24/run-001/V9_GLOBAL_CONDITIONAL_INTELLIGENCE.md), [V20 CPI](../../../nifty_forecast_v20/2026-11-25/run-001/V20_ADDITIONAL_INFORMATION_DISCOVERY.md), [V22 conclusions](../../../nifty_forecast_v22/2026-11-26/run-001/V22_FINAL_RESEARCH_CONCLUSIONS.md), [V27 corrections](../../../nifty_forecast_v27/2026-11-30/run-001/V27_STATISTICAL_REVIEW_ADDENDUM.md), [complete reference metrics](comparison/risk-path-metrics.csv), [path/hash receipt](risk/receipt.json).
