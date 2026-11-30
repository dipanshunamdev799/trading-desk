# NIFTY V29 — forecast clocks, revisions and reliability

**V29 finds useful same-session risk updating, but no dependable new weekly/monthly directional edge. No model is promoted.** The 12:30 weekly sign update reduces matched Brier from 0.238756 to 0.231289, yet its 21-session block gain interval [−0.006475,+0.021620] includes zero and the valid later-clock native V23 reference is stronger at 0.219187. Monthly clock updates worsen Brier from 0.250000 to 0.269992–0.281625. The 15:00 weekly risk bridge improves RV CRPS 0.026930→0.024103; versus the stronger raw-IV reference, the gain 0.001719 has a 21-session interval [−0.002147,+0.005721]. Monthly 15:00 RV CRPS 0.021846→0.021524 is a 0.000323 gain, below the registered 0.0005 practical threshold. The bridge leaves future-session increments unchanged, so its gains reflect observing today's component. Reliability/abstention does not establish a stable way to identify better forecasts.

1. [Executive report](V29_EXECUTIVE_REPORT.md)
2. [Prior research and novelty](V29_PRIOR_RESEARCH_AND_NOVELTY.md)
3. [Information clock](V29_INFORMATION_CLOCK.md)
4. [Gap, continuation and reversal](V29_GAP_CONTINUATION.md)
5. [Information lifetimes](V29_INFORMATION_LIFETIMES.md)
6. [Forecast revisions](V29_FORECAST_REVISIONS.md)
7. [Conditional reliability](V29_CONDITIONAL_RELIABILITY.md)
8. [Disagreement and pooling](V29_DISAGREEMENT.md)
9. [Selective forecasting](V29_SELECTIVE_FORECASTING.md)
10. [Horizon coherence](V29_HORIZON_COHERENCE.md)
11. [Nulls and falsification](V29_NULL_AND_FALSIFICATION.md)
12. [Complete model comparison](V29_COMPLETE_MODEL_COMPARISON.md)
13. [Final conclusions](V29_FINAL_RESEARCH_CONCLUSIONS.md)
14. [Next experiments](V29_NEXT_EXPERIMENTS.md)
15. [Operational status](V29_OPERATIONAL_STATUS.md)
16. [Forward ledger](V29_FORWARD_LEDGER.md)

## Reproducible evidence

- [Supplied mission](MISSION.md), [immutable eight-hypothesis registration](registration.json), [novelty](audit/novelty-matrix.csv).
- [Clock snapshots](database/clock-snapshots.csv.gz), [availability casebook](database/availability-casebook.csv.gz), [feature definitions](database/feature-definitions.csv), [source inventory](source-inventory.csv).
- [Endpoint forecasts/scores](endpoints/cases.csv.gz), [complete endpoint atoms/weights](endpoints/laws.npz), [fitted correction/pool states](endpoints/fitted-states.json), [revisions](revisions/cases.csv.gz).
- [Lifetimes](lifetimes/cases.csv.gz), [lifetime fitted states](lifetimes/fitted-states.json.gz), [opening comparisons](opening/continuation-cases.csv.gz), [fixed remaining horizons](remaining/cases.csv.gz), [B fitted states](remaining/fitted-states.json.gz).
- [Conditional error forecasts](reliability/cases.csv.gz), [fitted reliability states](reliability/fitted-states.json.gz), [selection decisions](selective/cases.csv.gz), [family disagreement](disagreement/family-probabilities.csv).
- [Common OHLC scenarios](risk/common-paths.npz), [path index](risk/path-index.csv), [RV atoms](risk/rv-laws.npz), [joint scores](risk/cases.csv.gz), [path hashes](risk/path-hashes.csv), [coherence](coherence/cases.csv.gz).
- [All leaderboards](comparison/leaderboard-index.csv), [21/42 paired intervals](comparison/endpoint-intervals.csv), [phases](comparison/endpoint-phases.csv), [conditional null/reselection ranks](validation/reselection-ranks.csv), [all fixed gates](validation/fixed-rule-verdicts.csv).
- [Independent numerics](verification/independent-numerics.json), [timing/future poison](verification/timing-and-invariance.json), [all fitted-state/coherence guards](verification/full-state-and-coherence.json), [parser defect and repair](verification/csv-parser-defect.json), [predecessor integrity](verification/predecessor-integrity.csv).
- [Read-only operations completion](operations/completion.json), [original issues/forward ledger](V29_FORWARD_LEDGER.md), [post-freeze boundary audit](audit/postfreeze-source-reference.json).
- [Code snapshot](code_snapshot/), [environment](environment-receipt.json), [completion/verification](completion.json), [SHA-256 manifest](manifest.json).

![Clock risk comparison](figures/clock-risk.png)

The figure holds the weekly 263/monthly 217 dates fixed across cash clocks. The frozen primary data remain 2025-01-01–2026-11-17. Separately preserved completed cash throughNov 27 is never added to fits. All history is exposed; no independent directional edge or promotion is claimed. Each writer rejects a sealed run. Reproduce in a separately versioned output directory rather than overwrite this record.

## Execution

Use `C:\Python3\python.exe -X utf8 -W ignore -m research.nifty_forecast_v29.<module>` with OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and PYTHONDONTWRITEBYTECODE=1. Order: protocol, data, endpoints; lifetimes, reliability, paths, remaining; nulls(clocks/reliability/pooling/risk), auxiliary_nulls(lifetime/opening); parser_audit; summarize; diagnostics; cohort_audit; figures; verify(numerics/sentinels/controls/integrity), additional_verify; verdicts; reports; seal. Operations is a separate read-only lane. The exact original parser failure/repair is retained; corrected runtime forces literal clock text.
