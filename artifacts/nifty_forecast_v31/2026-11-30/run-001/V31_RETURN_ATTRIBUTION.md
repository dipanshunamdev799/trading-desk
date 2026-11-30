# NIFTY V31 — Expected-return attribution

## Executive Summary

V30 changed expected arithmetic returns. Mean restoration is a nested engineering control; its effects do not imply a unique causal percentage.

We restore the transformed V30 law to the original parent joint sign masses and arithmetic means using a minimum-relative-entropy projection. If infeasible, the exact parent is used and failure is recorded. This keeps transformed scenario support when feasible, without pretending scale and probability composition are otherwise unaffected. For Gaussian C21 at 15:00, joint score changes from parent 0.773454 to V30-sign 0.769286 and mean-restored 0.767485; RV CRPS changes 0.022500→0.022321→0.022260. Restoration changes the downside result from deterioration to improvement. Its additional joint point gain versus V30-sign is 0.001800, with both 21/42 block intervals positive, but this is an exposed secondary comparison without a separate selected-control null. Thus the original gain is not solely an implicit mean shift, although no unique causal contribution is identified. Restoration also reduces expected annualized variance by 0.000133166 on average versus the parent, compared with V30-sign 0.000080467. Minimum effective scenario count is about 1000 of 1024, so weights are not collapsing onto a few paths. This secondary construction was not eligible for selection, and its joint/RV gains remain below 0.01/0.0005.

![V30 and mean restoration](figures/mean-restoration.png)

