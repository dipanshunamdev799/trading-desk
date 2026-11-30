# NIFTY V35 — Protected forecasting model inventory

The model inventory contains **25** exact model/target anchors. Clock, horizon, target and population are part of model identity; the lowest number from each row cannot be combined into a fictional best model.

Daily opening: V16 `gift_raw` at 08:55 has 220/248 correct (**88.7097%**) and Brier **0.100841453** on its own opening population; V17 `raw_overnight` Brier **0.100795** is a distinct law. V33 daily price/GIFT direction has **160/217 correct (73.7327%)**, Brier **0.188501044**. V34 predicted-gap/historical-RTH A4 has **156/217 (71.8894%)**, Brier **0.192157952**, retaining **94.0537%** of V33's specified Brier skill relative to neutral. This is descriptive retention, not causal attribution. V34's A7 **0.189841873** does not replace V33.

Daily risk: V33 RTH subsampled RV5 HAR QLIKE **0.178833** on 217 dates, V27 GIFT-informed total QV **0.265910** on 265 origins, and V34 intraday future QV1 HAR **0.219028** on the primary 216-date plane remain separate. V34 coherent log-range CRPS **0.000923198** is not arithmetic-range CRPS. V35's HAR-derived expansion probability is a stronger threshold benchmark from the old law.

Weekly endpoint reference: native 09:10 V23 direction Brier **0.218097385**, CRPS **0.010115620** on 265 origins; premarket 08:55 reference **0.238112885/0.010308547** on 265; previous-day 17:00 **0.239416318/0.010697647** on 263. V25's protected 75/25 VAR return mixture has CRPS **0.010063532** versus V24 **0.010071630**, a small uncertain distribution gain, not a stronger directional claim. Raw-IV risk remains separately identified.

Monthly endpoint reference: native 09:10 V23/V26 sign Brier **0.210495797**, CRPS **0.022751327** on 217 origins; premarket 08:55 **0.250000000/0.025542840** on 217; previous-day 17:00 **0.250000000/0.025641868** on 216. The distinct `V24_StudentGJR_sign_path` preserved by V26 has endpoint CRPS **0.022693259**, not the V23 sign-law CRPS. Gaussian EGARCH and ordinary refreshed Gaussian future-risk references retain their original monthly populations/planes; V26's monthly expansion Brier **0.151577** and volatility MAE **0.032533** have wide uncertainty and only 11 disjoint monthly outcomes in that diagnostic. The exact V30 `completed_Gaussian_filter` at **18:15**, C21, keeps parameters/donors fixed while consuming the completed current return; its future-volatility CRPS is **0.021963**, QLIKE **0.170502**, on 217 origins. This control is not available at 15:00. V30's protected raw-IV C5 parent at 18:15 retains future-volatility CRPS **0.026510**, QLIKE **0.297860**, on 265 origins; these C-window values do not replace the original fixed-window target scores.

No protected reference is labeled independently prospective or automatically tradable. The source-specific inventory provides exact inputs, artifacts and limits rather than one pooled best score.

[protected-model-inventory.csv](../knowledge/protected-model-inventory.csv) · [findings-register.json](../knowledge/findings-register.json) · [version-coverage-V1-V35.csv](../knowledge/version-coverage-V1-V35.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
