# V28 — Economic Shock And Expectation Database

## Executive Summary

V28 separates levels, 1/5/21 session changes, standardized changes, persistent conditions and **statistical innovations**. It does not estimate the market's actual expectation. Every AR1 expectation, scaling median/SD, principal-component loading and forecast coefficient uses earlier eligible observations. The database contains 62 stored feature columns; each model uses a small predefined subset rather than all columns.

| feature | definition |
|---|---|
| oil_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| oil_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| oil_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| oil_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| oil_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| oil_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| inr_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| inr_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| inr_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| inr_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| inr_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| inr_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| dollar_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| dollar_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| dollar_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| dollar_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| dollar_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| dollar_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| copper_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| copper_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| copper_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| copper_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| copper_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| copper_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| gold_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| gold_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| gold_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| gold_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| gold_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| gold_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| rate_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| rate_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| rate_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| rate_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| rate_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| rate_standard_change | Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator. |
| curve_level | Known market level: logged price for price series; percent/percentage-point level for yields/curve. |
| curve_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| gilt_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| gilt_duration_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| energy_fin_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| fin_it_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| metal_defensive_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| em_relative_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| credit_etf_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| vix_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| industrial_innov | Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise. |
| risk_disagreement | Explicit as-of transformation in database_20261130.py |
| global_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| global_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| tech_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| domestic_d1 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| domestic_d5 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| domestic_d21 | 1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions. |
| position | Explicit as-of transformation in database_20261130.py |
| log_daily_sigma | Explicit as-of transformation in database_20261130.py |
| iv | Explicit as-of transformation in database_20261130.py |
| prior_hf | Explicit as-of transformation in database_20261130.py |
| oil_fx_product | One predefined product of prequential standardized innovations; no arbitrary interaction search. |
| rates_fin_product | One predefined product of prequential standardized innovations; no arbitrary interaction search. |
| dollar_em_product | One predefined product of prequential standardized innovations; no arbitrary interaction search. |
| copper_lead_product | One predefined product of prequential standardized innovations; no arbitrary interaction search. |

Known-price levels are reconstructed at 08:55. New prices after that cutoff cannot enter that origin. The AR1 residual is a statistical forecasting error, not a CPI/FOMC/market-consensus surprise. Official first-release values and policy decisions remain separate event records and are used only after publication; headline releases themselves are not added to a revised macro panel. Historical consensus is unavailable. [Feature code and source definitions](code_snapshot/database_20261130.py), [feature values](database/features.csv), [availability](database/availability-casebook.csv.gz), [event receipts](database/authenticated-events.csv).
