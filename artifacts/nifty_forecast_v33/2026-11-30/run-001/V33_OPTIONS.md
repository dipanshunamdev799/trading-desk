# NIFTY V33 — Strike-level options intelligence

The corrected next-live-expiry OI increment is small and uncertain; no new support/resistance rule qualifies.

## Corrected next-live-expiry evidence

The original source head intentionally represents the last session's front-expiry activity. The final audit found 99 expiry-day source rows, of which 98 precede an in-scope next forecast. These expired contracts cannot be represented as current live OI walls. The original primary scores are retained as lagged-activity tests. A separate corrected reconstruction selects the earliest expiry surviving the next forecast day, from the same prior EOD chain and next 08:15 release. This is exposed source-quality sensitivity, outside the original 99 world selection family; it cannot independently qualify a candidate.

| kind | model | n | brier | mean_distance | event_rate |
| --- | --- | --- | --- | --- | --- |
| OI_peak | distance_IV | 423 | 0.081129 | 0.033756 | 0.101655 |
| OI_peak | distance_IV_OI | 423 | 0.080490 | 0.033756 | 0.101655 |
| random_strike | distance_IV | 434 | 0.046316 | 0.059003 | 0.050691 |
| random_strike | distance_IV_OI | 434 | 0.046300 | 0.059003 | 0.050691 |
| round_number | distance_IV | 432 | 0.230980 | 0.002075 | 0.636574 |
| round_number | distance_IV_OI | 432 | 0.231091 | 0.002075 | 0.636574 |

| kind | n_events | n_dates | gain | ESS | lower5 | upper5 | lower10 | upper10 | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OI_peak | 423 | 217 | 0.000672 | 217.000000 | -0.000969 | 0.002330 | -0.000950 | 0.002304 | -0.000752 | 0.002335 | -0.001097 | 0.002713 |
| random_strike | 434 | 217 | 0.000016 | 194.852357 | -0.000301 | 0.000334 | -0.000251 | 0.000290 | -0.000232 | 0.000230 | -0.000174 | 0.000228 |
| round_number | 432 | 216 | -0.000111 | 175.193499 | -0.001798 | 0.001737 | -0.001897 | 0.001726 | -0.001753 | 0.001641 | -0.001497 | 0.001589 |

The corrected OI-peak event baseline is 0.081129 Brier and the OI addition 0.080490 on 423 side-events. The date-weighted gain 0.000672 has 21/42 day intervals crossing zero. The target distance/base rate changes after correcting expiry, so do not interpret the old/new absolute score difference as an isolated causal attribution.

| target | n | baseline | candidate | gain | CRPS_gain | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | 0.197468 | 0.202845 | -0.005376 | -0.000056 | -0.013575 | 0.002396 | -0.012439 | 0.001865 |
| gap | 217 | 0.088394 | 0.094813 | -0.006419 | -0.000034 | -0.013223 | 0.000252 | -0.012675 | -0.000032 |
| logrange | 217 | 0.170030 | 0.169577 | 0.000453 | 0.000017 | -0.009855 | 0.011327 | -0.007964 | 0.010239 |
| logrv | 217 | 0.383738 | 0.355971 | 0.027767 | 3.23079e-07 | -0.013666 | 0.073729 | -0.011963 | 0.077225 |

[Every corrected expiry/release case](database/option-expiry-availability.csv) · [correction receipt](audit/expiry-correction.json). Nonintegral OI/lot observations are excluded;294 invalid contract rows in the original selected-front subset are flagged, not assigned zero observed OI.

## Preserved original lagged-front experiments

## Fixed feature head

787,100 native NIFTY EOD derivative records are the retained source, not intraday option-chain snapshots. Front eligible expiry is selected by dated expiry; OI is reconciled to contracts. Call/put OI, changes, put/call ratios, volume ratios, HHI, near-ATM mass, peak log-moneyness and DTE are constructed. Existing IV/skew/term controls are from authenticated old as-of surfaces. Logdistance, price/IV and round-distance controls are separate; aggregate OI and traded volume do not reveal net buying, dealer gamma or side ownership.

