# NIFTY V33 — Daily source and feature database

466 official sessions support a larger daily research population than the protected weekly/monthly origin sets.

Frozen observations:2025-01-01–2026-11-17. There are 465 in-scope close-to-close/opening-gap outcomes and 466 open-to-close/risk labels. An in-scope previous close is required; no 2024 close or warm-up enters.

The main database has 6,524 clock rows and 294 columns, including identifiers and labels. Only explicitly whitelisted feature heads enter fitting. Long indicators remain missing until their own 5/9/10/20/21/50/100/200 post 2025 observations exist. A missing 200 day indicator does not discard an otherwise eligible daily forecast.

| clock | source_sessions | reference_eligible | gift_observed | iv_observed | breadth_observed | ema200_observed | technical_head_complete | daily_evaluated | daily_confirmatory | gap_evaluated | gap_confirmatory | logrange_evaluated | logrange_confirmatory | logrv_evaluated | logrv_confirmatory | regular_evaluated | regular_confirmatory | remaining_evaluated | remaining_confirmatory | suffix_logrv_evaluated | suffix_logrv_confirmatory |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| previous_1700 | 466 | 465 | 395 | 402 | 401 | 265 | 415 | 424 | 217 | 424.000000 | 217.000000 | 425 | 217 | 425.000000 | 217.000000 | 425.000000 | 217.000000 | — | — | — | — |
| previous_1815 | 466 | 465 | 391 | 402 | 401 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0700 | 466 | 465 | 390 | 402 | 401 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0830 | 466 | 465 | 388 | 402 | 401 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0845 | 466 | 465 | 389 | 402 | 401 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0855 | 466 | 465 | 389 | 402 | 402 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0910 | 466 | 465 | 388 | 402 | 402 | 265 | 415 | 425 | 217 | 425.000000 | 217.000000 | 426 | 217 | 426.000000 | 217.000000 | 426.000000 | 217.000000 | — | — | — | — |
| 0925 | 466 | 460 | 389 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1005 | 466 | 460 | 390 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1020 | 466 | 460 | 391 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1130 | 466 | 460 | 392 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1230 | 466 | 460 | 393 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1400 | 466 | 460 | 394 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |
| 1500 | 466 | 460 | 390 | 402 | 402 | 265 | 415 | 420 | 216 | — | — | 421 | 216 | — | — | — | — | 420.000000 | 216.000000 | 420.000000 | 216.000000 |

Forty matured labels are the registered training minimum; the maximum window is 252. At 08:55,425 gap/full-daily origins and 426 regular/risk origins are scored, including 208/209 development and 217 confirmation dates. Previous 17:00 has 424/425 because the just-finished label is not mature until 18:00. Intraday has 420 full-daily/remaining scored origins and 216 confirmation dates;461 of 466 sessions have a strict complete regular 375 bar grid, and 460 also have a previous close. Nonstandard or incomplete prefixes are unavailable, not interpolated. Five-minute risk labels from V27 retain its flagged carried-minute measurement convention; strict-grid sensitivity is separate.

The daily 2026 count 217 happens to equal the old monthly count; the date populations differ. [Exact set comparison](database/daily-vs-protected-populations.csv). Training, warm-up, missing-feature and scored populations are separate. Non-overlap counts equal daily cases, while autocorrelation ESS does not establish independence.

Additional authentic coverage:52 foreign daily series in 3 regional primary-market composites;21,999 dated constituent rows across 22 weight snapshots and 438 weighted sessions. These extra coverage checks remain secondary.

[Main panel](database/panel.csv.gz) · [all targets](database/targets.csv) · [feature definitions](database/feature-definitions.csv) · [source hashes](source-lineage.csv) · [minute coverage](database/minute-coverage.csv) · [weighted breadth](database/dated-weighted-breadth.csv) · [full international panel](database/global-all-series.csv.gz).

[Daily dependence diagnostics](evaluation/nonoverlap-and-ESS.csv) show why 217 nonoverlappingdates are not 217 independent risk observations:08:55 RV5 outcome ESS is 39.46 and logrange 20.62;15:00 remaining-return ESS is 43.48 on 216 dates. ESS is a diagnostic, not a guarantee.

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
