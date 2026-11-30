# V26 — Scheduled Market Structure Research

**Finding.** Schedule×position interactions have not established a robust incremental forecast. Monthly Brier0.210420398/CRPS0.022663472 are slightly better than the protected parent0.210495797/0.022751327, but21-session family intervals for the gains span[−0.012224,+0.012375] and[−0.000373,+0.000549];42-session intervals also span zero. The later monthly cohort is worse at0.256285900/0.027286095 versus0.248618199/0.026997607. Weekly interactions worsen Brier/CRPS to0.219149633/0.010126969 versus0.218097385/0.010115620. High-efficiency persistence is rare:17of217 monthly origins,including11downward and6upward origins,with overlapping outcomes rather than17independent episodes. Calendar/position interactions cannot be credited with a stable directional mechanism on these data.

The small scheduled-structure track did not assume institutional flows or forecast event outcomes. Four fixed regularized designs compare ordinary calendar controls, calendar plus positioning, additive announced schedules, and four explicit schedule×position interactions. Endpoint corrections preserve all265 weekly/217 monthly origins and their complete protected V23 laws; the first insufficient-history cases remain exact parent fallbacks. This is exposed-history research, not a new independent test.

| horizon | model | n | active | brier | crps | auc | coverage80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | ordinary_calendar | 265 | 227 | 0.218644 | 0.010132 | 0.696783 | 0.822642 |
| 5 | ordinary_position | 265 | 227 | 0.218070 | 0.010113 | 0.698574 | 0.818868 |
| 5 | protected_parent | 265 | 0 | 0.218097 | 0.010116 | 0.703540 | 0.822642 |
| 5 | schedule_additive | 265 | 227 | 0.218401 | 0.010112 | 0.698978 | 0.815094 |
| 5 | schedule_position_interaction | 265 | 227 | 0.219242 | 0.010129 | 0.698285 | 0.818868 |
| 21 | ordinary_calendar | 217 | 163 | 0.218775 | 0.023003 | 0.745729 | 0.709677 |
| 21 | ordinary_position | 217 | 163 | 0.213444 | 0.022785 | 0.772606 | 0.714286 |
| 21 | protected_parent | 217 | 0 | 0.210496 | 0.022751 | 0.790035 | 0.723502 |
| 21 | schedule_additive | 217 | 163 | 0.211786 | 0.022728 | 0.774202 | 0.718894 |
| 21 | schedule_position_interaction | 217 | 163 | 0.210420 | 0.022663 | 0.781536 | 0.723502 |

The scheduled corpus preserves1839 exchange earnings-board records with the original publication-delay guards, revisions and cancellations. Dated policy metadata includes27 RBI/Fed schedule rows; the pre-2025 Fed publication is a calendar announcement, never a pre-2025 market observation or fitted state. Only schedules public by the08:55 snapshot enter; timed policy statements must occur by the final target's15:30NSEclose, while date-only board meetings are labeled scheduled-date overlaps rather than precise result-release impacts. Current facts about expiry weekdays are never imposed retrospectively: front expiry/roll comes from the strictly earlier recorded exchange contract state. V26 improves V18's business-weekday end approximation by using the as-announced exchange-session calendar, while retaining the original realized evaluation target separately. There are39 announced-versus-final target-end differences in the full feature grid, explicitly recorded; no future calendar amendment is inserted at origin. The initial endday23:59policy-window implementation and its results are withdrawn and preserved under scheduled-first-pass-endday-policy-hours; correcting the target-close cutoff does not change model designs,penalties or search scope.

Directional persistence is a distinct marginal outcome: efficiency≥0.5, with separate upward/downward terminal signs. These probabilities do not claim a coherent joint path law or establish the direction of an otherwise forecast persistent trend.

