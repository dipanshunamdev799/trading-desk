# NIFTY V35 — Multi-factor contribution and memory

The bounded movement-only additions use the same volatility offset with technical compression, context, domestic leads, global factors, GIFT residuals, internals or one of five fixed seven-session memory schemes. The experiment does not reopen an unrestricted search over arbitrary interactions. Source removal and duplicate-feature invariance distinguish a useful block in a particular fitted model from unique new information.

| event | model | brier | n_dates |
| --- | --- | --- | --- |
| contraction | GIFT | 0.160655 | 216 |
| contraction | conditional | 0.159318 | 216 |
| contraction | domestic | 0.161077 | 216 |
| contraction | global | 0.160770 | 216 |
| contraction | internals | 0.160785 | 216 |
| contraction | memory_equal | 0.162564 | 216 |
| contraction | memory_exponential | 0.161796 | 216 |
| contraction | memory_linear | 0.162282 | 216 |
| contraction | memory_reliability | 0.162614 | 216 |
| contraction | memory_volnorm | 0.162577 | 216 |
| contraction | remove_compression | 0.158917 | 216 |
| contraction | remove_context | 0.161208 | 216 |
| contraction | technical | 0.160567 | 216 |
| contraction | volstate | 0.164306 | 216 |
| expansion | GIFT | 0.149426 | 216 |
| expansion | conditional | 0.150405 | 216 |
| expansion | domestic | 0.149521 | 216 |
| expansion | global | 0.149997 | 216 |
| expansion | internals | 0.149569 | 216 |
| expansion | memory_equal | 0.149887 | 216 |
| expansion | memory_exponential | 0.149433 | 216 |
| expansion | memory_linear | 0.150192 | 216 |
| expansion | memory_reliability | 0.149907 | 216 |
| expansion | memory_volnorm | 0.149829 | 216 |
| expansion | remove_compression | 0.154324 | 216 |
| expansion | remove_context | 0.149935 | 216 |
| expansion | technical | 0.149068 | 216 |
| expansion | volstate | 0.154547 | 216 |
| magnitude50 | GIFT | 0.063475 | 216 |
| magnitude50 | conditional | 0.063419 | 216 |
| magnitude50 | domestic | 0.063634 | 216 |
| magnitude50 | global | 0.063823 | 216 |
| magnitude50 | internals | 0.063629 | 216 |
| magnitude50 | memory_equal | 0.063474 | 216 |
| magnitude50 | memory_exponential | 0.063647 | 216 |
| magnitude50 | memory_linear | 0.063635 | 216 |
| magnitude50 | memory_reliability | 0.063457 | 216 |
| magnitude50 | memory_volnorm | 0.063433 | 216 |
| magnitude50 | remove_compression | 0.063680 | 216 |
| magnitude50 | remove_context | 0.063583 | 216 |
| magnitude50 | technical | 0.063512 | 216 |
| magnitude50 | volstate | 0.063918 | 216 |

For expansion, technical **0.149068**, GIFT **0.149426**, domestic **0.149521**, internals **0.149569**, global **0.149997**, and seven-session memory **0.149433–0.150192** are secondary point scores. The full conditional model is **0.150405**. Removing context gives **0.149935**, while removing compression gives **0.154324**. These differences support a bounded volatility-state role, not a reliable independent directional edge.

The best seven-session memory expansion score is exponential **0.149433**, while magnitude's best memory score is volatility-normalized **0.063433**; the non-memory conditional magnitude control is still better at **0.063419**. Memory contraction scores **0.161796–0.162614** lose to the stronger price/state calibration **0.151808**. Selecting the best memory per target after viewing outcomes is exploratory. No new memory primary rank applies.

Exact per-model/target date-block comparisons against the conditional model are saved. Native sectors retain 25-minute granularity; nonexistent 5/15-minute leads are not synthesized. Constituent breadth has original roster/availability restrictions. Global, commodity, currency and GIFT variables retain their source clocks; an unavailable current European or Indian market observation is not substituted with a future close.

[movement-source-summary.csv](../evidence/movement-source-summary.csv) · [movement-source-paired.csv](../evidence/movement-source-paired.csv) · [movement-source-ablations.csv.gz](../scores/movement-source-ablations.csv.gz) · [specifications.json](../secondary/specifications.json) · [checks.csv](../audit/checks.csv) · [source-lineage-notes.json](../source-lineage-notes.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
