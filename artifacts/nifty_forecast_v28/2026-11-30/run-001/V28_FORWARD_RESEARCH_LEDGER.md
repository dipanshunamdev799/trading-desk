# V28 forward research ledger — November 30, 2026

Audit 2026-11-30T08:06:32.927561+00:00. **17 original issue records remain exact, 0 new issues, 2 unchanged V5 settlement overlays, 13 original records pending, 0 orders.** V28 performs read-only verification and keeps every prior law, timestamp, probability and native/late classification. The old V28 acquisition run and all V1–V27 artifacts remain unchanged.

| # | Original identity | Horizon | Final target | Original classification | Current disposition |
|---:|---|---:|---|---|---|
| 1 | `V4/2026-11-17\|LATE_DIAGNOSTIC` | 21 | 2026-12-17 | prospective before endpoint; late first-session diagnostic | Pending original target 18:00 IST guard |
| 2 | `V4/2026-11-17\|LATE_DIAGNOSTIC` | 5 | 2026-11-25 | prospective before endpoint; late first-session diagnostic | Original resolved row preserved exactly |
| 3 | `V5/h5-L01` | 5 | 2026-11-26 | forward experimental before first target session | Resolved in unchanged V27 append-only overlay |
| 4 | `V5/h5-I03_nosize` | 5 | 2026-11-26 | forward experimental before first target session | Resolved in unchanged V27 append-only overlay |
| 5 | `V5/h21-E00` | 21 | 2026-12-18 | forward experimental before first target session | Pending original target 18:00 IST guard |
| 6 | `V5/h21-I01_legacy` | 21 | 2026-12-18 | forward experimental before first target session | Pending original target 18:00 IST guard |
| 7 | `V19/monthly_neutral_reference` | 21 | 2026-12-24 | prospective research reference | Pending original target 18:00 IST guard |
| 8 | `V19/cash_close_GJR_risk` | 5 | 2026-12-02 | prospective research reference | Pending original target 18:00 IST guard |
| 9 | `V19/cash_close_GJR_risk` | 21 | 2026-12-24 | prospective research reference | Pending original target 18:00 IST guard |
| 10 | `V20/weekly_symmetric` | 5 | 2026-12-02 | prospective research at cash-close/evening clock | Pending original target 18:00 IST guard |
| 11 | `V20/monthly_student_t_egarch_expansion` | 21 | 2026-12-24 | prospective research at cash-close/evening clock | Pending original target 18:00 IST guard |
| 12 | `V20/cash_close_ATM_IV` | 5 | 2026-12-02 | prospective research at cash-close/evening clock | Pending original target 18:00 IST guard |
| 13 | `V20/cash_close_IV_RV_blend` | 5 | 2026-12-02 | prospective research at cash-close/evening clock | Pending original target 18:00 IST guard |
| 14 | `V23-issued/V22_architecture_india_monthly_path` | 21 | 2026-12-24 | prospective path forecast with V22 analogue shape and frozen V19 forward GJR anchor | Pending original target 18:00 IST guard |
| 15 | `V23-issued/V22_architecture_mixed_monthly_path` | 21 | 2026-12-24 | prospective path forecast with V22 analogue shape and frozen V19 forward GJR anchor | Pending original target 18:00 IST guard |
| 16 | `V23-issued/V14_GJR_state_continuation_risk_21` | 21 | 2026-12-24 | prospective close-risk reference with the verified V14 GJR state and frozen Student-t simulation | Pending original target 18:00 IST guard |
| 17 | `V23-issued/V17_GIFT_0855_anchored_opening_gap` | 1 | 2026-11-26 | V17 opening-gap forecast using original 15:30 anchor and 08:55 buffer | Original opening-only settlement preserved exactly |

The inherited V4 weekly late diagnostic resolved November 25(return 0.017010406737200334) stays unchanged; its monthly December 17 target remains pending. The genuine GIFT November 26 08:55:00.155337 IST opening-only issue also remains exact: reference 25819.25, opening 25873.20, gap 0.002089526225588(+0.2089526226%), p 0.921875, mean 0.003427850596730, median 0.003728040006521, Brier 0.006103515625000, logloss 0.081345639453952, CRPS 0.000971262832982, mean absolute error 0.001338324371142, 80%coverage 1, 80%width 0.005876435549473. It is an opening target rather than a weekly/monthly close target.

V5 L 01/I 03 weekly laws originally issued November 18 22:51:50.449640 IST target November 19, 20, 23, 25, 26 from reference 25227.95. Verified November 26 close 25884.50 gives 0.02602470672408974(+2.602470672408974%). Actual settlement append times remain November 30 07:33:15.423050 UTC(L 01), 07:33:15.542452 UTC(I 03), after their original November 26 18:00 IST guard. No original issue or settlement file was rewritten, and no duplicate settlement was appended in V28.

| Law | p(up) | Mean return | Brier | Log loss | CRPS |
|---|---:|---:|---:|---:|---:|
| `h5-I03_nosize` | 0.681746031746032 | 0.011057757228633 | 0.101285588309398 | 0.383098077961268 | 0.011474996204308 |
| `h5-L01` | 0.790079365079365 | 0.019110101117523 | 0.044066672965483 | 0.235621876441273 | 0.006581310603771 |

Both model scores concern **one shared weekly window**. Thirteen pending records are forecast entries with overlapping targets, not thirteen independent outcomes. V28 verifies original law hashes, source receipt custody, official/authenticated OHLC and the independent CDF score arithmetic. The inherited V4 and GIFT settled records retain their original scopes; the small, overlapping prospective record does not establish stable forecasting skill. [Settlement audit](operations/settlement-verification.json), [minimal immutable audit copies](operations/runtime-copies.json).

One existing scheduler is Ready with the unchanged V27 wrapper. The next November 30 18:05 IST trigger remains scheduled, not claimed executed; next morning is December 1 08:15 IST. The machine/user/network/source conditions and actual 08:55/09:10 guards still apply. Historical missed-launch events do not become successful executions because registration is present. No midday task launch, catchup issue, new scheduler or model promotion occurred. Gaussian EGARCH remains staged only; the four unresolved production families retain their exact source/state gates and V27's concrete verified progress. [Operational audit](V28_OPERATIONAL_STATUS.md), [live readback](operations/live-task.json), [four-family status](operations/blocked-models.json).

Future task writes remain only under `artifacts/nifty_forecast_v26/forward_runtime`; this V28 run stores a separately hashed point-in-time copy. Existing 16-check V27 runtime tests and current V28 read-only checks remain distinct. [V28 verification](operations/verification.json), [current facts](operations/current-status.json).
