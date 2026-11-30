# NIFTY V30 — Volatility term structure

## Executive Summary

The joint scenarios provide coherent risk distributions for each future band, but the learned term tilt does not establish a dependable advantage.

Bands are sessions 1, 2, 3, 4–5, 6–10, 11–15 and 16–21. Each retains expected/median annualized variance, CRPS, uncertainty interval, expansion/contraction/extreme probabilities and its contribution to total variance. Expectations add exactly; medians need not. Chronological state thresholds use earlier matured forecast histories to label front-loaded, delayed, persistent elevated, uniform or rapid-normalization structures, with an insufficient-history category. These describe model beliefs, not evidence that the realized state was predicted correctly.

![Term structure](figures/term-structure.png)

The flat and historical-profile controls hold the parent’s total 21-session expected variance budget fixed and preserve its primary sign masses, isolating time allocation. Historical profiles use only matured 2025+ returns and a minimum 40 cases. [All band scores](comparison/term-bands.csv), [state definitions and thresholds](comparison/term-structure-states.csv), [fixed-budget controls](scores/term-controls-C.csv.gz), [control band QLIKE](scores/term-controls-bands.csv), [target-specific intervals](comparison/target-specific-intervals.csv).

[Research index](README.md).