The exact tested inputs are `oi_pc, oi_pc_change, vol_pc, call_hhi, put_hhi, call_peak_moneyness, put_peak_moneyness, call_near_share, put_near_share, option_dte, call_vol_oi, put_vol_oi`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.008655 | -0.006836 | -0.010907 | -0.000130 | 0.728111 |
| gap | 217 | -0.002782 | 0.002743 | -0.009615 | -0.000055 | 0.889401 |
| logrange | 217 | 0.009262 | 0.014624 | 0.002629 | 0.000066 | 1.000000 |
| logrv | 217 | 0.050923 | 0.076138 | 0.019730 | 6.25011e-07 | 1.000000 |
| regular | 217 | -0.000757 | 0.005276 | -0.008220 | -0.000015 | 0.497696 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

Daily endpoint/risk increments beyondprice+IV+strike-distance:

| target | model | n | brier | correct | crps | primary_loss |
| --- | --- | --- | --- | --- | --- | --- |
| daily | OI_increment | 217 | 0.205753 | 0.709677 | 0.004302 | 0.205753 |
| daily | past_random_OI | 217 | 0.209104 | 0.663594 | 0.004303 | 0.209104 |
| daily | price_IV_distance | 217 | 0.201646 | 0.714286 | 0.004170 | 0.201646 |
| gap | OI_increment | 217 | 0.088472 | 0.884793 | 0.001546 | 0.088472 |
| gap | past_random_OI | 217 | 0.092703 | 0.889401 | 0.001561 | 0.092703 |
| gap | price_IV_distance | 217 | 0.088239 | 0.894009 | 0.001545 | 0.088239 |
| logrange | OI_increment | 217 | 0.000000 | 1.000000 | 0.002351 | 0.166374 |
| logrange | past_random_OI | 217 | 0.000000 | 1.000000 | 0.002408 | 0.172638 |
| logrange | price_IV_distance | 217 | 0.000000 | 1.000000 | 0.002376 | 0.168239 |
| logrv | OI_increment | 217 | 0.000000 | 1.000000 | 0.000016 | 0.374804 |
| logrv | past_random_OI | 217 | 0.000000 | 1.000000 | 0.000016 | 0.389957 |
| logrv | price_IV_distance | 217 | 0.000000 | 1.000000 | 0.000016 | 0.376915 |

Strike event controls:

| kind | model | n | brier | mean_distance | event_rate |
| --- | --- | --- | --- | --- | --- |
| OI_peak | distance_IV | 426 | 0.113006 | 0.026182 | 0.218310 |
| OI_peak | distance_IV_OI | 426 | 0.107967 | 0.026182 | 0.218310 |
| random_strike | distance_IV | 434 | 0.046498 | 0.059721 | 0.050691 |
| random_strike | distance_IV_OI | 434 | 0.046523 | 0.059721 | 0.050691 |
| round_number | distance_IV | 432 | 0.231206 | 0.002075 | 0.636574 |
| round_number | distance_IV_OI | 432 | 0.231238 | 0.002075 | 0.636574 |

| kind | matched_events | matched_dates | gain | ESS | lower5 | upper5 | lower10 | upper10 | lower21 | upper21 | lower42 | upper42 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OI_peak | 426 | 217 | 0.004526 | 204.920843 | -0.001091 | 0.010244 | -0.000454 | 0.010040 | 0.000036 | 0.009251 | 0.000561 | 0.008655 |
| random_strike | 434 | 217 | -0.000025 | 215.308195 | -0.000154 | 0.000104 | -0.000160 | 0.000089 | -0.000124 | 0.000065 | -0.000111 | 0.000051 |
| round_number | 432 | 216 | -0.000031 | 169.862463 | -0.002211 | 0.002353 | -0.002476 | 0.002326 | -0.002203 | 0.002356 | -0.001863 | 0.001916 |

Compare the OI increment within each kind on identical events. OI peaks, random strikes and round numbers have different distance distributions and touch rates; their absolute Brier scores cannot rank support/resistance. There is one predetermined randomized eligible strike control per side/source day and a separate past-randomized OI-feature timing control. This is not 99 independent randomized chain reconstructions. The 99 world primary selection control is a different experiment. Two same-day strike sides are aggregated by day for block uncertainty. No first-touch ordering is asserted.

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
