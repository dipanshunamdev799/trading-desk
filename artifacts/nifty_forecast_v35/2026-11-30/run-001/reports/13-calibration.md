# NIFTY V35 — Target-specific range and variance calibration

Range calibration and variance calibration are different questions. The exact HAR path law covers nominal 80%/90% range intervals **85.3299%/93.2581%**, and variance intervals **89.5833%/96.1227%**. The direct HAR variance residual law instead covers **80.6134%/90.2199%**. A defect in one law/target cannot be transferred to another by analogy.

The limited marginal family transforms log spread by **0.8/1.0/1.2**, with and without preserving the arithmetic mean. Proper CRPS and both 80%/90% interval scores are saved alongside coverage and widths.

| target | factor | mean_preserved | crps | cover80 | cover90 | width90 | interval_score80 | interval_score90 | qlike |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| range | 0.800000 | False | 0.000934 | 0.758102 | 0.869502 | 0.004031 | 0.006328 | 0.008236 | — |
| range | 0.800000 | True | 0.000910 | 0.772280 | 0.874132 | 0.004214 | 0.006153 | 0.007976 | — |
| range | 1.000000 | False | 0.000929 | 0.853299 | 0.932581 | 0.005252 | 0.006163 | 0.007845 | — |
| range | 1.000000 | True | 0.000929 | 0.853299 | 0.932581 | 0.005252 | 0.006163 | 0.007845 | — |
| range | 1.200000 | False | 0.000942 | 0.909722 | 0.966725 | 0.006617 | 0.006366 | 0.008169 | — |
| range | 1.200000 | True | 0.000969 | 0.899016 | 0.958912 | 0.006258 | 0.006383 | 0.008115 | — |
| variance | 0.800000 | False | 2.81616e-06 | 0.822049 | 0.912905 | 0.000014 | 0.000019 | 0.000027 | 0.248981 |
| variance | 0.800000 | True | 2.67463e-06 | 0.844039 | 0.928530 | 0.000015 | 0.000019 | 0.000027 | 0.219560 |
| variance | 1.000000 | False | 2.8383e-06 | 0.895833 | 0.961227 | 0.000019 | 0.000020 | 0.000029 | 0.219560 |
| variance | 1.000000 | True | 2.8383e-06 | 0.895833 | 0.961227 | 0.000019 | 0.000020 | 0.000029 | 0.219560 |
| variance | 1.200000 | False | 2.92443e-06 | 0.946181 | 0.977141 | 0.000025 | 0.000022 | 0.000032 | 0.223429 |
| variance | 1.200000 | True | 3.0867e-06 | 0.911458 | 0.965567 | 0.000022 | 0.000021 | 0.000031 | 0.219560 |

Mean-preserving variance spread 0.8 lowers marginal CRPS from **2.83830e−6** to **2.67463e−6**, coverage to **84.4039%/92.8530%**, and keeps QLIKE **0.219560134** because the mean is unchanged. Without mean preservation it has QLIKE **0.248981**, showing why sharper intervals alone are insufficient. Mean-preserving range spread 0.8 lowers marginal CRPS from **0.000929189** to **0.000909948**, but covers only **77.2280%/87.4132%**, below nominal coverage. Broadening range spread to 1.2 worsens the proper score.

A secondary coherent QV-spread construction maps the desired variance distribution back into endpoint-fixed cash paths. On remaining-only cases, spread 0.8 reduces arithmetic-range CRPS by **0.0000392471**, with positive 21/42-session lower bounds **0.0000125470/0.0000082837**. True-upward/high CRPS improves **0.0000091843**. Drawdown and low-price intervals still cross zero, expected QV and QLIKE are unchanged, and this late coherent diagnostic has no registered primary qualification. It is a useful path-calibration lead, not proof of new risk information or an improved whole joint law.

![Calibration by target](../figures/calibration-by-target.png)

[static-calibration.csv.gz](../scores/static-calibration.csv.gz) · [static-calibration-recipes.json](../laws/static-calibration-recipes.json) · [timing-joint-summary.csv](../evidence/timing-joint-summary.csv) · [timing-joint-paired.csv](../evidence/timing-joint-paired.csv) · [timing-receipt.json](../laws/timing-receipt.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
