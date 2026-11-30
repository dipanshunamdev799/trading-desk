# V25 — Daily Learning And Sample Efficiency

Daily, three-, five-,21-session and pooled labels train equivalent six-input linear models with the same Ridge 125 feature penalty and 25 intercept penalty, origin-only standardization and clipping. Targets are h-session log return divided by h×the origin's trailing daily SD. Predictions are expressed in per-day units. Each h-label must finish before the snapshot; rolling memory is 252 eligible start dates. Pooled fits give total weight one to each start date, preventing dates with four labels from counting four times. They are not four independent observations.

| horizon | origins | minimum_labels | maximum_labels | minimum_dates | maximum_dates |
| --- | --- | --- | --- | --- | --- |
| 1 | 390 | 60 | 252 | 60 | 252 |
| 21 | 370 | 60 | 252 | 60 | 252 |
| 3 | 388 | 60 | 252 | 60 | 252 |
| 5 | 386 | 60 | 252 | 60 | 252 |
| pooled | 390 | 214 | 1008 | 60 | 272 |


| horizon | model | n | disjoint_n | brier | crps | auc | rmse | coverage 80 | width 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | head_1_direct | 265 | 53 | 0.250758 | 0.011061 | 0.555844 | 0.020516 | 0.766038 | 0.049632 |
| 5 | head_21_direct | 265 | 53 | 0.256707 | 0.011381 | 0.444733 | 0.021280 | 0.796226 | 0.049969 |
| 5 | head_3_direct | 265 | 53 | 0.251245 | 0.011067 | 0.544237 | 0.020537 | 0.773585 | 0.049209 |
| 5 | head_5_direct | 265 | 53 | 0.251569 | 0.011074 | 0.537422 | 0.020597 | 0.777358 | 0.048927 |
| 5 | head_pooled_direct | 265 | 53 | 0.247334 | 0.010923 | 0.554891 | 0.020321 | 0.781132 | 0.048356 |
| 21 | head_1_direct | 217 | 11 | 0.264061 | 0.026221 | 0.567386 | 0.047926 | 0.705069 | 0.093923 |
| 21 | head_21_direct | 217 | 11 | 0.284584 | 0.026125 | 0.475971 | 0.047013 | 0.709677 | 0.091321 |
| 21 | head_3_direct | 217 | 11 | 0.259348 | 0.026238 | 0.585548 | 0.047951 | 0.691244 | 0.091320 |
| 21 | head_5_direct | 217 | 11 | 0.271106 | 0.027180 | 0.530975 | 0.049447 | 0.682028 | 0.087537 |
| 21 | head_pooled_direct | 217 | 11 | 0.259129 | 0.026068 | 0.566178 | 0.047331 | 0.695853 | 0.091521 |


These heads produce direct endpoint laws using their own earlier prequential horizon errors, with a fixed half-shrink of residual bias. This is a matched label-efficiency test, not an identity between direct and recursive laws. Recursive daily models separately evolve future variance/states. Daily labels mature sooner, but state persistence, overlapping multi-session labels, nonstationarity and the unchanged 53/11 disjoint target windows limit effective information. Earlier/later, all calendar phases and leave-month/most-favorable-episode deletions are retained. No resampling of simulation draws is counted as a larger market sample.

[Training populations by date](analysis/label-learning-populations.csv) · [Every head coefficient](models/coefficient-stability.csv.gz) · [Original-horizon sensitivity](analysis/original-stability.csv.gz) · [Outcome-defined extreme episodes](analysis/extreme-episode-sensitivity.csv.gz) · [Paired family bounds](analysis/paired-family-intervals.csv.gz)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
