# NIFTY V29 — Horizon coherence

## Executive Summary

V29’s shared Gaussian scenarios are mathematically coherent across horizons and clocks. Separately fitted endpoint parents and DesignB marginals are not asserted to form one joint law.

There are 1317 stored origin/clock scenario panels, each with 1024 common scenario IDs and 21 log-OHLC sessions. Endpoint/RV/range/drawdown/touch forecasts use the same panel. 28,320,768 OHLC candles satisfy their high/low bounds. Maximum variance-additivity discrepancy is 2.6 e-18; maximum change in the future-session increments is 5.55 e-17.

The fixed bridge uses today’s buffered mark and a prior 60-session median same-clock variance fraction. It splices known prefix high/low with a scaled Gaussian remainder and shifts later levels while keeping their increments unchanged. This is a transparent nowcast prototype, not an exact EGARCH posterior. A valid common law need not have increasing up-probability or monotone mean returns at every horizon.

## Distinct target designs

A targets the original close at i+h−1 from all clocks and also supplies a separate remaining-current-session law. B’s h full future sessions are i+1…i+h: close(i)→close(i+h). A second B law forecasts clockmark→close(i+h), which includes the rest of today plus those h full sessions. The future close(i) reference is explicitly unknown at the intraday forecast time. Previous 17:00 has authentic original 5/21 replays only; no missing 1/2/3/10/15 snapshots are manufactured.

[Common-scenario marginals](coherence/cases.csv.gz), [remaining-today scores](coherence/remaining-session-cases.csv), [fixed-remaining results](comparison/fixed-remaining-horizon-metrics.csv), [precise B convention](remaining/definition.json), [all B fitted states](remaining/fitted-states.json.gz), [joint path support](risk/common-paths.npz), [reconstruction](risk/receipt.json). B’s separately fitted Gaussian marginals and V23 sign-projected endpoint laws must not be fused into a claimed coherent joint path.

[Research index](README.md).
