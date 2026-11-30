# V24 — Sign And Magnitude Intelligence

Sign and magnitude can be varied separately, but reproducing the same directional probability does not reproduce the same full distribution. All V23-sign variants share monthly Brier0.210496. Naively replacing the conditional magnitudes with recent raw historical magnitudes worsens monthly CRPS to about 0.024535; keeping the parent conditional magnitudes gives0.022751.

| model | brier | crps | magnitude mae | mae | coverage80 | width80 |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 0.223819 | 0.023184 | 0.021243 | 0.029737 | 0.714286 | 0.071940 |
| v23_sign_mass | 0.210496 | 0.022751 | 0.021293 | 0.029107 | 0.723502 | 0.071730 |
| signmag_intercept_historical | 0.223708 | 0.025125 | 0.023274 | 0.031514 | 0.695853 | 0.083942 |
| signmag_intercept_risk_scaled | 0.223708 | 0.023463 | 0.022199 | 0.030862 | 0.737327 | 0.087337 |
| signmag_shape_historical | 0.210496 | 0.024535 | 0.023138 | 0.030112 | 0.709677 | 0.080841 |
| signmag_shape_risk_scaled | 0.210496 | 0.023002 | 0.022087 | 0.029678 | 0.769585 | 0.086274 |
| signmag_historical_historical | 0.301804 | 0.027391 | 0.023002 | 0.035345 | 0.723502 | 0.089977 |
| signmag_historical_risk_scaled | 0.301804 | 0.026779 | 0.022240 | 0.036226 | 0.718894 | 0.089948 |

The registered constructions combine three sign sources—causal intercept, V23 shape and historical Beta sign—with two eligible magnitude libraries: recent arithmetic returns or volatility-normalized log returns rescaled to the original weekly IV/monthly GJR risk reference. Zero mass is absent in those continuous donor libraries. If either sign is missing, the complete parent is retained instead of inventing a gain/loss sample.

Sign-and-magnitude identities are checked per law. Magnitude MAE compares predicted E|R| with realized|R|; ordinary MAE compares E[R] with R. Their different objectives remain separate columns. Endpoint risk rescaling is not evidence that a full OHLC or intraday path has the desired realized-volatility law.

Evidence: [complete-law-shape-forensics.csv.gz](complete-law-shape-forensics.csv.gz) · [complete-model-comparison.csv](complete-model-comparison.csv) · [probability-laws.npz](probability-laws.npz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
