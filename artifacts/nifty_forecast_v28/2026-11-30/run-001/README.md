# NIFTY V28 — executed cross-asset and component-risk research

**No tested cross-asset mechanism establishes a new protected weekly/monthly direction or return-distribution winner.** Decaying temporary risk reduces the damage of a persistent HF-state substitution, but monthly RV CRPS 0.022134 still trails unchanged Gaussian EGARCH0.021846. All history remains research-exposed; no model is promoted.

[Final conclusions](V28_FINAL_RESEARCH_CONCLUSIONS.md) · [Complete comparison across 10 leaderboards](V28_COMPLETE_MODEL_COMPARISON.md) · [Validation](V28_VALIDATION_AND_FALSIFICATION.md) · [Current operations](V28_OPERATIONAL_STATUS.md)

The 12 hypotheses and fixed verdict criteria were registered before new feature construction, fitting and scoring. The partial November 26 source harvest is preserved and referenced; this November 30 run contains newly executed experiments. The historical freeze stays November 17, with later completed observations kept separately.

1. [V28 — Reproduction And Prior Research Audit](V28_REPRODUCTION_AND_PRIOR_RESEARCH_AUDIT.md)
2. [V28 — Cross Asset Economic Database](V28_CROSS_ASSET_ECONOMIC_DATABASE.md)
3. [V28 — Economic Shock And Expectation Database](V28_ECONOMIC_SHOCK_AND_EXPECTATION_DATABASE.md)
4. [V28 — India Specific Economic Transmission](V28_INDIA_SPECIFIC_ECONOMIC_TRANSMISSION.md)
5. [V28 — Cross Asset Expectation Repricing](V28_CROSS_ASSET_EXPECTATION_REPRICING.md)
6. [V28 — Economic Event Information Diffusion](V28_ECONOMIC_EVENT_INFORMATION_DIFFUSION.md)
7. [V28 — Constituent Economic Exposures](V28_CONSTITUENT_ECONOMIC_EXPOSURES.md)
8. [V28 — Transient And Persistent Risk](V28_TRANSIENT_AND_PERSISTENT_RISK.md)
9. [V28 — Volatility Information Lifetimes](V28_VOLATILITY_INFORMATION_LIFETIMES.md)
10. [V28 — Cross Asset Nifty Forecasting](V28_CROSS_ASSET_NIFTY_FORECASTING.md)
11. [V28 — Cross Asset And Component Risk Paths](V28_CROSS_ASSET_AND_COMPONENT_RISK_PATHS.md)
12. [V28 — Validation And Falsification](V28_VALIDATION_AND_FALSIFICATION.md)
13. [V28 — Operational Status](V28_OPERATIONAL_STATUS.md)
14. [V28 — Forward Research Ledger](V28_FORWARD_RESEARCH_LEDGER.md)
15. [V28 — Complete Model Comparison](V28_COMPLETE_MODEL_COMPARISON.md)
16. [V28 — Final Research Conclusions](V28_FINAL_RESEARCH_CONCLUSIONS.md)
17. [V28 — Next Experiments](V28_NEXT_EXPERIMENTS.md)

![Monthly component-risk comparison](figures/monthly-component-risk.png)

## Reproducible evidence

- [Protocol and fixed verdict rule](registration.json), [supplied mission](MISSION.md), [source/feature definitions](database/feature-definitions.csv), [as-of source joins](database/availability-casebook.csv.gz).
- [Preserved raw harvest](../../2026-11-26/run-001/database/acquisition-receipt.json), [all 98 source inventory entries](../../2026-11-26/run-001/database/source-inventory.csv), [30 primary series](database/primary-source-inventory.csv).
- [Complete endpoint casebook](endpoints/cases.csv.gz), [parent atoms/weights](endpoints/parent-laws.npz), [law reconstruction](endpoints/law-definition.json), [sign fitted states](endpoints/fitted-states.json), [location fitted states and exact-shift replay](endpoints/location-fitted-states.json).
- [Magnitude laws](magnitude/law-definition.json), [component risk laws](risk/rv-laws.npz), [full path recipes/hashes](risk/path-hashes.csv), [risk origin/decay states](risk/origin-states.csv).
- [Economic refit/reselection worlds](validation/economic-refit-nulls.csv), [conditional transient-state nulls](validation/risk-state-nulls.csv), [selection ranks](validation/reselection-ranks.csv), [fixed-rule verdicts](validation/fixed-rule-endpoint-verdicts.csv).
- [Cohorts/phases/month/block intervals](comparison/endpoint-intervals.csv), [risk intervals](comparison/risk-path-intervals.csv), [training-episode deletions](validation/training-episode-deletion-cases.csv.gz), [calibration bins](comparison/calibration-bins.csv).
- [Economic-event responses](events/response-cases.csv), [event fitted laws](events/fitted-states.json), [dated constituent active forecasts](constituents/date-cases.csv), [sector transmission](comparison/raw-and-sector-transmission.csv).
- [Independent checks of 20,244 law-score rows](verification/independent-numerics.json), [28 operational checks including the sealed V27 record](operations/verification.json), [predecessor integrity](verification/predecessor-integrity.csv).
- [Seven fresh completed cash sessions through November 27](post_freeze/receipt.json), excluded from all historical training/evaluation.
- [Source snapshot](code_snapshot/), [environment](environment-receipt.json), [final verification](verification-receipt.json), [SHA-256 manifest](manifest.json).

The matched historical populations remain 265 weekly(173 earlier/92 later) and 217 monthly(141/76), with 53/11 non-overlapping outcome windows. Event, constituent and lifetime analyses have separate denominators. There are no pre 2025 fitted states, targets beyondDecember 2026, trades, capital deployment, new scheduler or backdated issues. V1–V27 artifacts and the old V28 data harvest are unchanged.

## Execution

From the repository, use `C:\Python3\python.exe -X utf8 -W ignore -m research.nifty_forecast_v28.<module>`. The executed order is `study_20261130`, `database_20261130`, `endpoint_20261130`, `magnitude_20261130`, `mechanisms_20261130`, `risk_20261130`, `risk_20261130 lifetimes`, `risk_nulls_20261130`, `auxiliary_20261130`, `validate_20261130 summary`, `validate_20261130 independent`, `validate_20261130 extra`, `validate_20261130 auxiliary-intervals`, `validate_20261130 verdicts`, `archive_states_20261130`, `postfreeze_20261130`, `reports_20261130`, then `seal_20261130`. Operations has its own read-only source/receipt. Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and PYTHONDONTWRITEBYTECODE=1. Writers reject this sealed output; repeat in a separately versioned run rather than overwrite it.