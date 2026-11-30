# NIFTY V31 — Pure risk asymmetry

## Executive Summary

**NO CANDIDATE QUALIFIES.** The best selected primary joint-score gain is 0.002896 against its own parent (Gaussian_EGARCH, 1500, C21, mean_sign), versus the pre-registered practical threshold 0.010000. 0 of 16 H1/H2 cells pass every requirement; 0 pass the conditional H3 transfer gate. V30 did change expected arithmetic returns, yet restoring those means retains and increases its Gaussian monthly point gain: the original gain was not solely an indirect mean shift. Fixing the total expected variance budget produces no positive primary joint-score cell. All results remain exposed retrospective research.

The frozen sample spans 2025-01-01–2026-11-17. Original populations are 265 weekly and 217 monthly origins, with 263/217 eligible at 15:00 and 265/217 at 18:15. Targets C5/C21 exclude the current session entirely. Only 53 weekly/11 monthly independent-window observations existed in the original phase; overlapping scores and scenario draws do not enlarge market evidence.

![Primary joint-score gains](figures/joint-gains.png)

| parent | clock | horizon | model | n | joint | energy | upvar_crps | downvar_crps | rv_crps | endpoint_crps |
|---|---|---|---|---|---|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | 5 | budget | 263 | 1.391394360 | 2.293369420 | 0.005428925 | 0.005541525 | 0.026740111 | 0.010890561 |
| Gaussian_EGARCH | 1500 | 5 | mean_sign | 263 | 1.390771328 | 2.292450059 | 0.005426167 | 0.005539407 | 0.026726416 | 0.010890161 |
| Gaussian_EGARCH | 1500 | 5 | parent | 263 | 1.390699414 | 2.292920695 | 0.005431836 | 0.005532501 | 0.026742233 | 0.010892603 |
| Gaussian_EGARCH | 1500 | 21 | budget | 217 | 0.773566160 | 1.252970166 | 0.003362711 | 0.005352899 | 0.022570561 | 0.025056276 |
| Gaussian_EGARCH | 1500 | 21 | mean_sign | 217 | 0.770558151 | 1.248574659 | 0.003340411 | 0.005340723 | 0.022468624 | 0.025051256 |
| Gaussian_EGARCH | 1500 | 21 | parent | 217 | 0.773453728 | 1.252243293 | 0.003380104 | 0.005335374 | 0.022500341 | 0.025078908 |
| Gaussian_EGARCH | 1815 | 5 | budget | 265 | 1.384837938 | 2.282705323 | 0.005408906 | 0.005509223 | 0.026750928 | 0.010857353 |
| Gaussian_EGARCH | 1815 | 5 | mean_sign | 265 | 1.384287205 | 2.281898729 | 0.005406209 | 0.005507640 | 0.026739091 | 0.010857017 |
| Gaussian_EGARCH | 1815 | 5 | parent | 265 | 1.384228734 | 2.282351041 | 0.005411562 | 0.005501196 | 0.026753659 | 0.010859196 |
| Gaussian_EGARCH | 1815 | 21 | budget | 217 | 0.773556384 | 1.252919265 | 0.003363034 | 0.005352489 | 0.022567151 | 0.025057958 |
| Gaussian_EGARCH | 1815 | 21 | mean_sign | 217 | 0.770633759 | 1.248648858 | 0.003341293 | 0.005340728 | 0.022467963 | 0.025053140 |
| Gaussian_EGARCH | 1815 | 21 | parent | 217 | 0.773453728 | 1.252243293 | 0.003380104 | 0.005335374 | 0.022500341 | 0.025078908 |
| raw_IV | 1500 | 5 | budget | 263 | 1.398395501 | 2.299314225 | 0.005082301 | 0.005985517 | 0.026554296 | 0.010780972 |
| raw_IV | 1500 | 5 | mean_sign | 263 | 1.398328576 | 2.299066216 | 0.005080029 | 0.005987488 | 0.026550003 | 0.010780400 |
| raw_IV | 1500 | 5 | parent | 263 | 1.397417525 | 2.297606730 | 0.005079119 | 0.005980917 | 0.026552622 | 0.010781195 |
| raw_IV | 1500 | 21 | budget | 217 | 0.903023963 | 1.485344724 | 0.003820953 | 0.006346602 | 0.030697194 | 0.025627797 |
| raw_IV | 1500 | 21 | mean_sign | 217 | 0.903565796 | 1.486331844 | 0.003823945 | 0.006349754 | 0.030717549 | 0.025629577 |
| raw_IV | 1500 | 21 | parent | 217 | 0.902607719 | 1.483837561 | 0.003851882 | 0.006313059 | 0.030693921 | 0.025610143 |
| raw_IV | 1815 | 5 | budget | 265 | 1.391719430 | 2.288932013 | 0.005056743 | 0.005958382 | 0.026512147 | 0.010745993 |
| raw_IV | 1815 | 5 | mean_sign | 265 | 1.391631940 | 2.288643856 | 0.005054497 | 0.005960153 | 0.026506994 | 0.010745351 |
| raw_IV | 1815 | 5 | parent | 265 | 1.390789004 | 2.287295198 | 0.005053571 | 0.005954166 | 0.026510243 | 0.010746342 |
| raw_IV | 1815 | 21 | budget | 217 | 0.903059411 | 1.485396226 | 0.003822276 | 0.006345752 | 0.030697209 | 0.025627863 |
| raw_IV | 1815 | 21 | mean_sign | 217 | 0.903576499 | 1.486341284 | 0.003825155 | 0.006348739 | 0.030716526 | 0.025629656 |
| raw_IV | 1815 | 21 | parent | 217 | 0.902607719 | 1.483837561 | 0.003851882 | 0.006313059 | 0.030693921 | 0.025610143 |
| refreshed_Gaussian | 1815 | 5 | budget | 265 | 1.393490642 | 2.303530305 | 0.005481767 | 0.005500175 | 0.027205425 | 0.010886474 |
| refreshed_Gaussian | 1815 | 5 | mean_sign | 265 | 1.393039020 | 2.302849203 | 0.005480194 | 0.005498166 | 0.027194613 | 0.010886018 |
| refreshed_Gaussian | 1815 | 5 | parent | 265 | 1.392937326 | 2.303143483 | 0.005485265 | 0.005491676 | 0.027208034 | 0.010888045 |
| refreshed_Gaussian | 1815 | 21 | budget | 217 | 0.763084725 | 1.237062040 | 0.003285909 | 0.005309627 | 0.022034798 | 0.025044296 |
| refreshed_Gaussian | 1815 | 21 | mean_sign | 217 | 0.759877943 | 1.232347995 | 0.003264452 | 0.005294477 | 0.021933143 | 0.025039310 |
| refreshed_Gaussian | 1815 | 21 | parent | 217 | 0.762638600 | 1.235861303 | 0.003303205 | 0.005288524 | 0.021963123 | 0.025065450 |

The complete [gate table](validation/fixed-rule-verdicts.csv) and [null ranks](validation/reselection-ranks.csv) determine qualification. No operational action is authorized by these results.

[Research index](README.md).
