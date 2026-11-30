# V28 — India Specific Economic Transmission

## Executive Summary

The tested India-specific transmission designs do not establish a new protected index-return advantage. Raw economic relations and relations conditional on global equity moves, domestic returns and volatility are estimated separately, using fully matured labels. Oil/rupee, rates/financials, dollar/EM risk and copper/industrial states are bounded predefined mechanisms. Association is not proof of causality.

| horizon | model | n | squared_error | squared_error_early | squared_error_later |
|---|---|---|---|---|---|
| 5 | common_controls | 265 | 0.000483 | 0.000487 | 0.000474 |
| 5 | growth_add | 265 | 0.000476 | 0.000481 | 0.000467 |
| 5 | growth_interaction | 265 | 0.000469 | 0.000476 | 0.000456 |
| 5 | oil_fx_add | 265 | 0.000450 | 0.000437 | 0.000474 |
| 5 | oil_fx_interaction | 265 | 0.000450 | 0.000437 | 0.000474 |
| 5 | oil_fx_levels | 265 | 0.000476 | 0.000472 | 0.000484 |
| 5 | random_interaction | 265 | 0.000451 | 0.000439 | 0.000473 |
| 5 | rates_add | 265 | 0.000500 | 0.000511 | 0.000481 |
| 5 | rates_interaction | 265 | 0.000498 | 0.000508 | 0.000481 |
| 5 | rates_levels | 265 | 0.000496 | 0.000495 | 0.000498 |
| 5 | risk_add | 265 | 0.000480 | 0.000480 | 0.000479 |
| 5 | risk_interaction | 265 | 0.000477 | 0.000477 | 0.000476 |
| 5 | statistical_innovations | 265 | 0.000479 | 0.000486 | 0.000467 |
| 21 | common_controls | 217 | 0.002568 | 0.002575 | 0.002554 |
| 21 | growth_add | 217 | 0.002545 | 0.002561 | 0.002515 |
| 21 | growth_interaction | 217 | 0.002549 | 0.002566 | 0.002518 |
| 21 | oil_fx_add | 217 | 0.002496 | 0.002649 | 0.002212 |
| 21 | oil_fx_interaction | 217 | 0.002501 | 0.002656 | 0.002213 |
| 21 | oil_fx_levels | 217 | 0.003226 | 0.003296 | 0.003096 |
| 21 | random_interaction | 217 | 0.002497 | 0.002650 | 0.002212 |
| 21 | rates_add | 217 | 0.002704 | 0.002883 | 0.002373 |
| 21 | rates_interaction | 217 | 0.002692 | 0.002866 | 0.002368 |
| 21 | rates_levels | 217 | 0.002880 | 0.002407 | 0.003758 |
| 21 | risk_add | 217 | 0.002545 | 0.002570 | 0.002498 |
| 21 | risk_interaction | 217 | 0.002542 | 0.002569 | 0.002491 |
| 21 | statistical_innovations | 217 | 0.002593 | 0.002595 | 0.002590 |

[Raw versus conditional index and sector results](comparison/raw-and-sector-transmission.csv) give the full rows for each mechanism, target and design. Sector outcomes are future sector log returns minus NIFTY return over exactly the same 5/21 sessions; no realized future sector movement is a current input. Indian bond-price changes are not translated into fabricated yield changes. Rate-sensitive financial/IT and energy/financial relative leadership are observable market-price conditions, not authenticated balance-sheet exposures.

In the auxiliary sector-relative tests, conditional rates/financial inputs worsen weekly MSE by 0.000015840 (gain interval [−0.000032,−0.000004]) and monthly MSE by 0.000047153. The monthly risk-appetite/infra point gain 0.000025198 has an interval crossing zero. Industrial monthly relationships reverse by cohort while remaining unfavorable in aggregate. These do not establish stable economic transmission forecasts.

[Paired index intervals](comparison/transmission-intervals.csv), [raw and sector paired intervals/cohorts/phases](comparison/raw-and-sector-intervals.csv), [fitted states and last mature label dates](mechanisms/transmission-fitted-states.json), [all raw/sector cases](mechanisms/raw-and-sector-cases.csv.gz). Negative point effects and cohort reversals are retained. The direction/distribution verdict comes from exact protected-law comparisons, not an auxiliary regression beating a weaker raw baseline.