| parent | clock | horizon | model | n | joint | energy | upvar_crps | downvar_crps | rv_crps | endpoint_crps |
|---|---|---|---|---|---|---|---|---|---|---|
| Gaussian_EGARCH | 1500 | 5 | V30_mean_restored | 263 | 1.390462937 | 2.292109742 | 0.005426487 | 0.005536484 | 0.026721739 | 0.010892076 |
| Gaussian_EGARCH | 1500 | 5 | V30_sign | 263 | 1.390446610 | 2.292169251 | 0.005424199 | 0.005538894 | 0.026728251 | 0.010889007 |
| Gaussian_EGARCH | 1500 | 5 | V30_unconstrained | 263 | 1.391969930 | 2.294010017 | 0.005421254 | 0.005554853 | 0.026734252 | 0.010888794 |
| Gaussian_EGARCH | 1500 | 5 | mean_sign | 263 | 1.390771328 | 2.292450059 | 0.005426167 | 0.005539407 | 0.026726416 | 0.010890161 |
| Gaussian_EGARCH | 1500 | 5 | parent | 263 | 1.390699414 | 2.292920695 | 0.005431836 | 0.005532501 | 0.026742233 | 0.010892603 |
| Gaussian_EGARCH | 1500 | 21 | V30_mean_restored | 217 | 0.767485223 | 1.243434241 | 0.003324335 | 0.005322005 | 0.022260126 | 0.025051380 |
| Gaussian_EGARCH | 1500 | 21 | V30_sign | 217 | 0.769285613 | 1.246729220 | 0.003321682 | 0.005344277 | 0.022321047 | 0.025077056 |
| Gaussian_EGARCH | 1500 | 21 | V30_unconstrained | 217 | 0.773607237 | 1.253884945 | 0.003318686 | 0.005394583 | 0.022471503 | 0.025142766 |
| Gaussian_EGARCH | 1500 | 21 | mean_sign | 217 | 0.770558151 | 1.248574659 | 0.003340411 | 0.005340723 | 0.022468624 | 0.025051256 |
| Gaussian_EGARCH | 1500 | 21 | parent | 217 | 0.773453728 | 1.252243293 | 0.003380104 | 0.005335374 | 0.022500341 | 0.025078908 |
| Gaussian_EGARCH | 1815 | 5 | V30_mean_restored | 265 | 1.384582895 | 2.282558112 | 0.005410651 | 0.005505158 | 0.026739102 | 0.010859424 |
| Gaussian_EGARCH | 1815 | 5 | V30_sign | 265 | 1.384713053 | 2.282786649 | 0.005409549 | 0.005507467 | 0.026743495 | 0.010858370 |
| Gaussian_EGARCH | 1815 | 5 | V30_unconstrained | 265 | 1.386963004 | 2.285717385 | 0.005411020 | 0.005524560 | 0.026748238 | 0.010868115 |
| Gaussian_EGARCH | 1815 | 5 | mean_sign | 265 | 1.384287205 | 2.281898729 | 0.005406209 | 0.005507640 | 0.026739091 | 0.010857017 |
| Gaussian_EGARCH | 1815 | 5 | parent | 265 | 1.384228734 | 2.282351041 | 0.005411562 | 0.005501196 | 0.026753659 | 0.010859196 |
| Gaussian_EGARCH | 1815 | 21 | V30_mean_restored | 217 | 0.769488698 | 1.246387874 | 0.003345055 | 0.005324619 | 0.022306688 | 0.025059401 |
| Gaussian_EGARCH | 1815 | 21 | V30_sign | 217 | 0.771020759 | 1.249122443 | 0.003343167 | 0.005343227 | 0.022358453 | 0.025090607 |
| Gaussian_EGARCH | 1815 | 21 | V30_unconstrained | 217 | 0.774760166 | 1.255271179 | 0.003341459 | 0.005385926 | 0.022477489 | 0.025174995 |
| Gaussian_EGARCH | 1815 | 21 | mean_sign | 217 | 0.770633759 | 1.248648858 | 0.003341293 | 0.005340728 | 0.022467963 | 0.025053140 |
| Gaussian_EGARCH | 1815 | 21 | parent | 217 | 0.773453728 | 1.252243293 | 0.003380104 | 0.005335374 | 0.022500341 | 0.025078908 |
| raw_IV | 1500 | 5 | V30_mean_restored | 263 | 1.397680362 | 2.298130130 | 0.005076841 | 0.005985639 | 0.026556288 | 0.010783461 |
| raw_IV | 1500 | 5 | V30_sign | 263 | 1.397993762 | 2.298493464 | 0.005075010 | 0.005990286 | 0.026557306 | 0.010785655 |
| raw_IV | 1500 | 5 | V30_unconstrained | 263 | 1.398452936 | 2.298761087 | 0.005069594 | 0.006000135 | 0.026554442 | 0.010778881 |
| raw_IV | 1500 | 5 | mean_sign | 263 | 1.398328576 | 2.299066216 | 0.005080029 | 0.005987488 | 0.026550003 | 0.010780400 |
| raw_IV | 1500 | 5 | parent | 263 | 1.397417525 | 2.297606730 | 0.005079119 | 0.005980917 | 0.026552622 | 0.010781195 |
| raw_IV | 1500 | 21 | V30_mean_restored | 217 | 0.902804837 | 1.484688513 | 0.003835607 | 0.006330469 | 0.030694348 | 0.025615440 |
| raw_IV | 1500 | 21 | V30_sign | 217 | 0.903267543 | 1.485565947 | 0.003820299 | 0.006349891 | 0.030692820 | 0.025629075 |
| raw_IV | 1500 | 21 | V30_unconstrained | 217 | 0.903997482 | 1.487419307 | 0.003792037 | 0.006384383 | 0.030698080 | 0.025697722 |
| raw_IV | 1500 | 21 | mean_sign | 217 | 0.903565796 | 1.486331844 | 0.003823945 | 0.006349754 | 0.030717549 | 0.025629577 |
| raw_IV | 1500 | 21 | parent | 217 | 0.902607719 | 1.483837561 | 0.003851882 | 0.006313059 | 0.030693921 | 0.025610143 |
| raw_IV | 1815 | 5 | V30_mean_restored | 265 | 1.391465712 | 2.288453362 | 0.005053419 | 0.005959968 | 0.026518195 | 0.010747843 |
| raw_IV | 1815 | 5 | V30_sign | 265 | 1.391652886 | 2.288629701 | 0.005051172 | 0.005964027 | 0.026517352 | 0.010750360 |
| raw_IV | 1815 | 5 | V30_unconstrained | 265 | 1.392930378 | 2.290072456 | 0.005050461 | 0.005975452 | 0.026511606 | 0.010755336 |
| raw_IV | 1815 | 5 | mean_sign | 265 | 1.391631940 | 2.288643856 | 0.005054497 | 0.005960153 | 0.026506994 | 0.010745351 |
| raw_IV | 1815 | 5 | parent | 265 | 1.390789004 | 2.287295198 | 0.005053571 | 0.005954166 | 0.026510243 | 0.010746342 |
| raw_IV | 1815 | 21 | V30_mean_restored | 217 | 0.902990060 | 1.484717737 | 0.003840664 | 0.006327768 | 0.030695058 | 0.025611424 |
| raw_IV | 1815 | 21 | V30_sign | 217 | 0.903492957 | 1.485573677 | 0.003830401 | 0.006342907 | 0.030692213 | 0.025638427 |
| raw_IV | 1815 | 21 | V30_unconstrained | 217 | 0.904470434 | 1.487556718 | 0.003810508 | 0.006372282 | 0.030694283 | 0.025707568 |
| raw_IV | 1815 | 21 | mean_sign | 217 | 0.903576499 | 1.486341284 | 0.003825155 | 0.006348739 | 0.030716526 | 0.025629656 |
| raw_IV | 1815 | 21 | parent | 217 | 0.902607719 | 1.483837561 | 0.003851882 | 0.006313059 | 0.030693921 | 0.025610143 |
| refreshed_Gaussian | 1815 | 5 | mean_sign | 265 | 1.393039020 | 2.302849203 | 0.005480194 | 0.005498166 | 0.027194613 | 0.010886018 |
| refreshed_Gaussian | 1815 | 5 | parent | 265 | 1.392937326 | 2.303143483 | 0.005485265 | 0.005491676 | 0.027208034 | 0.010888045 |
| refreshed_Gaussian | 1815 | 21 | mean_sign | 217 | 0.759877943 | 1.232347995 | 0.003264452 | 0.005294477 | 0.021933143 | 0.025039310 |
| refreshed_Gaussian | 1815 | 21 | parent | 217 | 0.762638600 | 1.235861303 | 0.003303205 | 0.005288524 | 0.021963123 | 0.025065450 |

[All changes in expected returns](comparison/V30-moment-changes.csv), [location/scale/weight composition](comparison/location-scale-composition.csv), [restoration/constraint receipts](verification/constraints.csv.gz), [direct paired restoration contrasts](comparison/V30-mean-restoration-paired.csv). Any surviving result must still beat the refreshed comparator and the joint/downside guards.

[Research index](README.md).
