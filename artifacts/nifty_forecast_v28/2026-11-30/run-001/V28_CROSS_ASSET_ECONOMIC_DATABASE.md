# V28 — Cross Asset Economic Database

## Executive Summary

The preserved harvest contains **42,716 market rows**, 42,200 inside the freeze and 516 separately classified after it, across 98 inventory entries including events and failed requests. Primary forecasting uses **30 market series on 466 NIFTY sessions**, selected for explicit economic mechanisms. There are 278 hash-verified saved source payloads, not that many independent economic observations.

Every forecasting join is an as-of join to **08:55 IST**, before the original 09:10 issue clock; there are 13,927 verified eligible source/date joins. Missing values are not zero; stale observations beyond 10 calendar days become missing and any model imputation uses training-only medians. The original populations and November 17 freeze remain unchanged. [Primary source inventory](database/primary-source-inventory.csv), [all source definitions/units/currency/coverage/revisions/roll conventions](../../2026-11-26/run-001/database/source-inventory.csv), [availability casebook](database/availability-casebook.csv.gz).

| series | category | provider | units | n_frozen | n_post_freeze | status |
|---|---|---|---|---|---|---|
| us_tbill13w_yield | rates | yahoo | percent | 471 | 6 | ok |
| us_5y_yield | rates | yahoo | percent | 471 | 6 | ok |
| us_10y_yield | rates | yahoo | percent | 471 | 6 | ok |
| us_30y_yield | rates | yahoo | percent | 471 | 6 | ok |
| usdinr | fx | yahoo | INR per USD | 485 | 6 | ok |
| dxy | fx | yahoo | index points | 473 | 6 | ok |
| usdjpy | fx | yahoo | JPY per USD | 485 | 6 | ok |
| usdcnh | fx | yahoo | CNH per USD | 0 | 0 | failed |
| eurusd | fx | yahoo | USD per EUR | 485 | 6 | ok |
| usdkrw | fx | yahoo | KRW per USD | 485 | 6 | ok |
| usdidr | fx | yahoo | IDR per USD | 485 | 6 | ok |
| usdbrl | fx | yahoo | BRL per USD | 485 | 6 | ok |
| usdcny | fx | yahoo | CNY per USD | 485 | 6 | ok |
| brent_front | commodity | yahoo | USD per barrel | 473 | 6 | ok |
| wti_front | commodity | yahoo | USD per barrel | 473 | 6 | ok |
| gold_front | commodity | yahoo | USD per troy ounce | 473 | 6 | ok |
| silver_front | commodity | yahoo | USD per troy ounce | 473 | 6 | ok |
| copper_front | commodity | yahoo | USD per pound | 473 | 6 | ok |
| natgas_front | commodity | yahoo | USD per MMBtu | 473 | 6 | ok |
| aluminum_front | commodity | yahoo | USD per metric ton | 472 | 6 | ok |
| vix | global_conditions | yahoo | index points | 473 | 6 | ok |
| move | global_conditions | yahoo | index points | 467 | 6 | partial |
| ovx | global_conditions | yahoo | index points | 471 | 6 | ok |
| gvz | global_conditions | yahoo | index points | 471 | 6 | ok |
| vxeem | global_conditions | yahoo | index points | 0 | 1 | partial |
| eem | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| emb | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| hyg | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| lqd | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| tlt | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| ief | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| shy | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| spy | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| inda | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| spx | global_conditions | yahoo | index points | 471 | 6 | ok |
| ndx | global_conditions | yahoo | index points | 471 | 6 | ok |
| nikkei225 | global_conditions | yahoo | index points | 455 | 5 | ok |
| hangseng | global_conditions | yahoo | index points | 462 | 6 | ok |
| xle | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| xlf | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| xlk | global_conditions | yahoo | USD per share | 471 | 6 | ok |
| nse_nifty_50 | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_bank | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_fin_service | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_it | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_energy | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_oil_gas | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_metal | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_fmcg | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_pharma | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_auto | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_realty | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_infra | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_commodities | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_psu_bank | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_pvt_bank | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_midcap_100 | india_equity | upstox | index points | 466 | 6 | ok |
| nse_nifty_smallcap_100 | india_equity | upstox | index points | 466 | 6 | ok |
| nse_india_vix | india_equity | upstox | index points (annualised implied vol %) | 466 | 6 | ok |
| nse_nifty_gs_10yr | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_10yr_clean | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_4_8yr | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_8_13yr | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_11_15yr | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_15yr_plus | india_bonds | upstox | index points | 466 | 6 | ok |
| nse_nifty_gs_composite | india_bonds | upstox | index points | 466 | 6 | ok |
| etf_setf10gilt | india_bonds | upstox | INR per unit | 466 | 6 | ok |
| etf_ltgiltbees | india_bonds | upstox | INR per unit | 466 | 6 | ok |
| etf_gilt5ybees | india_bonds | upstox | INR per unit | 466 | 6 | ok |
| fred_dgs3mo | rates | fred | percent | 469 | 5 | ok |
| fred_dgs2 | rates | fred | percent | 469 | 5 | ok |
| fred_dgs10 | rates | fred | percent | 469 | 5 | ok |
| fred_dgs30 | rates | fred | percent | 469 | 5 | ok |
| fred_t10y2y | rates | fred | percentage points | 469 | 6 | ok |
| fred_t10y3m | rates | fred | percentage points | 469 | 6 | ok |
| fred_dff | rates | fred | percent | 686 | 7 | ok |
| fred_sofr | rates | fred | percent | 468 | 5 | ok |
| fred_dfedtaru | policy | fred | percent | 686 | 9 | ok |
| fred_dfedtarl | policy | fred | percent | 686 | 9 | ok |
| fred_dexinus | fx | fred | INR per USD | 470 | 3 | ok |
| fred_dtwexbgs | fx | fred | index | 470 | 3 | ok |
| fred_dcoilbrenteu | commodity | fred | USD per barrel | 476 | 5 | ok |
| fred_dcoilwtico | commodity | fred | USD per barrel | 469 | 5 | ok |
| fred_bamlh0a0hym2 | global_conditions | fred | percent | 492 | 5 | ok |
| fred_bamlc0a0cm | global_conditions | fred | percent | 492 | 5 | ok |
| fred_bamlemcbpioas | global_conditions | fred | percent | 492 | 5 | ok |
| fred_vixcls | global_conditions | fred | index points | 485 | 5 | ok |
| fred_ovxcls | global_conditions | fred | index points | 471 | 5 | ok |
| fred_gvzcls | global_conditions | fred | index points | 471 | 5 | ok |
| fred_vxeemcls | global_conditions | fred | index points | 471 | 5 | ok |
| fred_nfci | global_conditions | fred | index (std units) | 98 | 1 | ok |
| event_us_cpi_first | policy | V20 (FRASER BLS PDFs) | — | 21 | 0 | ok |
| event_us_employment | policy | bls.gov | — | 0 | 0 | failed |
| event_rbi_policy | policy | rbi.org.in | — | 11 | 0 | ok |
| event_fomc_decision | policy | federalreserve.gov | — | 15 | 0 | ok |
| event_india_union_budget | policy | NSE session list (V27) + indiabudget.gov.in | — | 2 | 0 | ok |
| event_india_cpi | policy | mospi.gov.in | — | 19 | 0 | ok |
| event_india_gdp | policy | mospi.gov.in | — | 4 | 0 | ok |

