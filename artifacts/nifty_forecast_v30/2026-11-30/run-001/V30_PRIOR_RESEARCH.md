# NIFTY V30 — Prior research and novelty

## Executive Summary

The new contribution is future-only attribution against exactly reconstructed strong risk parents. Options, decay, asymmetric shapes and joint OHLC methods were already studied; they are not new inventions here.

| id | question | novelty | parent | target |
|---|---|---|---|---|
| H1 | Completely future risk update | V17 suffix/V27 state substitution/V29 nowcast known; new C-only labels on exact strongest risk parents | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |
| H2 | Future variance term structure | V25 aggregation/V28 decay known; new future-band targets and exact parent conditioning | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |
| H3 | Shock propagation | V28 decay methods replay; genuinely different C-only target; no novel decay method claim | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |
| H4 | Implied-realized disagreement | V12 options/V27IV known; new C-only conditional physical calibration versus exactIV/Gaussian | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |
| H5 | Future downside/upside asymmetry | V24–26 geometry known; future-only semivariance target; no-leverage remains exposed control | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |
| H6 | Mean/direction-preserving conditional shape and direction-neutral risk | V24shape/signprojection known; new C-only tail weighting on protected parents with mean/sign constraints; mirroring itself replay | ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast | C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory |

V12 retains 466 authenticated daily option archives and 787,100 NIFTY records; historical bid/ask and quote timestamps were unavailable. V17 already forecast unknown suffixes, V24–26 tested law shape/sign constraints, V27 tested HF/GIFT persistent states, V28 tested decay, and V29 showed that a known price prefix can improve a fixed-window estimate without changing future increments. The complete sealed V29 archive was read and structurally inspected.

[Complete V29 inventory](audit/v29-complete-inventory.csv), [V29 conclusions](../../../nifty_forecast_v29/2026-11-30/run-001/V29_FINAL_RESEARCH_CONCLUSIONS.md), [V12 option quality](../../../nifty_forecast_v12/2026-11-24/run-001/V12_OPTIONS_DATA_AND_AVAILABILITY.md), [V27 path controls](../../../nifty_forecast_v27/2026-11-26/run-001/V27_HIGH_FREQUENCY_INFORMED_MARKET_PATHS.md). All negative predecessor findings remain intact.

[Research index](README.md).
