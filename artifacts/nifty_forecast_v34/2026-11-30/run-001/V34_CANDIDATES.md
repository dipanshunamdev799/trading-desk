# NIFTY V34 — Candidate specifications and all five evidence classes

No candidate is promoted; there is no operational V34 replacement.

| target | classification | cells |
| --- | --- | --- |
| return | Failed hypothesis | 192 |
| return | Small uncertain improvement | 16 |
| risk | Failed hypothesis | 200 |
| risk | Small uncertain improvement | 8 |

The daily A7 candidate also fails: it trails A6, does not clear the 0.0025Brier threshold versus A4 and has adjusted conditional rank 0.10. Its historical CRPS improvement is not allowed to erase failed directional/parent gates.

**Strong retrospective evidence:** the protected opening relationship and the exact daily decomposition are repeated facts on exposed history. No *new primary model* earns this class. **Promising retrospective evidence:** secondary future-range expansion/contraction and HAR-scale mechanisms deserve a separately frozen prospective test, but none is a qualified primary replacement. **Small uncertain improvement:**24 intraday primary cells (16 return, 8 risk) and a small secondary OI-touch increment. **Failed hypothesis:**392 primary cells (192 return, 200 risk), plus A7 as a new daily replacement. **Data availability limitation:** original intraday option-chain/Greeks/dealer-flow hypotheses, genuine current 5/15 minute native BANK/ITleadership where only 25 minute bars exist, missing current Sensex/metal/mid/small index bars and European intraday opening bars. These limitations do not block the entire completed V34 study.

Each candidate's exact inputs and penalties remain frozen in candidate-registration.json. The practical direction threshold is max (0.0025,1% development-parentBrier); risk is max (0.01,2% development-HARQLIKE). New return CRPS must improve by max (0.00001,2% development-parentCRPS), with daily 0.00005 minimum. Calibration coverage-error increase at 80/90% must be≤0.02 and 90% width ratio≤1.25. Need positive later gain, at least 60% positive quarters, positive 21 and 42 block lower bounds, appropriate corrected rank and every relevant strong-control success. No result is qualified merely for a positive mean, high sign accuracy or a tiny unadjusted p-value.

| target | clock | horizon | model | strongest_control | gain | practical_threshold | low21 | low42 | adjusted_p | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| risk | 1230 | 60 | context | control | 0.012381 | 0.010000 | -0.000307 | -0.001192 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 30 | context | control | 0.010301 | 0.010000 | -0.000683 | -0.000743 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 60 | derivatives | derivatives_past_random | 0.002883 | 0.010000 | -0.004737 | -0.003604 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 30 | derivatives | derivatives_past_random | 0.002372 | 0.010000 | -0.007512 | -0.006783 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 30 | combination | risk_remove_structure | 0.002064 | 0.010000 | -0.009534 | -0.009226 | 1.000000 | Small uncertain improvement |
| return | 1400 | 60 | domestic | history | 0.001945 | 0.002595 | -0.009301 | -0.008891 | 1.000000 | Small uncertain improvement |
| return | 0925 | 15 | surprise | neutral | 0.001536 | 0.002528 | -0.002631 | -0.002779 | 1.000000 | Small uncertain improvement |
| risk | 1230 | 60 | combination | risk_remove_memory_volnorm | 0.001509 | 0.010000 | -0.002887 | -0.003034 | 1.000000 | Small uncertain improvement |
| return | 0925 | 15 | derivatives | neutral | 0.001317 | 0.002528 | -0.002532 | -0.002976 | 1.000000 | Small uncertain improvement |
| return | 0925 | 0 | combination | neutral | 0.001146 | 0.002513 | -0.007443 | -0.008452 | 1.000000 | Small uncertain improvement |
| return | 0925 | 30 | MTF | gap_conditional | 0.001079 | 0.002576 | -0.005154 | -0.005042 | 1.000000 | Small uncertain improvement |
| return | 0925 | 15 | context | neutral | 0.000870 | 0.002528 | -0.002592 | -0.002894 | 1.000000 | Small uncertain improvement |
| return | 0925 | 15 | memory_volnorm | memory_window1 | 0.000849 | 0.002528 | -0.001808 | -0.001566 | 1.000000 | Small uncertain improvement |
| return | 0925 | 15 | combination | neutral | 0.000697 | 0.002528 | -0.005632 | -0.006681 | 1.000000 | Small uncertain improvement |
| return | 0925 | 30 | surprise | gap_conditional | 0.000677 | 0.002576 | -0.006737 | -0.007201 | 1.000000 | Small uncertain improvement |

[Machine-readable decision](candidate.json) · [Exact frozen specifications](candidate-registration.json) · [Every failed cell](evidence/primary-and-secondary-cells.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
