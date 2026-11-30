# NIFTY V33 — Daily NIFTY research findings

**No new candidate qualifies: 0 of 72 primary cells pass every requirement.** The clearest historical information concerns the opening gap. Predicting the market's movement after the open remains much harder.

The frozen dataset contains **466 sessions from January 1, 2025 through November 17, 2026**. The larger daily population provides 425 full-daily forecast origins at 08:55, including 217 confirmation dates in 2026. Intraday confirmation has 216 dates with complete regular-session minute data. All these observations are research-exposed; none is independent prospective validation.

| Task | Model or reference | Cases | Accuracy | Brier |
| --- | --- | --- | --- | --- |
| Original opening gap, 08:55 | Exact protected V16 GIFT | 248 | 88.71% | 0.100841 |
| Opening gap, 08:55 | Price + GIFT control | 217 | 90.32% | 0.085639 |
| Full daily direction, 08:55 | Price + GIFT control | 217 | 73.73% | 0.188501 |
| Regular-session direction | Simple price model | 217 | 52.53% | 0.249407 |
| Full-day direction at 15:00 | Selected ridge | 216 | 94.91% | 0.041739 |
| Unknown remaining direction at 15:00 | Best single group | 216 | 56.48% | 0.250286 |

The two opening rows use different dates and recipes. They are not a prospective before-and-after comparison. At 15:00, most of the daily return is already observed. The 94.91% full-day accuracy does not apply to the unknown 31-minute buffered suffix; its Brier score remains close to the neutral 0.25 benchmark.

The main findings are:

- **Technical additions did not help daily direction.** The development-selected technical head worsens 2026 daily Brier from 0.188501 to 0.196651 and accuracy from 73.73% to 69.59%.
- **Seven-session GIFT history has a risk nuance.** On 171 strictly observed dates, some weights improve RV point forecasts over a latest-GIFT-only model. The best weighted loss, 0.364913, still trails HAR's 0.263601 on those exact dates. No directional replacement qualifies.
- **Options expiry matters.** There are 99 expiry-day source rows; 98 precede an in-scope next forecast. They are lagged activity, not live OI walls. After reconstructing the next live expiry, OI-peak event Brier improves only from 0.081129 to 0.080490 on 423 events. Both 21- and 42-session block intervals include zero.
- **Risk forecasts show more promise than new direction indicators.** Some HF/IV combinations improve over the compact control. Stronger HAR and other comparisons, practical thresholds, calibration or uncertainty requirements still block qualification.

The archive contains **18 fixed feature heads**, five GIFT history schemes, 52 valid foreign daily series, and 22 dated constituent snapshots supporting 438 sessions of weighted contribution proxies. It retains **380,311 main forecast distributions**, **5,040 coherent joint laws**, **1,290,240 scenario atoms**, 12 historical examples, and 99 worlds that repeat the implemented feature/model selection. Simulation atoms do not add independent market observations.

All **42,893 predecessor files** hash-match their recorded inputs. Weekly and monthly references remain unchanged. No credential was read, no market-data API called, no operational forecast issued, and no scheduler configuration changed.

![Daily versus unknown direction](figures/clock-direction.png)

![Feature-family evidence](figures/feature-groups.png)

[All 23 answers](V33_CONCLUSIONS.md) · [Complete leaderboard](V33_LEADERBOARD.md) · [Candidate gates](V33_CANDIDATES.md) · [Availability and limitations](V33_AVAILABILITY.md) · [Null methodology](V33_NULLS.md) · [Protocol deviations](audit/protocol-deviations.json) · [Research index](README.md).
