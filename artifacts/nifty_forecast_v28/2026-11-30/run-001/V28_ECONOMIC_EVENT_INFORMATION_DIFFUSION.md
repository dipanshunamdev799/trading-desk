# V28 — Economic Event Information Diffusion

## Executive Summary

The source packet authenticates 72 released/decided announcements by the freeze;70 have at least one completed post-response target, on 64 distinct reacting decision dates. Family counts in the analyzed response table are {'fomc_decision': 15, 'india_cpi': 18, 'india_gdp': 4, 'india_union_budget': 2, 'rbi_policy': 11, 'us_cpi_first': 20}. GDP has 4 episodes and Budget 2; these cannot support elaborate separate event models. Event rows sharing a market date are not independent observations.

| horizon | model | n_announcements | n_dates | brier | crps | mae | cover80 | width80 |
|---|---|---|---|---|---|---|---|---|
| 5 | cross_asset_response | 55 | 52 | 0.260573 | 0.010872 | 0.014700 | 0.854545 | 0.062014 |
| 5 | reaction_only | 55 | 52 | 0.264092 | 0.010799 | 0.014738 | 0.872727 | 0.059848 |
| 21 | cross_asset_response | 53 | 50 | 0.252993 | 0.022983 | 0.028729 | 0.830189 | 0.108045 |
| 21 | reaction_only | 53 | 50 | 0.257591 | 0.022902 | 0.028986 | 0.811321 | 0.105544 |

The first cash session whose close is at least 15 minutes after publication is the reacting session; forecasts begin the following morning. RBI/CPI/GDP publication assumptions remain in source metadata; FOMC night releases never borrow an earlier Indian close as a reaction. A full reacting cash session and accompanying next-as-of FX/yield/oil changes are observable responses, **not an isolated high-frequency announcement effect**. Other news can affect them.

Adding cross-asset responses lowers pooled event Brier but slightly worsens CRPS at both horizons; this is not a complete-law improvement. These auxiliary event populations differ from 265/217 core origins. Exact protected-parent comparisons are supplied only on the intersection. Intervals aggregate duplicate announcements to one decision-date loss before resampling.

| horizon | model | metric | n | gain | lower_b21 | upper_b21 | lower_b42 | upper_b42 |
|---|---|---|---|---|---|---|---|---|
| 5 | cross_asset_response | brier | 52 | 0.003549 | -0.002986 | 0.010512 | -0.000588 | 0.007671 |
| 5 | cross_asset_response | crps | 52 | -0.000078 | -0.000300 | 0.000144 | -0.000240 | 0.000093 |
| 21 | cross_asset_response | brier | 50 | 0.003664 | -0.004126 | 0.010814 | -0.000835 | 0.008160 |
| 21 | cross_asset_response | crps | 50 | -0.000139 | -0.000721 | 0.000382 | -0.000498 | 0.000205 |

First-release values and policy changes are retained, but consensus surprises are unavailable. [All dated responses and documents](events/response-cases.csv), [forecast laws and parameters](events/fitted-states.json), [matched parent subset](events/matched-parent-cases.csv), [source coverage/time gate](events/receipt.json).
