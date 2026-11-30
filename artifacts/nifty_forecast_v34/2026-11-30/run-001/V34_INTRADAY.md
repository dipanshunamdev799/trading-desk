# NIFTY V34 — Multi-horizon intraday direction

No horizon is established as reliably predictable after the market opens.

Decision clocks are 09:25,09:40,10:05,10:20,11:00,11:30,12:30,13:30,14:00,14:30 and 15:00IST. Fixed future horizons are 5,15,30,60,90 and 120 minutes, plus remaining to official close. A fixed interval starts at the cash minute close stamped exactly at issue and ends Hminutes later; this start is an outcome label and is never an input. The latest input close is issue minus 60 seconds. Bufferedmark-to-end and the elapsed-but-unreported minute are separately fitted targets. Neither is silently called the same physical future return.

At the requested 5 minute-aligned clocks and actual session grids, the next fully future completed 5 minute-bar return is exactly the fixedH5 label. Its alias is audited and is not counted twice. This differs from the elapsed minute awaiting publication. No interval extends beyond its actual session end. Fixed-H targets use the cash minute close even at 15:30; remaining targets use the official daily close and may contain a closing reconciliation. Prior-only monthly models fit at the first eligible date with 40 mature distinct days; allcases of a training date jointly carry weight 1. The 16 primary cells use 09:25/10:20/12:30/14:00 and 15/30/60/remaining.

| horizon | model | brier | correct | crps | logloss |
| --- | --- | --- | --- | --- | --- |
| 0 | combination | 0.253939 | 0.509259 | 0.002744 | 0.701374 |
| 0 | control | 0.253266 | 0.487269 | 0.002728 | 0.699759 |
| 0 | neutral | 0.250000 | 0.516204 | 0.002767 | 0.693147 |
| 15 | combination | 0.251911 | 0.517361 | 0.000701 | 0.697078 |
| 15 | control | 0.252602 | 0.483796 | 0.000703 | 0.698321 |
| 15 | neutral | 0.250000 | 0.487269 | 0.000714 | 0.693147 |
| 30 | combination | 0.253961 | 0.495370 | 0.000943 | 0.701383 |
| 30 | control | 0.252688 | 0.501157 | 0.000942 | 0.698653 |
| 30 | neutral | 0.250000 | 0.506944 | 0.000957 | 0.693147 |
| 60 | combination | 0.257622 | 0.497685 | 0.001323 | 0.708994 |
| 60 | control | 0.254641 | 0.494213 | 0.001318 | 0.702618 |
| 60 | neutral | 0.250000 | 0.509259 | 0.001335 | 0.693147 |

On these common clocks, selected-combination Brier is 0.251911 for 15 minutes, 0.253961 for 30,0.257622 for 60 and 0.253939 forremaining. Fifteen minutes looks best among those four combination aggregates, but still loses to neutral 0.25. Choosing a different best clock after viewing the table is not a new validated edge. Extra 5/90/120 minute cells remain exploratory.

![Forecast clocks](figures/forecast-clock-map.png)

[All-clock leaderboard](evidence/all-clock-leaderboard.csv) · [Separate buffered/elapsed targets](evidence/secondary-control-summary.csv) · [Matched common clocks](evidence/common-clock-horizons.csv)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
