# V26 — Directional Persistence Forecasting

## Executive Summary

V26 does not establish that directional persistence is generally easier to predict than endpoint direction. Several transition/risk events improve against an unconditional frequency point estimate, but many scale-free persistence targets fail their stronger controls, and rare-event Brier scores cannot be compared with balanced endpoint Brier. Monthly high efficiency occurs in 7.834% of original origins;persistent upward/downward movement in 2.765%/5.069%. These overlapping event counts are not independent episodes.

| horizon | event | n | event_rate | frequency | volatility | momentum | joint |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | concentrated | 265 | 0.803774 | 0.161187 | 0.162624 | 0.161772 | 0.167711 |
| 5 | contract 20 | 265 | 0.286792 | 0.210007 | 0.185330 | 0.206001 | 0.180752 |
| 5 | down_touch | 265 | 0.400000 | 0.247494 | 0.248749 | 0.251002 | 0.249184 |
| 5 | enter_high | 169 | 0.278107 | 0.219785 | 0.215902 | 0.223700 | 0.221168 |
| 5 | expand 25 | 265 | 0.328302 | 0.222188 | 0.191688 | 0.224497 | 0.193355 |
| 5 | expand 50 | 265 | 0.188679 | 0.154333 | 0.135939 | 0.155333 | 0.137242 |
| 5 | high_efficiency | 265 | 0.426415 | 0.252496 | 0.252978 | 0.258091 | 0.261255 |
| 5 | high_state | 265 | 0.381132 | 0.260595 | 0.246944 | 0.254428 | 0.246429 |
| 5 | low_efficiency | 265 | 0.196226 | 0.159124 | 0.160022 | 0.159402 | 0.161177 |
| 5 | persist_high | 96 | 0.385417 | 0.279781 | 0.272000 | 0.260233 | 0.262010 |
| 5 | persistent_down | 265 | 0.218868 | 0.174341 | 0.173539 | 0.175355 | 0.173523 |
| 5 | persistent_up | 265 | 0.207547 | 0.172975 | 0.173803 | 0.176540 | 0.173526 |
| 5 | recovery | 265 | 0.143396 | 0.123751 | 0.123018 | 0.123954 | 0.120037 |
| 5 | rough | 265 | 0.286792 | 0.206872 | 0.203917 | 0.208711 | 0.208147 |
| 5 | round_trip | 265 | 0.000000 | 0.000384 | 0.000516 | 0.000534 | 0.000710 |
| 5 | up_touch | 265 | 0.320755 | 0.224107 | 0.217940 | 0.226952 | 0.222299 |
| 21 | concentrated | 217 | 0.013825 | 0.015490 | 0.017730 | 0.016168 | 0.018081 |
| 21 | contract 20 | 217 | 0.235023 | 0.195317 | 0.171226 | 0.189729 | 0.173088 |
| 21 | down_touch | 217 | 0.414747 | 0.289711 | 0.304212 | 0.292037 | 0.296668 |
| 21 | enter_high | 151 | 0.284768 | 0.253723 | 0.249403 | 0.225024 | 0.227123 |
| 21 | expand 25 | 217 | 0.373272 | 0.277953 | 0.271157 | 0.258134 | 0.258996 |
| 21 | expand 50 | 217 | 0.253456 | 0.210218 | 0.204305 | 0.209521 | 0.208678 |
| 21 | high_efficiency | 217 | 0.078341 | 0.074705 | 0.074768 | 0.075041 | 0.075547 |
| 21 | high_state | 217 | 0.405530 | 0.312275 | 0.309400 | 0.285923 | 0.280909 |
| 21 | low_efficiency | 217 | 0.539171 | 0.257077 | 0.257970 | 0.261421 | 0.253811 |
| 21 | persist_high | 66 | 0.439394 | 0.358252 | 0.326275 | 0.365583 | 0.320992 |
| 21 | persistent_down | 217 | 0.050691 | 0.050172 | 0.049191 | 0.049172 | 0.049269 |
| 21 | persistent_up | 217 | 0.027650 | 0.027416 | 0.027113 | 0.027267 | 0.027437 |
| 21 | recovery | 217 | 0.235023 | 0.184888 | 0.185276 | 0.182486 | 0.187816 |
| 21 | rough | 217 | 0.101382 | 0.094977 | 0.090133 | 0.095871 | 0.088550 |
| 21 | round_trip | 217 | 0.000000 | 0.000556 | 0.000609 | 0.000597 | 0.000668 |
| 21 | up_touch | 217 | 0.184332 | 0.150791 | 0.145531 | 0.126360 | 0.130168 |


Thresholds were fixed before evaluation: efficiency>=0.5 or<=0.2;persistent up/down additionally require the corresponding terminal sign;roughness requires at least 65% sign changes;concentration means largest daily variance share>=0.5 or top-two>=0.7;round trip requires normalized range>=2 and efficiency<=0.2. There are **zero observed round-trip events** under the registered definition in both original panels. Its small numerical Brier is therefore not evidence of event discrimination, and the threshold was not loosened retrospectively to find successes. The same concentration cutoff also has very different weekly/monthly base rates,80.377% versus 1.382%, so absolute scores across horizons are not comparable evidence of skill.

Marginal models use historical frequency, volatility-only, momentum and joint state families with the same fixed regularization, half-shrinkage and probability bounds. High-state entry/persistence have explicit eligible-risk-set counts. These marginal Bernoulli laws are not silently combined into a coherent OHLC law. The path generators' event probabilities are separate projections from their actual shared supports/weights.

The original recovery category is an any-window dip followed by a nonnegative endpoint. A separately registered late completeness control tests an explicitly initial move: first one session weekly or first five monthly crosses half the origin horizon-risk scale, followed by recovery/reversal at the endpoint. Its 4,820 forecasts preserve the initial qualifier without relabeling the earlier category. It is outside the frozenH10 selector. Daily closing occupation and censored closing recovery duration remain proxies for those specific observations; the minute companion separately measures observed quote-close occupation.

[Marginal event scores](analysis/event-summary.csv) · [Increment beyond volatility](analysis/event-volatility-incremental-intervals.csv.gz) · [Risk-set counts](analysis/eligible-high-regime-events.csv) · [Initial recovery definitions](initial-recovery/registration-amendment.json) · [Initial recovery cases](initial-recovery/cases.csv.gz)


All market observations used for historical fitting are from 2025–17 November 2026; additional completed observations belong to the separate operational lane. No pre 2025 fitted state,2027 target, backdated issue or broker order is introduced.
