# NIFTY V34 — Direction-independent movement magnitude

Risk scale can help without a reliable directional call; fixed rare-event classifiers do not automatically beat historical frequencies.

Absolute arithmetic return events are≥0.25%,≥0.50% and≥0.75%. The archive scores Eabsolute return, Esquared return, absolute-return CRPS and event Brier probabilities. A sign-neutralized joint-path law averages each future profile and its negative, preserving risk/path magnitude while removing an assumed directional advantage. Range expansion means future range>1.5 times its preceding 21 same-clock/horizon median; narrow means<0.75 times that median. The threshold uses no future regime labels.

| event | model | actual | probability | brier | logloss |
| --- | --- | --- | --- | --- | --- |
| magnitude25 | history | 0.238426 | 0.202976 | 0.151822 | 0.468913 |
| magnitude25 | logit_base | 0.238426 | 0.210830 | 0.160178 | 0.488566 |
| magnitude25 | logit_rich | 0.238426 | 0.211154 | 0.160300 | 0.488993 |
| magnitude25 | tree_base | 0.238426 | 0.175858 | 0.160155 | 0.495254 |
| magnitude25 | tree_rich | 0.238426 | 0.166235 | 0.161386 | 0.498528 |
| magnitude50 | history | 0.087674 | 0.063987 | 0.067380 | 0.237738 |
| magnitude50 | logit_base | 0.087674 | 0.065906 | 0.076890 | 0.276672 |
| magnitude50 | logit_rich | 0.087674 | 0.066557 | 0.076503 | 0.274981 |
| magnitude50 | tree_base | 0.087674 | 0.049345 | 0.072340 | 0.246984 |
| magnitude50 | tree_rich | 0.087674 | 0.045952 | 0.072740 | 0.249182 |
| magnitude75 | history | 0.039931 | 0.024480 | 0.034945 | 0.149159 |
| magnitude75 | logit_base | 0.039931 | 0.026567 | 0.038093 | 0.163780 |
| magnitude75 | logit_rich | 0.039931 | 0.026646 | 0.038005 | 0.162657 |
| magnitude75 | tree_base | 0.039931 | 0.015591 | 0.036680 | 0.145057 |
| magnitude75 | tree_rich | 0.039931 | 0.014745 | 0.036891 | 0.145940 |

For 0.25/0.50/0.75% events, the history classifier's pooled Brier is 0.151822/0.067380/0.034945. Rich fixed logistic predictions are 0.160300/0.076503/0.038005 and lose to those appropriate frequency controls. The small Brier on the 0.75% event reflects its rarity as well as forecast quality; it is not 97% market-prediction skill.

| event | model | brier | actual | probability |
| --- | --- | --- | --- | --- |
| magnitude0.0025 | HAR_paths | 0.142922 | 0.238426 | 0.203435 |
| magnitude0.0025 | historical_paths | 0.153049 | 0.238426 | 0.201502 |
| magnitude0.0025 | return_HAR_paths | 0.142727 | 0.238426 | 0.204958 |
| magnitude0.005 | HAR_paths | 0.063886 | 0.087674 | 0.067952 |
| magnitude0.005 | historical_paths | 0.067448 | 0.087674 | 0.063298 |
| magnitude0.005 | return_HAR_paths | 0.063852 | 0.087674 | 0.068221 |
| magnitude0.0075 | HAR_paths | 0.032576 | 0.039931 | 0.027656 |
| magnitude0.0075 | historical_paths | 0.035325 | 0.039931 | 0.023847 |
| magnitude0.0075 | return_HAR_paths | 0.032610 | 0.039931 | 0.027864 |
| sign_neutral_magnitude0.0025 | HAR_paths | 0.142929 | 0.238426 | 0.203432 |
| sign_neutral_magnitude0.0025 | historical_paths | 0.153099 | 0.238426 | 0.201511 |
| sign_neutral_magnitude0.0025 | return_HAR_paths | 0.142725 | 0.238426 | 0.204980 |
| sign_neutral_magnitude0.005 | HAR_paths | 0.063900 | 0.087674 | 0.067991 |
| sign_neutral_magnitude0.005 | historical_paths | 0.067439 | 0.087674 | 0.063473 |
| sign_neutral_magnitude0.005 | return_HAR_paths | 0.063863 | 0.087674 | 0.068200 |
| sign_neutral_magnitude0.0075 | HAR_paths | 0.032585 | 0.039931 | 0.027660 |
| sign_neutral_magnitude0.0075 | historical_paths | 0.035269 | 0.039931 | 0.024091 |
| sign_neutral_magnitude0.0075 | return_HAR_paths | 0.032599 | 0.039931 | 0.027856 |

Coherent HAR scaling improves range/absolute-movement distribution scores versus unchanged historical donors. This supports conditional scale information, not an options-profit claim: option price, implied risk premium, spreads, fees and execution are not tested.

[All return-law magnitude scores](evidence/return-law-magnitude.csv) · [Path event uncertainty](evidence/path-event-uncertainty.csv) · [Class labels and fits](secondary/classifier-fits.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
