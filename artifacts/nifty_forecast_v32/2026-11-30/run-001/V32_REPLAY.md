# NIFTY V32 — Exact protected-parent replay

## Executive Summary

Protected C laws and V31 mean-restored/H1 controls are reconstructed from underlying scenarios and weights, rather than reference numbers.

| parent | clock | horizon | n | greedy_disjoint |
|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | 5 | 263 | 53 |
| Gaussian_EGARCH | 1500 | 21 | 217 | 11 |
| raw_IV | 1500 | 5 | 263 | 53 |
| raw_IV | 1500 | 21 | 217 | 11 |
| raw_IV | 1815 | 5 | 265 | 53 |
| raw_IV | 1815 | 21 | 217 | 11 |
| refreshed_Gaussian | 1815 | 5 | 265 | 53 |
| refreshed_Gaussian | 1815 | 21 | 217 | 11 |

[All replay score differences](replay/score-checks.csv), [source population dates](database/populations.csv), [source snapshots](database/snapshots.csv.gz). All 265 high-resolution origins have exact first 1024 full-OHLC paths versus V31;8192 panels extend the same protected process and donor/innovation construction. Gaussian 15:00, rawIV15:00/18:15 and ordinarily refreshed Gaussian 18:15 remain distinct. No completed return is supplied to 15:00. Retrospective snapshots and conservative completion assumptions are not genuine archived forecast-time vendor receipts.

[Research index](README.md).
