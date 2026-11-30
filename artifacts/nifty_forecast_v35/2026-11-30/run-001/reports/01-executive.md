# NIFTY V35 — Executive findings

V35 completed six registered primary hypotheses. **Zero qualify.** H1 expansion retains a small uncertain improvement; the other five lose to their strongest eligible controls. This preserves the useful risk references from earlier research without inventing a replacement.

The central result is a stronger benchmark. Directly deriving expansion probability from V34's HAR-scaled empirical range law gives Brier **0.152889976**, better than V34 base **0.158886471** and rich **0.156404561**. A small static spread adjustment reaches **0.151677538**. The new conditional model reaches **0.150405488**, a gain of **0.001272050** against the strongest registered control, below **0.002500000**. Its six-family adjusted conditional rank is **0.21**, and both long-block intervals cross zero. This demonstrates that beating historical frequency alone overstated the incremental value of the V34 classifiers; it does not establish that volatility causes all predictive information.

| hypothesis | candidate | parent | candidate_loss | parent_loss | gain | practical_threshold | adjusted_rank | classification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H1 | conditional | HAR_disp1.2 | 0.150405 | 0.151678 | 0.001272 | 0.002500 | 0.210000 | Small uncertain improvement |
| H2 | conditional | direction | 0.159318 | 0.151808 | -0.007510 | 0.002500 | 1.000000 | Failed primary hypothesis |
| H3 | conditional_shape | bridge_1.2 | 0.000947 | 0.000895 | -0.000052 | 0.000014 | 1.000000 | Failed primary hypothesis |
| H4 | conditional | HAR | 0.040307 | 0.040020 | -0.000287 | 0.001000 | 1.000000 | Failed primary hypothesis |
| H5 | derivatives | conditional | 0.063524 | 0.063419 | -0.000105 | 0.002500 | 1.000000 | Failed primary hypothesis |
| H6 | direction | neutral | 0.253877 | 0.250000 | -0.003877 | 0.002510 | 1.000000 | Failed primary hypothesis |

The development-nominated realized-range HAR extension improves direct future QV1 QLIKE from **0.219027895** to **0.206248549**, but its 21-session interval is **[-0.022561, 0.055959]**, its 42-session interval is **[-0.017752, 0.044518]**, and variance-distribution CRPS is slightly worse. One date, **2026-02-01**, contributes **152.56%** of the net gain; the minimum leave-one-date-out gain is **-0.006748**. All dates are retained. A secondary 199-world follow-up repeats seven-model development selection and yields a raw conditional rank of 0.005, conservative sevenfold 0.035; it began after inspecting secondary actual means and cannot supply primary qualification or repair the failed paired uncertainty checks.

Compression more often persists than predicts a breakout. In known compressed states, future expansion occurs in **9.46%** and contraction in **37.50%** of cases; already expanded states show **35.12%** expansion and **8.72%** contraction. The new fixed-budget timing allocation scores **0.040306715**, worse than HAR **0.040019820**. Conditional direction scores **0.253877500**, worse than neutral **0.250000000**. F&O magnitude scores **0.063524357**, worse than non-OI conditional **0.063419139**.

Static coherent variance-spread calibration is a separate exploratory lead: spread 0.8 preserves expected variance and endpoint law while reducing remaining-session arithmetic-range CRPS by **0.0000392471**; drawdown and low-price uncertainty still cross zero and no primary rank applies. The calibrated joint paths are not promoted.

The archive covers 466 authentic sessions, 32,914 interval cases, 3,456 primary confirmation forecasts on **216 dates**, and 864 remaining-session timing cases on those same dates. The current/next full-cash-session study is separate: 463 complete sessions generate 2,304 cases; its 08:55 current-session confirmation has 217 dates and each next-session clock has 215 target dates. All **45,020** predecessor records remain byte-identical. The V1–V35 register retains **62** findings, including **25** specific model/target records, **31** source-authored family records and the six V35 primary decisions, plus **74** negative/limitation records.

![Expansion comparison](../figures/expansion-benchmarks.png)

[primary-final.csv](../evidence/primary-final.csv) · [HAR-extension-paired.csv](../evidence/HAR-extension-paired.csv) · [HAR-date-influence.csv](../evidence/HAR-date-influence.csv) · [findings-register.csv](../knowledge/findings-register.csv) · [negative-findings-register.csv](../knowledge/negative-findings-register.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
