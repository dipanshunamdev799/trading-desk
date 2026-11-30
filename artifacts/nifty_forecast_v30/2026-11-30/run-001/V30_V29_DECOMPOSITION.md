# NIFTY V30 — V29 improvement decomposition

## Executive Summary

V29’s future-session increment forecasts did not improve: its prefix mechanism left them unchanged. In the declared ordered attribution, roughly 97.7% of the fixed-window weekly RV CRPS gain comes from adding the known return after adjusting time.

| model | n | rv_crps | range_crps | drawdown_crps |
|---|---|---|---|---|
| combined | 263 | 0.024194 | 0.006392 | 0.005324 |
| conditional_remaining | 263 | 0.024046 | 0.006560 | 0.005374 |
| future_update | 263 | 0.024197 | 0.006405 | 0.005337 |
| past_remaining | 263 | 0.024103 | 0.006584 | 0.005392 |
| prefix_geometry_time | 263 | 0.024101 | 0.006580 | 0.005392 |
| return_time | 263 | 0.024101 | 0.006539 | 0.005404 |
| time_only | 263 | 0.026862 | 0.006517 | 0.005552 |
| unchanged | 263 | 0.026930 | 0.006840 | 0.005739 |

![Known versus future information](figures/known-vs-future.png)

The unchanged A score is 0.0269301525. Time adjustment alone gives 0.0268616816, a gain of 0.0000684709. Adding the known return gives 0.0241005044, another 0.0027611772. Prefix high/low geometry changes RV CRPS by exactly zero. Replacing elapsed-time fraction with the past variance profile changes it by −0.0000029844, giving the V29 bridge score 0.0241034887. These increments telescope in this declared order; they are not a unique causal or Shapley attribution. The simple bounded past same-clock remainder-level correction scores about 0.024046; this is not a separately estimated high-frequency state equation. adding the learned future update gives about 0.024194, worsening that result.

Observed minute variance belongs to an additive HF-QV identity, not a directly subtractable component of squared close-to-close return. The latter has a **2×known-return×remaining-return cross term**. [Exact additive/cross-term checks](decomposition/additive-HF-and-CC-identity.csv), [all ordered attribution steps](comparison/A-attribution-steps.csv), [V29 common-path replay](verification/v29-bridge-replay.csv). Already observed barrier touches are resolved observations, excluded from future-success claims.

[Research index](README.md).