Indian gilt indices and ETFs are **price or total-return proxies, not observed sovereign yields or yield-curve levels**. The 10-year clean-price index is a clean-price return series; the other fixed-income index returns can include coupon accrual. See [NSE methodology](https://www.niftyindices.com/Methodology/Method_Nifty_10_yr_Benchmark_G-Sec%28Clean_Price%29.pdf) and [NSE historical-data definitions](https://niftyindices.com/reports/historical-data). A duration-price spread is never called an Indian yield-curve slope.

H.15 is officially released at 16:15 ET on business days; the inherited next-US-business-day 18:00 ET rule is a **conservative availability assumption**, not its publication time. [Federal Reserve release](https://www.federalreserve.gov/releases/h15/), [release calendar](https://www.federalreserve.gov/data/releaseschedule.htm). Yield histories are current-vintage market observations with prior-cache agreement, not reconstructed old provider-receipt vintages. This limitation remains beside interpretation.

Revised ICE OAS, NFCI and macro level series without historical vintages are excluded from primary forecasts. No authentic historical consensus, OIS/forward policy-expectation curve, precise firm import/export exposure, direct Indian yield curve, complete first-release PMI/trade/IIP panel or reliable US-employment calendar was recovered in the source packet. USD/CNH failed. These gaps are unavailable evidence, not zero measurements. Missing CPI/GDP documents and BLS403 are retained in the acquisition receipt.

Commodity fronts use undisclosed vendor roll rules and may contain roll discontinuities. They are **contract-chain price proxies**, not clean spot shocks. The legacy full-sample roll_flag is diagnostic only and is never a predictor. The primary market histories were retrieved retrospectively; assumed historical availability does not establish actual old downloads. Fresh completed cash data through Nov 27 are captured [separately](post_freeze/receipt.json); none enters historical fits.
