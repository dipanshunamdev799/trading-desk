# V28 — Transient And Persistent Risk

## Executive Summary

**Short-lived risk should not be propagated unchanged across a month, but correcting that mistake does not establish a new winner.** HF correction with rho.5 has monthly RV CRPS 0.022134, versus 0.027337 for V27's persistent HF starting-state substitution and 0.021846 for unmodified Gaussian EGARCH. A matched constant-multiplier arm scores 0.029922: changing only decay within the same multiplicative architecture gives a clean lifetime ablation.

![Monthly component comparison](figures/monthly-component-risk.png)

| horizon | model | n | rv_mae | rv_rmse | rv_crps | variance_qlike | expand25_brier | rv_cover80 | rv_width80 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | CONSTANT_multiplier_HF | 265 | 0.046019 | 0.058592 | 0.030763 | 0.350188 | 0.184882 | 0.747170 | 0.129646 |
| 5 | DELAYED_HF5_rho05 | 265 | 0.042769 | 0.053358 | 0.029212 | 0.379390 | 0.185192 | 0.750943 | 0.124733 |
| 5 | FIXED_first_session_HF | 265 | 0.039120 | 0.049283 | 0.026879 | 0.323801 | 0.168818 | 0.803774 | 0.124434 |
| 5 | Gaussian_EGARCH | 265 | 0.038528 | 0.049123 | 0.026916 | 0.362260 | 0.172050 | 0.800000 | 0.121489 |
| 5 | NO_LEVERAGE_exposed_ablation | 265 | 0.038096 | 0.048811 | 0.026881 | 0.361977 | 0.172368 | 0.800000 | 0.117268 |
| 5 | RANDOM_past_HF_rho05 | 265 | 0.041058 | 0.051888 | 0.028456 | 0.373565 | 0.182859 | 0.773585 | 0.128752 |
| 5 | Student6_EGARCH | 265 | 0.039131 | 0.050893 | 0.027730 | 0.419032 | 0.172771 | 0.845283 | 0.138982 |
| 5 | Student6_GJR | 265 | 0.040896 | 0.054505 | 0.029683 | 0.410870 | 0.180859 | 0.811321 | 0.121313 |
| 5 | TRANS_GIFT_rho05 | 265 | 0.039761 | 0.049736 | 0.026876 | 0.302179 | 0.163825 | 0.792453 | 0.128111 |
| 5 | TRANS_HF_past_AR | 265 | 0.039884 | 0.050183 | 0.027228 | 0.312739 | 0.168486 | 0.792453 | 0.124899 |
| 5 | TRANS_HF_rho05 | 265 | 0.039901 | 0.050183 | 0.027261 | 0.316047 | 0.169349 | 0.796226 | 0.124960 |
| 5 | TRANS_HF_rho08 | 265 | 0.042308 | 0.053006 | 0.028438 | 0.320879 | 0.173699 | 0.781132 | 0.126424 |
| 5 | V27_persistent_GIFT | 265 | 0.047912 | 0.063674 | 0.031971 | 0.352349 | 0.182239 | 0.720755 | 0.135052 |
| 5 | V27_persistent_HFHAR | 265 | 0.044934 | 0.057509 | 0.030194 | 0.338703 | 0.178062 | 0.750943 | 0.128509 |
| 5 | constant_persistent_state | 265 | 0.037969 | 0.049068 | 0.027008 | 0.359154 | 0.174094 | 0.754717 | 0.108095 |
| 5 | ordinary_GARCH | 265 | 0.044231 | 0.057294 | 0.030650 | 0.401336 | 0.177029 | 0.800000 | 0.128430 |
| 5 | raw_IV | 265 | 0.036611 | 0.047713 | 0.025825 | 0.292500 | 0.153733 | 0.830189 | 0.119148 |
| 21 | CONSTANT_multiplier_HF | 217 | 0.044919 | 0.055247 | 0.029922 | 0.253284 | 0.225552 | 0.640553 | 0.105186 |
| 21 | DELAYED_HF5_rho05 | 217 | 0.033002 | 0.041098 | 0.022123 | 0.172496 | 0.154872 | 0.778802 | 0.101607 |
| 21 | FIXED_first_session_HF | 217 | 0.032838 | 0.041225 | 0.021987 | 0.170184 | 0.153135 | 0.806452 | 0.101575 |
| 21 | Gaussian_EGARCH | 217 | 0.032533 | 0.041071 | 0.021846 | 0.170057 | 0.151577 | 0.806452 | 0.101345 |
| 21 | NO_LEVERAGE_exposed_ablation | 217 | 0.031337 | 0.039912 | 0.021745 | 0.171587 | 0.146048 | 0.677419 | 0.076341 |
| 21 | RANDOM_past_HF_rho05 | 217 | 0.033011 | 0.041365 | 0.021991 | 0.169322 | 0.150283 | 0.778802 | 0.102008 |
| 21 | Student6_EGARCH | 217 | 0.036720 | 0.045308 | 0.024021 | 0.209993 | 0.166967 | 0.829493 | 0.113209 |
| 21 | Student6_GJR | 217 | 0.037332 | 0.050129 | 0.028213 | 0.289476 | 0.195035 | 0.774194 | 0.086527 |
| 21 | TRANS_GIFT_rho05 | 217 | 0.033438 | 0.041893 | 0.022311 | 0.170536 | 0.153502 | 0.797235 | 0.102315 |
| 21 | TRANS_HF_past_AR | 217 | 0.033176 | 0.041410 | 0.022171 | 0.171142 | 0.154977 | 0.797235 | 0.101654 |
| 21 | TRANS_HF_rho05 | 217 | 0.033103 | 0.041364 | 0.022134 | 0.170702 | 0.154714 | 0.801843 | 0.101644 |
| 21 | TRANS_HF_rho08 | 217 | 0.034318 | 0.042191 | 0.022743 | 0.174581 | 0.160888 | 0.792627 | 0.101998 |
| 21 | V27_persistent_GIFT | 217 | 0.047853 | 0.062841 | 0.032458 | 0.274957 | 0.229646 | 0.635945 | 0.109575 |
| 21 | V27_persistent_HFHAR | 217 | 0.041385 | 0.050932 | 0.027337 | 0.220638 | 0.197776 | 0.718894 | 0.103349 |
| 21 | constant_persistent_state | 217 | 0.033509 | 0.044591 | 0.025453 | 0.190171 | 0.155591 | 0.479263 | 0.056823 |
| 21 | ordinary_GARCH | 217 | 0.039988 | 0.053125 | 0.029353 | 0.325172 | 0.221687 | 0.709677 | 0.103379 |
| 21 | raw_IV | 217 | 0.039704 | 0.050619 | 0.029345 | 0.316981 | 0.201135 | 0.520737 | 0.069197 |

The persistent Gaussian latent path evolves with unchanged centering/innovations. The temporary log-variance correction is clip(log(HFstate/Gstate),−1.5,1.5) times rho^k. It scales all daily OHLC increments monotonically, preserving excursion/innovation donors and equal weights. Rho.5/.8 are fixed; a separate sensitivity estimates rho from past regular-session variation and clips it to[0,.85]. First-session-only, delayed 5, randomized past correction, constant multiplier, constant persistent state, ordinary GARCH, Student/GJR, raw IV and the known no-leverage ablation are retained.

This is a parsimonious **conditional multiplicative component experiment**, not an estimated structural component-GARCH likelihood or state-space posterior. It distinguishes transient scaling from changing the initial persistent state or long-run parameter. No future realized HF measure is known or inserted. [Decay-only paired intervals](comparison/decay-only-ablation-intervals.csv), [strong-reference intervals](comparison/risk-path-intervals.csv), [original states and decay parameters](risk/origin-states.csv), [law definitions](risk/receipt.json).
