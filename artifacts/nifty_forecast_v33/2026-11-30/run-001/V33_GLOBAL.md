# NIFTY V33 — International equity information

International information often overlaps current GIFT; more countries do not automatically add independent signals.

## Fixed feature head

The primary eight-field head uses latest eligible US/Nasdaq/Russell, Japan/Hong Kong, Germany/UK and VIX daily changes. The source inventory spans 52 valid foreign series, and a secondary regional composite uses all primary market countries. Returns are computed only after filtering 2025–2026; first missing return is never borrowed from 2024. Asian daily closes are previous completed markets at the morning issue, not fabricated same-day partial sessions.

The exact tested inputs are `global_us_r1, global_ndx_r1, global_russell_r1, global_japan_r1, global_hong_kong_r1, global_germany_r1, global_uk_r1, global_vix_r1`. The training median/scaler, active columns, coefficients, penalty and residual inflation are archived for each fitted law.

## Daily increments beyond price and current GIFT

| target | n | gain | early_gain | late_gain | CRPS_gain | accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| daily | 217 | -0.006360 | -0.005202 | -0.007793 | -0.000073 | 0.709677 |
| gap | 217 | -0.006393 | 0.002347 | -0.017205 | -0.000065 | 0.880184 |
| logrange | 217 | -0.003828 | -0.006646 | -0.000343 | -0.000040 | 1.000000 |
| logrv | 217 | -0.005137 | -0.003373 | -0.007318 | -3.3636e-07 | 1.000000 |
| regular | 217 | -0.000777 | 0.000653 | -0.002548 | -0.000034 | 0.539171 |

Positive gain favors the added group. Gap, regular and daily use Brier; log RV/log Range use squared log point error. CRPS is separately scored in the natural target units. Both comparison laws use identical dates and past-only fitting. The complete confirmation period is 2026-01-01 through 2026-11-17; earlier/later divide at July 1.

These individual-group 2026 rows are descriptive, with the registered development choice and its full reselection controls reported separately. A positive isolated cell cannot qualify a new model. 

Broader authentic-source tests:

| target | model | n | brier | correct | crps | primary_loss |
| --- | --- | --- | --- | --- | --- | --- |
| daily | control | 217 | 0.188501 | 0.737327 | 0.003978 | 0.188501 |
| daily | dated_weighted_breadth | 217 | 0.194058 | 0.705069 | 0.004076 | 0.194058 |
| daily | global_all_regions | 217 | 0.192981 | 0.709677 | 0.004050 | 0.192981 |
| gap | control | 217 | 0.085639 | 0.903226 | 0.001514 | 0.085639 |
| gap | dated_weighted_breadth | 217 | 0.088336 | 0.898618 | 0.001530 | 0.088336 |
| gap | global_all_regions | 217 | 0.088890 | 0.875576 | 0.001583 | 0.088890 |
| logrange | control | 217 | 0.000000 | 1.000000 | 0.002432 | 0.179120 |
| logrange | dated_weighted_breadth | 217 | 0.000000 | 1.000000 | 0.002425 | 0.179192 |
| logrange | global_all_regions | 217 | 0.000000 | 1.000000 | 0.002469 | 0.182586 |
| logrv | control | 217 | 0.000000 | 1.000000 | 0.000016 | 0.432265 |
| logrv | dated_weighted_breadth | 217 | 0.000000 | 1.000000 | 0.000016 | 0.422541 |
| logrv | global_all_regions | 217 | 0.000000 | 1.000000 | 0.000017 | 0.426549 |
| regular | control | 217 | 0.252205 | 0.511521 | 0.003904 | 0.252205 |
| regular | dated_weighted_breadth | 217 | 0.253262 | 0.506912 | 0.003907 | 0.253262 |
| regular | global_all_regions | 217 | 0.256769 | 0.516129 | 0.003969 | 0.256769 |

[All source codes, values and timing](database/global-all-series.csv.gz). Fixed regional averages preserve the multivariate context; countries and simulations are not additional independent Indian outcome dates.

[All group forecasts](models/groups-scores.csv.gz) · [development screen](development/group-summary.csv) · [matched candidate gates](evaluation/candidate-gates.csv).

All results are exposed historical research. No trade, operational forecast or model promotion is authorized by a score. [Research index](README.md).
