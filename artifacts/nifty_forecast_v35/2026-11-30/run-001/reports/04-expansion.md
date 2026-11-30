# NIFTY V35 — Future range expansion

H1 retains V34's future log-range >1.5 times the shifted preceding-21 same-clock/horizon median, with at least ten prior ranges. The threshold is known at issue time. It is not the realized current session's total range and contains no observed-prefix outcome credit. There are **748 expansion events /3,456 forecasts (21.6435%)** on 216 dates.

The registered conditional model adds eight compression features and eligible context to the volatility state and the HAR probability offset. It uses date-weighted nested ridge with a fixed penalty family. At probability threshold 0.5 it predicts 160 positives, with 94 true positives, 66 false positives, precision **58.75%**, recall **12.5668%**, false-positive frequency **1.9097%**, AUC **0.723976** and log loss **0.480068**. Its log loss is worse than the strongest static HAR control **0.468787**, despite its small Brier improvement. These are probability diagnostics; low recall at a fixed high threshold does not imply that all sub-0.5 probabilities contain no information.

| model | event_frequency | mean_probability | brier | logloss | auc | precision | recall | false_positive_frequency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| conditional | 0.216435 | 0.192934 | 0.150405 | 0.480068 | 0.723976 | 0.587500 | 0.125668 | 0.019097 |
| derivatives | 0.216435 | 0.190505 | 0.148364 | 0.480285 | 0.736179 | 0.590643 | 0.135027 | 0.020255 |
| HAR_disp1.2 | 0.216435 | 0.210917 | 0.151678 | 0.468787 | 0.723482 | 0.519231 | 0.072193 | 0.014468 |
| V34_logit_base | 0.216435 | 0.209460 | 0.158886 | 0.492272 | 0.683532 | 0.000000 | 0.000000 | 0.000000 |
| V34_logit_rich | 0.216435 | 0.211700 | 0.156405 | 0.487139 | 0.691717 | 0.562500 | 0.012032 | 0.002025 |
| V34_history | 0.216435 | 0.186299 | 0.172599 | 0.532853 | 0.471553 | 0.000000 | 0.000000 | 0.000000 |
| HAR_empirical | 0.216435 | 0.179500 | 0.152890 | 0.472305 | 0.725639 | 0.523364 | 0.074866 | 0.014757 |

Against HAR static spread 1.2, H1 gain is **0.001272050**, below the 0.0025 practical minimum. The 21-session interval is **[−0.000943706, 0.003439564]** and the 42-session interval **[−0.000468043, 0.003017165]**. Early/later gains are **0.00133910/0.00118823**; three of four quarters are positive. Raw conditional rank **0.035**, six-family adjusted rank **0.21**. Classification: **small uncertain improvement**.

The F&O model's expansion Brier **0.148364349** is a secondary readout of a model whose registered H5 target was magnitude 0.5%. Its gain over the non-OI conditional expansion model is **0.002041139**, and it receives no new primary significance by changing the target after inspection. The full source table retains it.

All thresholds 0.25/0.5/0.75, reliability bins, clock/horizon results and all genuinely supported 5/15/30/60/90/120/remaining horizons are saved; no threshold is selected on 2026 outcomes.

[event-leaderboard.csv](../evidence/event-leaderboard.csv) · [event-calibration.csv](../evidence/event-calibration.csv) · [event-clock-horizons.csv](../evidence/event-clock-horizons.csv) · [all-clock-horizon-events.csv](../evidence/all-clock-horizon-events.csv) · [primary-periods.csv](../evidence/primary-periods.csv) · [event-primary.csv.gz](../scores/event-primary.csv.gz)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