| horizon | event | model | n | brier | log_loss | predicted | actual_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | high_efficiency | ordinary_calendar | 265 | 0.254566 | 0.704731 | 0.409120 | 0.426415 |
| 5 | high_efficiency | ordinary_position | 265 | 0.257672 | 0.711655 | 0.409405 | 0.426415 |
| 5 | high_efficiency | schedule_additive | 265 | 0.259330 | 0.715899 | 0.407793 | 0.426415 |
| 5 | high_efficiency | schedule_position_interaction | 265 | 0.262272 | 0.722876 | 0.407572 | 0.426415 |
| 5 | persistent_down | ordinary_calendar | 265 | 0.183768 | 0.564071 | 0.201904 | 0.218868 |
| 5 | persistent_down | ordinary_position | 265 | 0.184398 | 0.564321 | 0.204151 | 0.218868 |
| 5 | persistent_down | schedule_additive | 265 | 0.182765 | 0.559038 | 0.201763 | 0.218868 |
| 5 | persistent_down | schedule_position_interaction | 265 | 0.182087 | 0.554766 | 0.204589 | 0.218868 |
| 5 | persistent_up | ordinary_calendar | 265 | 0.181913 | 0.555522 | 0.232003 | 0.207547 |
| 5 | persistent_up | ordinary_position | 265 | 0.181967 | 0.555928 | 0.230044 | 0.207547 |
| 5 | persistent_up | schedule_additive | 265 | 0.182028 | 0.557176 | 0.230732 | 0.207547 |
| 5 | persistent_up | schedule_position_interaction | 265 | 0.183561 | 0.562261 | 0.227714 | 0.207547 |
| 21 | high_efficiency | ordinary_calendar | 217 | 0.098579 | 0.379701 | 0.077047 | 0.078341 |
| 21 | high_efficiency | ordinary_position | 217 | 0.098415 | 0.370875 | 0.075245 | 0.078341 |
| 21 | high_efficiency | schedule_additive | 217 | 0.098652 | 0.369694 | 0.074511 | 0.078341 |
| 21 | high_efficiency | schedule_position_interaction | 217 | 0.098532 | 0.367133 | 0.075513 | 0.078341 |
| 21 | persistent_down | ordinary_calendar | 217 | 0.075737 | 0.314676 | 0.077047 | 0.050691 |
| 21 | persistent_down | ordinary_position | 217 | 0.075302 | 0.304066 | 0.075245 | 0.050691 |
| 21 | persistent_down | schedule_additive | 217 | 0.075040 | 0.299417 | 0.074511 | 0.050691 |
| 21 | persistent_down | schedule_position_interaction | 217 | 0.074734 | 0.295443 | 0.075513 | 0.050691 |
| 21 | persistent_up | ordinary_calendar | 217 | 0.053064 | 0.215209 | 0.068428 | 0.027650 |
| 21 | persistent_up | ordinary_position | 217 | 0.053065 | 0.215234 | 0.068453 | 0.027650 |
| 21 | persistent_up | schedule_additive | 217 | 0.053063 | 0.215176 | 0.068396 | 0.027650 |
| 21 | persistent_up | schedule_position_interaction | 217 | 0.053065 | 0.215234 | 0.068453 | 0.027650 |

V18 already tested schedule-conditioned risk and failed: weekly scheduled-risk expansion Brier0.158265 was worse than the protected IV/RV0.152707; monthly scheduled-risk Brier0.273720 was also weak. V26's incremental question is the schedule×position interaction and subsequent persistence, not the novelty of a calendar feature. All21/42-session dependent family intervals and earlier/later scores remain available; a favorable selected point estimate cannot remove the short two-year/11-monthly-disjoint-window limitation. Exact index-change announcement histories, actual passive rebalance quantities and full historical institutional roll-flow schedules remain unavailable. Generic index-review rules and known month/quarter boundaries do not establish the direction or size of flows. Annual seasonality is not searched.

[As-of features](scheduled/asof-schedule-features.csv.gz) · [Endpoint scores](scheduled/endpoint-summary.csv) · [Complete endpoint laws](scheduled/endpoint-laws.npz) · [Persistence scores](scheduled/persistence-summary.csv) · [Dependent intervals](scheduled/paired-family-intervals.csv) · [Fitted states](scheduled/fitted-states.json.gz) · [Source and guard verification](scheduled/verification.json).

Calendar coverage exception: the inherited as-announced helper does not represent the observed2025-02-01 special Budget session. The930-row exposure grid therefore covers465of466 observed origins at two horizons. That omitted warm-up date precedes every original weekly/monthly evaluation origin; all265/217 requested origins are present in the fitted/scored study. Every461/445 finite official path is nevertheless retained in the separate all-observed geometry database. We do not invent an unverified special-session announcement or fill this date with zero schedule exposure.
