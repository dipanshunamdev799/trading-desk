# V28 — Constituent Economic Exposures

## Executive Summary

Authentic dated constituent weights and a common-market-conditioned economic exposure model produce **265 date-level comparisons and 13,151 positive-weight stock rows**. The aggregate active-return forecast is worse than a zero-active-return baseline: MSE **0.0000146668 versus 0.0000132696**. It beats the within-sector randomized assignments, but that weaker comparison is insufficient when the simple baseline wins.

| gain | lower | upper | se | n | block |
|---|---|---|---|---|---|
| -0.000001 | -0.000003 | 0.000000 | 0.000001 | 265 | 21 |
| -0.000001 | -0.000003 | 0.000000 | 0.000001 | 265 | 42 |

The 39 date-preserving within-sector permutation worlds have mean MSE 0.0000159775; rank fraction 0.025. This measures whether assigning the estimated exposures to the correct companies matters, not whether the aggregate forecast is useful. Every stock in the same macro episode shares common market risk.

Each stock target is its 5 session return minus its earlier-fitted beta times the same future index return. Conditioning removes the common market component in training and evaluation; this is an explicitly labeled **active-component target**, not a tradable full index/stock return law. Only earlier matured labels fit the new correction. At least 90%observed constituent weight is required; no fabricated importer/exporter revenue shares, duration or company funding exposure is assigned.

[Date-level cases](constituents/date-cases.csv), [dated weighted stock predictions](constituents/weighted-exposure-cases.csv.gz), [source and target definition](constituents/receipt.json), [raw/conditional sector forecasts](comparison/raw-and-sector-transmission.csv).
