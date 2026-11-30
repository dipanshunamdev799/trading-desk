# NIFTY V32 — Distribution calibration and future volatility uncertainty

## Executive Summary

**NO CANDIDATE QUALIFIES.** Static calibration can approximate the favorable V31 marginal RV point result, but that does not reproduce a coherent joint-law improvement. Mean-preserving dispersion correction helps monthly raw IV relative to itself while it remains behind Gaussian. The largest marginal RV point gain is 0.001277 (raw_IV, 1815, C21, B2_monthly); 0/72 primary cells pass every requirement. All results are exposed retrospective research.

Primary scope is 2025-01-01–2026-11-17, original 265 weekly/217 monthly origins, C5/C21 excluding the current session. Eligible clocks are 15:00 with 14:59 cutoff and 18:15 after conservative source completion. No new market-feature family was searched.

![Marginal calibration](figures/static.png)

Frozen Gaussian 15:00 B3 RV CRPS is about 0.022258, compared with V31 mean-restored 0.022260; this comparison concerns a marginal RV law. The constrained joint construction has separate scores and exact mean/sign constraints. A weak-parent improvement does not establish strong-parent superiority.

| parent | clock | horizon | model | n | rv_crps | variance_mean | cover 80 | width 80 | interval 80 |
|---|---|---|---|---|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | 5 | B0 | 263 | 0.026742233 | 0.022752429 | 0.806083650 | 0.126482050 | 0.176000932 |
| Gaussian_EGARCH | 1500 | 5 | B2_monthly | 263 | 0.026761054 | 0.022752429 | 0.783269962 | 0.120694760 | 0.175688068 |
| Gaussian_EGARCH | 1500 | 5 | B3_frozen | 263 | 0.028087027 | 0.016731806 | 0.707224335 | 0.099690052 | 0.184465796 |
| Gaussian_EGARCH | 1500 | 5 | B3_monthly | 263 | 0.027671504 | 0.020395961 | 0.760456274 | 0.114224343 | 0.180244317 |
| Gaussian_EGARCH | 1500 | 5 | conditional_B3 | 263 | 0.028774416 | 0.020518596 | 0.749049430 | 0.114570710 | 0.182591813 |
| Gaussian_EGARCH | 1500 | 21 | B0 | 217 | 0.022500341 | 0.024817651 | 0.797235023 | 0.104657072 | 0.136250038 |
| Gaussian_EGARCH | 1500 | 21 | B2_monthly | 217 | 0.022336257 | 0.024817651 | 0.820276498 | 0.108618642 | 0.138453642 |
| Gaussian_EGARCH | 1500 | 21 | B3_frozen | 217 | 0.022257968 | 0.024259977 | 0.838709677 | 0.108476574 | 0.137437004 |
| Gaussian_EGARCH | 1500 | 21 | B3_monthly | 217 | 0.023097177 | 0.024867179 | 0.815668203 | 0.108431453 | 0.139120758 |
| Gaussian_EGARCH | 1500 | 21 | conditional_B3 | 217 | 0.024994005 | 0.025025442 | 0.769585253 | 0.108815821 | 0.146122769 |
| raw_IV | 1500 | 5 | B0 | 263 | 0.026552622 | 0.019699199 | 0.813688213 | 0.119696306 | 0.159690200 |
| raw_IV | 1500 | 5 | B2_monthly | 263 | 0.026319602 | 0.019699199 | 0.790874525 | 0.114215419 | 0.160910009 |
| raw_IV | 1500 | 5 | B3_frozen | 263 | 0.028827071 | 0.015260513 | 0.688212928 | 0.093694367 | 0.187051799 |
| raw_IV | 1500 | 5 | B3_monthly | 263 | 0.027755252 | 0.019592214 | 0.737642586 | 0.113054462 | 0.171114725 |
| raw_IV | 1500 | 5 | conditional_B3 | 263 | 0.028665823 | 0.020400087 | 0.726235741 | 0.115053256 | 0.176346513 |
| raw_IV | 1500 | 21 | B0 | 217 | 0.030693921 | 0.020929260 | 0.493087558 | 0.069145914 | 0.216049665 |
| raw_IV | 1500 | 21 | B2_monthly | 217 | 0.029425752 | 0.020929260 | 0.640552995 | 0.085667920 | 0.200404340 |
| raw_IV | 1500 | 21 | B3_frozen | 217 | 0.031208111 | 0.024993606 | 0.626728111 | 0.093679686 | 0.207299143 |
| raw_IV | 1500 | 21 | B3_monthly | 217 | 0.032351069 | 0.024295468 | 0.580645161 | 0.090765092 | 0.216435034 |
| raw_IV | 1500 | 21 | conditional_B3 | 217 | 0.033169925 | 0.024621487 | 0.571428571 | 0.091694994 | 0.221198816 |
| raw_IV | 1815 | 5 | B0 | 265 | 0.026510243 | 0.019674919 | 0.815094340 | 0.119634875 | 0.159326928 |
| raw_IV | 1815 | 5 | B2_monthly | 265 | 0.026277617 | 0.019674919 | 0.792452830 | 0.114043403 | 0.160414577 |
| raw_IV | 1815 | 5 | B3_frozen | 265 | 0.028704101 | 0.015250706 | 0.690566038 | 0.093491537 | 0.186103381 |
| raw_IV | 1815 | 5 | B3_monthly | 265 | 0.027663546 | 0.019565858 | 0.739622642 | 0.112848134 | 0.170264763 |
| raw_IV | 1815 | 5 | conditional_B3 | 265 | 0.028520310 | 0.020433782 | 0.724528302 | 0.114900342 | 0.175213773 |
| raw_IV | 1815 | 21 | B0 | 217 | 0.030693921 | 0.020929260 | 0.493087558 | 0.069145914 | 0.216049665 |
| raw_IV | 1815 | 21 | B2_monthly | 217 | 0.029416631 | 0.020929260 | 0.640552995 | 0.085723553 | 0.200122466 |
| raw_IV | 1815 | 21 | B3_frozen | 217 | 0.031126800 | 0.025013803 | 0.626728111 | 0.093821086 | 0.206144173 |
| raw_IV | 1815 | 21 | B3_monthly | 217 | 0.032335064 | 0.024289465 | 0.580645161 | 0.090802002 | 0.215892727 |
| raw_IV | 1815 | 21 | conditional_B3 | 217 | 0.033073131 | 0.024633261 | 0.566820276 | 0.091723819 | 0.220491373 |
| refreshed_Gaussian | 1815 | 5 | B0 | 265 | 0.027208034 | 0.022503233 | 0.796226415 | 0.122241925 | 0.180697908 |
| refreshed_Gaussian | 1815 | 5 | B2_monthly | 265 | 0.027250073 | 0.022503233 | 0.792452830 | 0.117065307 | 0.180698882 |
| refreshed_Gaussian | 1815 | 5 | B3_frozen | 265 | 0.028344528 | 0.016482457 | 0.698113208 | 0.095731262 | 0.190475881 |
| refreshed_Gaussian | 1815 | 5 | B3_monthly | 265 | 0.027855892 | 0.020248665 | 0.735849057 | 0.110928855 | 0.185059231 |
| refreshed_Gaussian | 1815 | 5 | conditional_B3 | 265 | 0.028714312 | 0.020397949 | 0.735849057 | 0.111276888 | 0.186327301 |
| refreshed_Gaussian | 1815 | 21 | B0 | 217 | 0.021963123 | 0.025017989 | 0.806451613 | 0.102060603 | 0.134162710 |
| refreshed_Gaussian | 1815 | 21 | B2_monthly | 217 | 0.021768247 | 0.025017989 | 0.824884793 | 0.105948170 | 0.136090593 |
| refreshed_Gaussian | 1815 | 21 | B3_frozen | 217 | 0.021697003 | 0.024499089 | 0.824884793 | 0.105668992 | 0.134796379 |
| refreshed_Gaussian | 1815 | 21 | B3_monthly | 217 | 0.022539287 | 0.024983839 | 0.811059908 | 0.105582873 | 0.136255537 |
| refreshed_Gaussian | 1815 | 21 | conditional_B3 | 217 | 0.024443071 | 0.025214651 | 0.751152074 | 0.106021366 | 0.144311654 |

[Every acceptance gate](validation/verdicts.csv), [joint replications](validation/joint-replication-verdicts.csv), [conditional null ranks](validation/ranks.csv).

[Research index](README.md).
