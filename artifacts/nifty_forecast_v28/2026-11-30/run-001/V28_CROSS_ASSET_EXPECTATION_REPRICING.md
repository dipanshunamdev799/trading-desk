# V28 — Cross Asset Expectation Repricing

## Executive Summary

Additive economic states, four predefined interactions and a two-factor representation do not establish improved protected direction. The two-factor arm is a low-rank representation of its entire stated input design; ordinary shrinkage and dimensionality reduction remain alternative explanations. It is not proof of a latent economic regime.

| horizon | model | n | brier | brier_early | brier_later | crps |
|---|---|---|---|---|---|---|
| 5 | bias_slope | 265 | 0.223056 | 0.248803 | 0.174640 | 0.010265 |
| 5 | common_controls | 265 | 0.240180 | 0.281441 | 0.162591 | 0.010904 |
| 5 | economic_factor2 | 265 | 0.224255 | 0.250873 | 0.174199 | 0.010519 |
| 5 | growth_add | 265 | 0.250207 | 0.295893 | 0.164297 | 0.011135 |
| 5 | growth_interaction | 265 | 0.246456 | 0.288885 | 0.166672 | 0.011029 |
| 5 | oil_fx_add | 265 | 0.234270 | 0.274302 | 0.158993 | 0.010737 |
| 5 | oil_fx_interaction | 265 | 0.235545 | 0.276178 | 0.159138 | 0.010748 |
| 5 | parent | 265 | 0.218097 | 0.245045 | 0.167424 | 0.010116 |
| 5 | rates_add | 265 | 0.232114 | 0.260606 | 0.178537 | 0.010680 |
| 5 | rates_interaction | 265 | 0.233519 | 0.262498 | 0.179026 | 0.010708 |
| 5 | risk_add | 265 | 0.249087 | 0.287787 | 0.176313 | 0.011132 |
| 5 | risk_interaction | 265 | 0.250142 | 0.290055 | 0.175090 | 0.011150 |
| 21 | bias_slope | 217 | 0.222945 | 0.193547 | 0.277485 | 0.023253 |
| 21 | common_controls | 217 | 0.245680 | 0.216945 | 0.298991 | 0.023791 |
| 21 | economic_factor2 | 217 | 0.257681 | 0.257632 | 0.257771 | 0.024430 |
| 21 | growth_add | 217 | 0.256735 | 0.226440 | 0.312939 | 0.024089 |
| 21 | growth_interaction | 217 | 0.255624 | 0.225046 | 0.312355 | 0.024061 |
| 21 | oil_fx_add | 217 | 0.256163 | 0.229155 | 0.306271 | 0.023776 |
| 21 | oil_fx_interaction | 217 | 0.257292 | 0.230841 | 0.306365 | 0.023837 |
| 21 | parent | 217 | 0.210496 | 0.189948 | 0.248618 | 0.022751 |
| 21 | rates_add | 217 | 0.251414 | 0.219111 | 0.311345 | 0.023686 |
| 21 | rates_interaction | 217 | 0.251734 | 0.219383 | 0.311753 | 0.023710 |
| 21 | risk_add | 217 | 0.249370 | 0.224333 | 0.295820 | 0.023856 |
| 21 | risk_interaction | 217 | 0.248243 | 0.223796 | 0.293600 | 0.023816 |

States such as rising oil/weak INR and dollar strength/EM weakness are observed combinations. They are not automatically “inflation expectations, ” “growth repricing” or causal risk-appetite shocks. Models use past-fitted standardized innovations and a fixed ridge penalty. Exact duplicates are removed; delayed inputs, randomized interactions, global-only, domestic-only and volatility-only comparisons remain separate.

| domain | horizon | selected_model | observed | null_selected_mean | nulls_as_good | rank_fraction |
|---|---|---|---|---|---|---|
| economic_sign | 5 | economic_factor2 | 0.224255 | 0.225786 | 11 | 0.300000 |
| economic_sign | 21 | risk_interaction | 0.248243 | 0.226886 | 39 | 1.000000 |

The 39 world null keeps the chronological common-market projection and jointly permutes economic residuals in 5 session blocks, refits the correction heads, and repeats selection over the actual 9 economic sign arms. It is a conditional nonstationary diagnostic, not an exact randomization p-value or cumulative V1–V28 adjustment. [All null worlds](validation/economic-refit-nulls.csv), [complete endpoint uncertainty](comparison/endpoint-intervals.csv).
