# V26 — Scheduled Market Structure Research

The small scheduled-structure track did not assume institutional flows or forecast event outcomes. Four fixed regularized designs compare ordinary calendar controls, calendar plus positioning, additive announced schedules, and four explicit schedule×position interactions. Endpoint corrections preserve all265 weekly/217 monthly origins and their complete protected V23 laws; the first insufficient-history cases remain exact parent fallbacks. This is exposed-history research, not a new independent test.

| horizon | model | n | active | brier | crps | auc | coverage80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | ordinary_calendar | 265 | 227 | 0.218644 | 0.010132 | 0.696783 | 0.822642 |
| 5 | ordinary_position | 265 | 227 | 0.218070 | 0.010113 | 0.698574 | 0.818868 |
| 5 | protected_parent | 265 | 0 | 0.218097 | 0.010116 | 0.703540 | 0.822642 |
| 5 | schedule_additive | 265 | 227 | 0.218354 | 0.010112 | 0.699036 | 0.815094 |
| 5 | schedule_position_interaction | 265 | 227 | 0.219150 | 0.010127 | 0.699267 | 0.818868 |
| 21 | ordinary_calendar | 217 | 163 | 0.218775 | 0.023003 | 0.745729 | 0.709677 |
| 21 | ordinary_position | 217 | 163 | 0.213444 | 0.022785 | 0.772606 | 0.714286 |
| 21 | protected_parent | 217 | 0 | 0.210496 | 0.022751 | 0.790035 | 0.723502 |
| 21 | schedule_additive | 217 | 163 | 0.211216 | 0.022709 | 0.778171 | 0.718894 |
| 21 | schedule_position_interaction | 217 | 163 | 0.209741 | 0.022641 | 0.783607 | 0.723502 |

The scheduled corpus preserves1839 exchange earnings-board records with the original publication-delay guards, revisions and cancellations. Dated policy metadata includes27 RBI/Fed schedule rows; the pre-2025 Fed publication is a calendar announcement, never a pre-2025 market observation or fitted state. Only schedules public by the08:55 snapshot enter. Current facts about expiry weekdays are never imposed retrospectively: front expiry/roll comes from the strictly earlier recorded exchange contract state. V26 improves V18's business-weekday end approximation by using the as-announced exchange-session calendar, while retaining the original realized evaluation target separately. There are39 announced-versus-final target-end differences in the full feature grid, explicitly recorded; no future calendar amendment is inserted at origin.

Directional persistence is a distinct marginal outcome: efficiency≥0.5, with separate upward/downward terminal signs. These probabilities do not claim a coherent joint path law or establish the direction of an otherwise forecast persistent trend.

| horizon | event | model | n | brier | log_loss | predicted | actual_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | high_efficiency | ordinary_calendar | 265 | 0.254566 | 0.704731 | 0.409120 | 0.426415 |
| 5 | high_efficiency | ordinary_position | 265 | 0.257672 | 0.711655 | 0.409405 | 0.426415 |
| 5 | high_efficiency | schedule_additive | 265 | 0.259032 | 0.715295 | 0.407587 | 0.426415 |
| 5 | high_efficiency | schedule_position_interaction | 265 | 0.261463 | 0.721244 | 0.407723 | 0.426415 |
| 5 | persistent_down | ordinary_calendar | 265 | 0.183768 | 0.564071 | 0.201904 | 0.218868 |
| 5 | persistent_down | ordinary_position | 265 | 0.184398 | 0.564321 | 0.204151 | 0.218868 |
| 5 | persistent_down | schedule_additive | 265 | 0.182568 | 0.558637 | 0.201408 | 0.218868 |
| 5 | persistent_down | schedule_position_interaction | 265 | 0.182001 | 0.554634 | 0.204160 | 0.218868 |
| 5 | persistent_up | ordinary_calendar | 265 | 0.181913 | 0.555522 | 0.232003 | 0.207547 |
| 5 | persistent_up | ordinary_position | 265 | 0.181967 | 0.555928 | 0.230044 | 0.207547 |
| 5 | persistent_up | schedule_additive | 265 | 0.182105 | 0.557456 | 0.230877 | 0.207547 |
| 5 | persistent_up | schedule_position_interaction | 265 | 0.183312 | 0.561522 | 0.228289 | 0.207547 |
| 21 | high_efficiency | ordinary_calendar | 217 | 0.098579 | 0.379701 | 0.077047 | 0.078341 |
| 21 | high_efficiency | ordinary_position | 217 | 0.098415 | 0.370875 | 0.075245 | 0.078341 |
| 21 | high_efficiency | schedule_additive | 217 | 0.098603 | 0.369149 | 0.074509 | 0.078341 |
| 21 | high_efficiency | schedule_position_interaction | 217 | 0.098480 | 0.366502 | 0.075470 | 0.078341 |
| 21 | persistent_down | ordinary_calendar | 217 | 0.075737 | 0.314676 | 0.077047 | 0.050691 |
| 21 | persistent_down | ordinary_position | 217 | 0.075302 | 0.304066 | 0.075245 | 0.050691 |
| 21 | persistent_down | schedule_additive | 217 | 0.075031 | 0.299165 | 0.074509 | 0.050691 |
| 21 | persistent_down | schedule_position_interaction | 217 | 0.074718 | 0.295083 | 0.075470 | 0.050691 |
| 21 | persistent_up | ordinary_calendar | 217 | 0.053064 | 0.215209 | 0.068428 | 0.027650 |
| 21 | persistent_up | ordinary_position | 217 | 0.053065 | 0.215234 | 0.068453 | 0.027650 |
| 21 | persistent_up | schedule_additive | 217 | 0.053063 | 0.215177 | 0.068396 | 0.027650 |
| 21 | persistent_up | schedule_position_interaction | 217 | 0.053065 | 0.215234 | 0.068453 | 0.027650 |

V18 already tested schedule-conditioned risk and failed: weekly scheduled-risk expansion Brier0.158265 was worse than the protected IV/RV0.152707; monthly scheduled-risk Brier0.273720 was also weak. V26's incremental question is the schedule×position interaction and subsequent persistence, not the novelty of a calendar feature. All21/42-session dependent family intervals and earlier/later scores remain available; a favorable selected point estimate cannot remove the short two-year/11-monthly-disjoint-window limitation. Exact index-change announcement histories, actual passive rebalance quantities and full historical institutional roll-flow schedules remain unavailable. Generic index-review rules and known month/quarter boundaries do not establish the direction or size of flows. Annual seasonality is not searched.

[As-of features](scheduled/asof-schedule-features.csv.gz) · [Endpoint scores](scheduled/endpoint-summary.csv) · [Complete endpoint laws](scheduled/endpoint-laws.npz) · [Persistence scores](scheduled/persistence-summary.csv) · [Dependent intervals](scheduled/paired-family-intervals.csv) · [Fitted states](scheduled/fitted-states.json.gz) · [Source and guard verification](scheduled/verification.json).
