# V24 — Coherent Path Probability Calibration

Complete OHLC paths can be reweighted coherently to the V23 endpoint sign probability. This improves the monthly endpoint CRPS point estimate of the Student-t/GJR bridge from about 0.024817 to 0.022693, while its range CRPS and volatility-expansion Brier become slightly worse. Endpoint improvement is not sufficient to promote the path law.

| model | n | brier | terminal crps | range crps | rv mae | expansion brier | drawdown crps | up touch brier | down touch brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| constant_vol_diffusion/half_v23_shape | 217 | 0.220635 | 0.023429 | 0.013697 | 0.033172 | 0.196136 | 0.013545 | 0.126852 | 0.290148 |
| constant_vol_diffusion/intercept | 217 | 0.223708 | 0.023129 | 0.013692 | 0.033175 | 0.196255 | 0.013509 | 0.121988 | 0.291789 |
| constant_vol_diffusion/unchanged | 217 | 0.251173 | 0.024745 | 0.013713 | 0.033179 | 0.196162 | 0.013828 | 0.131865 | 0.293410 |
| constant_vol_diffusion/v23_shape | 217 | 0.210496 | 0.022774 | 0.013683 | 0.033165 | 0.196115 | 0.013455 | 0.125767 | 0.290348 |
| india_independent_days/half_v23_shape | 217 | 0.219891 | 0.023441 | 0.013639 | 0.033251 | 0.192701 | 0.013598 | 0.129072 | 0.286223 |
| india_independent_days/intercept | 217 | 0.223708 | 0.023189 | 0.013626 | 0.033298 | 0.193060 | 0.013602 | 0.123985 | 0.288903 |
| india_independent_days/unchanged | 217 | 0.249839 | 0.024718 | 0.013646 | 0.033179 | 0.192124 | 0.013849 | 0.133822 | 0.289413 |
| india_independent_days/v23_shape | 217 | 0.210496 | 0.022830 | 0.013633 | 0.033323 | 0.193297 | 0.013544 | 0.128483 | 0.286828 |
| student_t_gjr_same_anchor/half_v23_shape | 217 | 0.223188 | 0.023458 | 0.013807 | 0.033337 | 0.186215 | 0.013747 | 0.121828 | 0.285035 |
| student_t_gjr_same_anchor/intercept | 217 | 0.223708 | 0.023044 | 0.013808 | 0.033503 | 0.187372 | 0.013620 | 0.116851 | 0.285918 |
| student_t_gjr_same_anchor/unchanged | 217 | 0.255351 | 0.024817 | 0.013800 | 0.033179 | 0.185017 | 0.014029 | 0.127675 | 0.289135 |
| student_t_gjr_same_anchor/v23_shape | 217 | 0.210496 | 0.022693 | 0.013817 | 0.033548 | 0.187498 | 0.013649 | 0.118650 | 0.284045 |

Three fixed generators are compared at the same protected risk anchor: independent Indian daily candles, a constant-volatility bridge and a Student-t/GJR bridge. Each retains1024 full ordered OHLC sequences per origin. Methods keep original weights, impose the causal-intercept sign, impose V23 shape sign, or move halfway from original to V23 sign. Every event, endpoint, range, RV, drawdown and passage statistic uses that same normalized path-weight vector.

All new arms are labelled09:10 IST. Their08:55 path ingredients are carried forward, and the native probability head enters only at 09:10. Paths are saved as float32, scored after exact conversion back to float64, and the maximum quantization error is recorded. This avoids reporting scores from an unretained hidden simulation.

First passage records the first cash session whose high/low crosses the fixed level; non-hits are censored at h+1. Intrabar high-before-low order is not invented. Joint1/3/5/10/15/21 prefix probabilities from the same weighted Student path support are saved separately from independently calibrated marginals.

The matched 21/42-session block intervals span plausible gains and losses for many risk measures. Tiny range or RV changes must also be compared with Monte Carlo sensitivity and protected08:55 risk references. No statistically verified all-risk improvement is claimed.

![Joint endpoint and risk tradeoffs](monthly-joint-path-tradeoffs.png)

Evidence: [path-paired-intervals.csv.gz](path-paired-intervals.csv.gz) · [path-coherence-verification.json](path-coherence-verification.json) · [path-generation-receipts.json](path-generation-receipts.json) · [path-support-5.npz](path-support-5.npz) · [path-support-21.npz](path-support-21.npz) · [coherent-joint-prefix-marginals.csv.gz](coherent-joint-prefix-marginals.csv.gz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
