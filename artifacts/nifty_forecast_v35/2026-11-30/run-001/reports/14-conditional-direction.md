# NIFTY V35 — Predicted movement states and direction

H6 asks whether a movement state predicted before the outcome improves direction. The gate is HAR predicted expansion probability above the same-cell development 75th percentile, frozen for 2026; development uses a shifted past-60 quantile. It never uses realized future expansion as an input. The candidate preserves the parent direction probability outside the gate. The full-population test includes those outside-gate cases and compares neutral, history, raw direction and the same fitted correction without gating.

| state | model | n_cases | n_dates | population_coverage | brier | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| all | neutral | 3456 | 216 | 1.000000 | 0.250000 | 0.504919 |
| all | HAR | 3456 | 216 | 1.000000 | 0.253299 | 0.491609 |
| all | direction | 3456 | 216 | 1.000000 | 0.253877 | 0.495081 |
| all | unconditional_direction | 3456 | 216 | 1.000000 | 0.253753 | 0.507234 |
| predicted_expansion_high | neutral | 789 | 132 | 0.228299 | 0.250000 | 0.481622 |
| predicted_expansion_high | HAR | 789 | 132 | 0.228299 | 0.255697 | 0.485425 |
| predicted_expansion_high | direction | 789 | 132 | 0.228299 | 0.258230 | 0.500634 |
| predicted_expansion_high | unconditional_direction | 789 | 132 | 0.228299 | 0.258230 | 0.500634 |
| seeded_random_matched_count | neutral | 789 | 210 | 0.228299 | 0.250000 | 0.531052 |
| seeded_random_matched_count | HAR | 789 | 210 | 0.228299 | 0.252194 | 0.500634 |
| seeded_random_matched_count | direction | 789 | 210 | 0.228299 | 0.252829 | 0.510773 |
| seeded_random_matched_count | unconditional_direction | 789 | 210 | 0.228299 | 0.252804 | 0.523447 |

Full-population gated Brier is **0.253877500**, versus neutral **0.25**, raw direction **0.253299368** and ungated **0.253752716**. The frozen practical threshold remains the stricter development value **0.002510462** even after adding neutral as a strong control. H6 gain is **−0.003877500**, with negative later gain, no positive quarter, adjusted rank 1 and negative 21/42-session upper bounds.

The predicted gate selects **789/3,456 cases (22.8299%)** on 132 dates. Within precisely those rows the candidate Brier is **0.258230**, versus neutral **0.25**; accuracy **50.0634%** is not a useful qualified advantage. A seeded random diagnostic matches the 789 row count within each clock/horizon but spans 210 dates, so it does not mimic serial dependence. A realized-expansion oracle selects 748 cases and is explicitly infeasible; its full diagnostic table is retained and it never enters fitting, primary selection or a feasible forecast claim.

[candidate-registration.json](../candidate-registration.json) · [primary-final.csv](../evidence/primary-final.csv) · [conditional-direction-states.csv](../evidence/conditional-direction-states.csv) · [state-diagnostic-definitions.json](../secondary/state-diagnostic-definitions.json) · [ungated-direction-reconstruction.csv](../audit/ungated-direction-reconstruction.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
