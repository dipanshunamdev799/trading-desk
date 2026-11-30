# V26 — Volatility Transition Intelligence

## Executive Summary

Gaussian-likelihood EGARCH is a favorable **historical risk candidate**, not a validated replacement. Its monthly volatility MAE is 0.032533 versus protected GJR 0.033179, and 25% expansion Brier 0.151577 versus protected Student-EGARCH 0.172872. However, the seven-arm family intervals include zero: expansion gain 0.021296 has 21/42-block intervals[−0.029872,+0.072464]/[−0.028329,+0.070921], and volatility-MAE gain 0.000646 has[−0.011310,+0.012603]/[−0.009856,+0.011149]. The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation, bootstrap or extra forecast row creates independent market evidence.

| horizon | model | rv_mae | rv_crps | variance_qlike | rv_cover 80 | rv_width 80 | expand25_brier | expand50_brier | contract20_brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | Gaussian_EGARCH | 0.038528 | 0.026916 | 0.362260 | 0.800000 | 0.121489 | 0.172050 | 0.130894 | 0.131786 |
| 5 | Student6_EGARCH | 0.039131 | 0.027730 | 0.419032 | 0.845283 | 0.138982 | 0.172771 | 0.130072 | 0.142916 |
| 5 | Student6_GJR | 0.040896 | 0.029683 | 0.410870 | 0.811321 | 0.121313 | 0.180859 | 0.128590 | 0.160941 |
| 5 | fixed75IV25 RMS_Student 6 | 0.037363 | 0.026506 | 0.308809 | 0.811321 | 0.118348 | 0.156331 | 0.116023 | 0.143176 |
| 5 | raw_IV_Student 6 | 0.036611 | 0.025825 | 0.292500 | 0.830189 | 0.119148 | 0.153733 | 0.116149 | 0.137928 |
| 21 | Gaussian_EGARCH | 0.032533 | 0.021846 | 0.170057 | 0.806452 | 0.101345 | 0.151577 | 0.134899 | 0.104417 |
| 21 | Student6_EGARCH | 0.036720 | 0.024021 | 0.209993 | 0.829493 | 0.113209 | 0.166967 | 0.135812 | 0.121379 |
| 21 | Student6_GJR | 0.037332 | 0.028213 | 0.289476 | 0.774194 | 0.086527 | 0.195035 | 0.156191 | 0.159855 |
| 21 | fixed75IV25 RMS_Student 6 | 0.040555 | 0.029939 | 0.301927 | 0.502304 | 0.068907 | 0.208161 | 0.175685 | 0.152828 |
| 21 | raw_IV_Student 6 | 0.039704 | 0.029345 | 0.316981 | 0.520737 | 0.069197 | 0.201135 | 0.158511 | 0.160924 |


Volatility levels, errors and widths are annualized decimal volatility:0.01 is one volatility percentage point. Endpoint/range scores use arithmetic-return units;normalized geometry is dimensionless. Gaussian EGARCH uses the same 20 chronological monthly training windows and parameter bounds as the Student control, with the correct Gaussian likelihood/filter E|Z|=sqrt(2/pi). All 20 fits succeeded. The Student 6 control retains its own 0.75 expected absolute innovation. Future simulation uses each fitted recurrence consistently; the Gaussian intercept adjustment compensates the frozen predecessor simulator's 0.75 convention without editing predecessor source. Common 1,024-scenario streams and full OHLC recipes preserve exact finite laws. Raw-IV and 75%IV/25%past-RMS variance-mixture simulations are separately identified from protected point/Bernoulli risk systems.

| horizon | model | rv_mae | rv_crps | variance_qlike | expand25_brier |
| --- | --- | --- | --- | --- | --- |
| 5 | GaussianFit_Student6 Noise | 0.037509 | 0.026667 | 0.372892 | 0.165611 |
| 5 | Gaussian_EGARCH | 0.038528 | 0.026916 | 0.362260 | 0.172050 |
| 5 | Student6_EGARCH | 0.039131 | 0.027730 | 0.419032 | 0.172771 |
| 5 | Student6_GJR | 0.040896 | 0.029683 | 0.410870 | 0.180859 |
| 5 | StudentFit_GaussianNoise | 0.040673 | 0.028530 | 0.410195 | 0.184920 |
| 5 | fixed75IV25 RMS_Student 6 | 0.037363 | 0.026506 | 0.308809 | 0.156331 |
| 5 | raw_IV_Student 6 | 0.036611 | 0.025825 | 0.292500 | 0.153733 |
| 21 | GaussianFit_Student6 Noise | 0.032178 | 0.022075 | 0.185369 | 0.157150 |
| 21 | Gaussian_EGARCH | 0.032533 | 0.021846 | 0.170057 | 0.151577 |
| 21 | Student6_EGARCH | 0.036720 | 0.024021 | 0.209993 | 0.166967 |
| 21 | Student6_GJR | 0.037332 | 0.028213 | 0.289476 | 0.195035 |
| 21 | StudentFit_GaussianNoise | 0.037366 | 0.024485 | 0.200834 | 0.169410 |
| 21 | fixed75IV25 RMS_Student 6 | 0.040555 | 0.029939 | 0.301927 | 0.208161 |
| 21 | raw_IV_Student 6 | 0.039704 | 0.029345 | 0.316981 | 0.201135 |


