# NIFTY V34 — Statistical falsification and reproducibility checks

No new primary cell survives practical, strong-control, uncertainty, calibration and corrected-null requirements.

The primary maximum covers 13 new heads across 16 clock/horizon cells and 2 functionals: **416 tests**. 99 null worlds refit all monthly parent models, target-dependent HAR lags, prequential parent-error offsets, nested penalties, group development ranking and the selected combinations. Date blocks alternate 21/42 sessions with seeded randomized starting rotations. Whole date vectors share a mapping within development/confirmation and support-pattern strata; tiny special/partial-support strata may remain unchanged. Actual raw market covariates, feature construction, availability contracts and protected parents are conditional upstream inputs, not freshly generated null-market acquisitions.

This is dependence-preserving conditional falsification. The exchangeability assumptions are approximate for a nonstationary market; the rank is not a prospective probability that a trading claim is true. Every actual source and score gate is separately required. The daily gap/RTH generator preserves a past-estimated actual-gap-dependent RTH mean, shuffles its residual in rotated date blocks and refits A7/A4. Actual gap appears only in that conditional generator, never in premarket forecast inputs.

The two conditional generators do not define one raw-market joint distribution. Before computing any ranks, an additional conservative union-bound allocation assigned 0.025 to each family; reported adjusted rank is min (1,2 times within-family rank). Minimum attainable adjusted rank is 0.02. All 416 intraday adjusted ranks are 1.0. A7 daily within-family rank 0.05 becomes 0.10. Actual maximum normalized gain is 2.218446; null 5/50/95 percentiles are 1.684143/3.130866/9.996049. A gain is normalized by its own development-only practical threshold.

World 0 versus the scalar actual implementation differs in loss by at most **1.42e-13**. All 100 worlds' HAR states, prequential expected variances and permutation case mappings are materialized; independent parent-loss reconstruction is exact. V34 does not conceal that the first attempts needed routine implementation/receipt corrections: these are recorded in the audit directory, and all final hashes/recipes refer to the corrected implementation.

Scoring first averages within trading date. 1,000 circular date-block bootstrap draws are retained for 5/10/21/42 session lengths, with earlier/later, month/quarter and autocorrelation-based ESS diagnostics. Every new nested fit has at least 32 distinct inner-training dates, at least 6 validation dates and one whole-date embargo; fixed secondary logit/tree models have no hyperparameter search; fitting never uses same-date future outcomes. Source available times are checked across 126,287 source-clock rows. 128 random raw interval rebuilds match returns/extrema exactly and minute risk to 1.36e-20. Future-data poisoning and duplicate features leave checked predictions unchanged; independent CDF CRPS error is 4.44e-16.

| check | passed | detail |
| --- | --- | --- |
| frozen feature source | True | 2026-11-30T15:19:58.665710+00:00 |
| frozen target source | True | 32914 |
| no pre2025/postfreeze days | True | ['2025-01-01', '2026-11-17'] |
| case uniqueness | True | 32914 |
| strict future start | True | 0 |
| buffered quote guard | True | 60000000000 |
| label maturity after target | True | 0 |
| source timestamps | True | 126287 |
| return compounding | True | 3.148523108897905e-16 |
| no target beyond session close | True | 0 |
| fixed horizon duration | True | 0 |
| 128 independent raw target rebuilds | True | {'return_error': 0.0, 'risk_error': 1.3552527156068805e-20, 'range_error': 0.0} |
| future raw minute poisoning | True | 0.0 |
| future training input/label poisoning | True | 0 |
| duplicate feature invariance | True | 0.0 |
| corrected inner training minimum | True | {'inner_dates': 32, 'validation_dates': 7} |
| independent CDF CRPS | True | 4.440892098500626e-16 |
| native publication buffers | True | 160362 |
| coarse index not five-minute lead | True | 64536 |
| every actual law primary loss reconstruction | True | 1.5631940186722204e-13 |

[All world gains](nulls/intraday-world-gains.csv.gz) · [Maximum statistics](nulls/intraday-maximum.csv) · [Ranks](nulls/intraday-pvalues.csv) · [Block uncertainty](evidence/block-uncertainty.csv) · [Month/quarter and cohorts](evidence/periods.csv.gz) · [Null parent receipts](audit/null-parent-states.csv) · [Development corrections](audit/development-notes.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
