# NIFTY V33 — Domestic residual leadership

Sector co-movement is not counted as independent information.

## Fixed feature head

Each prior sector return is residualized against NIFTY using a 60 session beta fit ending before that sector observation. Bank/financial/IT/auto/metal residuals and next 50/midcap/smallcap relative 5 session returns form the head. Twenty-two official domestic close series are inventoried, with unequal coverage. Sensex was not present as an authenticated frozen series and is explicitly unresolved. Native intraday relative sectors use only exact V17 snapshots;10:05 has no fabricated sector snapshot.

The exact tested inputs are `dom_niftybank, dom_niftyfinancialservices, dom_niftyit, dom_niftyauto, dom_niftymetal, dom_niftynext50_r5, dom_niftymidcap150_r5, dom_niftysmallcap250_r5`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.004514 | -0.002973 | -0.006421 | -0.000140 | 0.728111 |
| gap | 217 | -0.002211 | -0.002760 | -0.001532 | -0.000058 | 0.894009 |
| logrange | 217 | 0.001490 | -0.000114 | 0.003476 | 3.17299e-06 | 1.000000 |
| logrv | 217 | 0.021906 | 0.012786 | 0.033189 | 4.11445e-07 | 1.000000 |
| regular | 217 | -0.006959 | -0.002129 | -0.012936 | -0.000064 | 0.483871 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

Individual fixed residual leaders are also evaluated secondarily.

| target | model | n | brier | correct | crps |
| --- | --- | --- | --- | --- | --- |
| daily | dom_niftyauto | 217 | 0.191094 | 0.728111 | 0.004032 |
| daily | dom_niftybank | 217 | 0.189190 | 0.741935 | 0.003993 |
| daily | dom_niftyfinancialservices | 217 | 0.188598 | 0.746544 | 0.003999 |
| daily | dom_niftyit | 217 | 0.186343 | 0.741935 | 0.003962 |
| daily | dom_niftymetal | 217 | 0.189883 | 0.728111 | 0.004005 |
| daily | dom_niftymidcap150_r5 | 217 | 0.189434 | 0.728111 | 0.003988 |
| daily | dom_niftynext50_r5 | 217 | 0.187385 | 0.732719 | 0.003975 |
| daily | dom_niftysmallcap250_r5 | 217 | 0.187949 | 0.741935 | 0.003967 |
| gap | dom_niftyauto | 217 | 0.087544 | 0.884793 | 0.001538 |
| gap | dom_niftybank | 217 | 0.085038 | 0.907834 | 0.001523 |
| gap | dom_niftyfinancialservices | 217 | 0.084597 | 0.894009 | 0.001515 |
| gap | dom_niftyit | 217 | 0.083618 | 0.907834 | 0.001503 |
| gap | dom_niftymetal | 217 | 0.087356 | 0.903226 | 0.001531 |
| gap | dom_niftymidcap150_r5 | 217 | 0.087740 | 0.898618 | 0.001521 |
| gap | dom_niftynext50_r5 | 217 | 0.087209 | 0.903226 | 0.001518 |
| gap | dom_niftysmallcap250_r5 | 217 | 0.087132 | 0.894009 | 0.001521 |
| regular | dom_niftyauto | 217 | 0.253742 | 0.525346 | 0.003917 |
| regular | dom_niftybank | 217 | 0.254077 | 0.483871 | 0.003915 |
| regular | dom_niftyfinancialservices | 217 | 0.254090 | 0.511521 | 0.003919 |
| regular | dom_niftyit | 217 | 0.250616 | 0.566820 | 0.003906 |
| regular | dom_niftymetal | 217 | 0.254313 | 0.502304 | 0.003929 |
| regular | dom_niftymidcap150_r5 | 217 | 0.253343 | 0.557604 | 0.003913 |
| regular | dom_niftynext50_r5 | 217 | 0.252312 | 0.548387 | 0.003915 |
| regular | dom_niftysmallcap250_r5 | 217 | 0.252610 | 0.576037 | 0.003902 |

[Native intraday/next-session increments](evaluation/secondary-matched.csv).

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