The 2×2 diagnostic shows that simply putting Gaussian shocks into the Student-fitted recurrence does not reproduce the Gaussian-fit improvement. Monthly Gaussian-fit/Student-noise has RVMAE 0.032178 and expansion Brier 0.157150; Student-fit/Gaussian-noise has 0.037366/0.169410, versus Student-native 0.036720/0.166967. The fitted likelihood/filter state accounts for more of this point difference, while the driver distribution still matters. Crossed arms intentionally retain their fitted-family recurrence centering and are explicitly mismatched-calibration diagnostics, not newly optimized production candidates or pure tail-only causal effects.

Canonical comparisons preserve exact archived V14 trailing RMS, its 210-origin matured risk-quantile pool,>= expansion and<= contraction boundaries, all-origin two-future-half high-volatility persistence, and low-initial-risk eligibility for high-state entry. V26's separate 252-path high-state quantile and initially-high-gated persistence are different targets; their tables are labeled separately. Canonical entry is missing outside the initial risk set, not a rewarded known-false outcome. A preflight mistakenly treated missing eligibility as a true boolean; the failed check and corrected diagnosis are retained without changing any forecast law or fit.

| model | event | n | event_rate | mean_probability | brier | log_loss |
| --- | --- | --- | --- | --- | --- | --- |
| Gaussian_EGARCH | expand 25 | 217 | 0.373272 | 0.355748 | 0.151577 | 0.458432 |
| Gaussian_EGARCH | expand 50 | 217 | 0.253456 | 0.213215 | 0.134899 | 0.415682 |
| Gaussian_EGARCH | contract 20 | 217 | 0.235023 | 0.227733 | 0.104417 | 0.327043 |
| Gaussian_EGARCH | high_state | 217 | 0.442396 | 0.491224 | 0.139852 | 0.412080 |
| Gaussian_EGARCH | enter_high | 150 | 0.266667 | 0.331562 | 0.171560 | 0.496070 |
| Gaussian_EGARCH | persist_high | 217 | 0.350230 | 0.344565 | 0.088896 | 0.300392 |
| Student6_EGARCH | expand 25 | 217 | 0.373272 | 0.371733 | 0.166967 | 0.521692 |
| Student6_EGARCH | expand 50 | 217 | 0.253456 | 0.227220 | 0.135812 | 0.439965 |
| Student6_EGARCH | contract 20 | 217 | 0.235023 | 0.227764 | 0.121379 | 0.365429 |
| Student6_EGARCH | high_state | 217 | 0.442396 | 0.510931 | 0.156407 | 0.461928 |
| Student6_EGARCH | enter_high | 150 | 0.266667 | 0.384225 | 0.179635 | 0.526923 |
| Student6_EGARCH | persist_high | 217 | 0.350230 | 0.320947 | 0.118587 | 0.371133 |
| Student6_GJR | expand 25 | 217 | 0.373272 | 0.245257 | 0.195035 | 0.588531 |
| Student6_GJR | expand 50 | 217 | 0.253456 | 0.134721 | 0.156191 | 0.487530 |
| Student6_GJR | contract 20 | 217 | 0.235023 | 0.372745 | 0.159855 | 0.449459 |
| Student6_GJR | high_state | 217 | 0.442396 | 0.350329 | 0.151347 | 0.466731 |
| Student6_GJR | enter_high | 150 | 0.266667 | 0.248066 | 0.164063 | 0.493292 |
| Student6_GJR | persist_high | 217 | 0.350230 | 0.169197 | 0.171277 | 0.477951 |
| fixed75IV25 RMS_Student 6 | expand 25 | 217 | 0.373272 | 0.216639 | 0.208161 | 0.696706 |
| fixed75IV25 RMS_Student 6 | expand 50 | 217 | 0.253456 | 0.081559 | 0.175685 | 0.651524 |
| fixed75IV25 RMS_Student 6 | contract 20 | 217 | 0.235023 | 0.205992 | 0.152828 | 0.459642 |
| fixed75IV25 RMS_Student 6 | high_state | 217 | 0.442396 | 0.410786 | 0.182091 | 0.593513 |
| fixed75IV25 RMS_Student 6 | enter_high | 150 | 0.266667 | 0.198704 | 0.208238 | 0.693066 |
| fixed75IV25 RMS_Student 6 | persist_high | 217 | 0.350230 | 0.277492 | 0.107762 | 0.413359 |
| raw_IV_Student 6 | expand 25 | 217 | 0.373272 | 0.252169 | 0.201135 | 0.720162 |
| raw_IV_Student 6 | expand 50 | 217 | 0.253456 | 0.109704 | 0.158511 | 0.614848 |
| raw_IV_Student 6 | contract 20 | 217 | 0.235023 | 0.232494 | 0.160924 | 0.487403 |
| raw_IV_Student 6 | high_state | 217 | 0.442396 | 0.413090 | 0.192485 | 0.600518 |
| raw_IV_Student 6 | enter_high | 150 | 0.266667 | 0.225254 | 0.215045 | 0.690321 |
| raw_IV_Student 6 | persist_high | 217 | 0.350230 | 0.273888 | 0.118483 | 0.414121 |


The four protected identities remain distinct: weekly offshore/domestic volatility MAE 0.036469;weekly fixed-IV/RV expansion Brier 0.152707;monthly GJR volatility MAE 0.033179;monthly Student-EGARCH expansion Brier 0.172872. Point volatility, transition probability, RV distributions and endpoint direction can rank the same model differently. Risk improvement does not imply directional improvement or a complete joint law for a point-only reference.

[Canonical event definitions and checks](transitions/canonical-receipt.json) · [Canonical scores](transitions/canonical-summary.csv) · [Canonical intervals](transitions/canonical-paired-intervals.csv.gz) · [Strong-reference intervals](transitions/strong-reference-intervals.csv.gz) · [Gaussian fits](transitions/gaussian-monthly-fits.json)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
