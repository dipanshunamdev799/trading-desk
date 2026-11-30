# NIFTY V32 — Scenario convergence and refitting sensitivity

## Executive Summary

All primary origins are scored on nested 512/1024/2048/4096/8192 panels with fitted calibration parameters initially fixed.

The first 1024 full paths match V31 exactly. More scenarios improve numerical integration and do not enlarge the market sample.

![Convergence](figures/convergence.png)

[All score/gain/cohort resolution comparisons](comparison/convergence-gains.csv), [scores and effective counts](comparison/convergence-scores.csv), [separate8192 parameter-refit sensitivity](verification/refitting-resolution.csv.gz), [six-origin independent4096-stream diagnostics](verification/independent-streams.csv). Acceptance requires 8192 aggregate/later gains to remain positive and the aggregate gain drift to be below 0.00025. Ordering changes and small effects comparable with integration noise remain limitations. Independent streams share the same historical model fit; they are not independent market observations.

[Research index](README.md).
