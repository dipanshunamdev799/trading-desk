# V29 forward ledger — read-only verification

Checked 2026-11-30T09:18:19.744485+00:00. **17 original issue records, two unchanged V5 settlements, one shared V5 weekly market window, 13 pending original forecast records, zero new forecasts/settlements/orders.** V29 does not invoke the forecasting task or modify any original record. [Exact audit copies](operations/audit-copies.json), [complete runtime hashes](operations/after-final.json).

| # | Original identity | Horizon | Target | Preserved disposition |
|---:|---|---:|---|---|
| 1 | `V4/2026-11-17\|LATE_DIAGNOSTIC` | 21 | 2026-12-17 | Pending own original target18:00IST guard |
| 2 | `V4/2026-11-17\|LATE_DIAGNOSTIC` | 5 | 2026-11-25 | Original resolved row preserved |
| 3 | `V5/h5-L01` | 5 | 2026-11-26 | Original V27 append-only settlement unchanged |
| 4 | `V5/h5-I03_nosize` | 5 | 2026-11-26 | Original V27 append-only settlement unchanged |
| 5 | `V5/h21-E00` | 21 | 2026-12-18 | Pending own original target18:00IST guard |
| 6 | `V5/h21-I01_legacy` | 21 | 2026-12-18 | Pending own original target18:00IST guard |
| 7 | `V19/monthly_neutral_reference` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 8 | `V19/cash_close_GJR_risk` | 5 | 2026-12-02 | Pending own original target18:00IST guard |
| 9 | `V19/cash_close_GJR_risk` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 10 | `V20/weekly_symmetric` | 5 | 2026-12-02 | Pending own original target18:00IST guard |
| 11 | `V20/monthly_student_t_egarch_expansion` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 12 | `V20/cash_close_ATM_IV` | 5 | 2026-12-02 | Pending own original target18:00IST guard |
| 13 | `V20/cash_close_IV_RV_blend` | 5 | 2026-12-02 | Pending own original target18:00IST guard |
| 14 | `V23-issued/V22_architecture_india_monthly_path` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 15 | `V23-issued/V22_architecture_mixed_monthly_path` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 16 | `V23-issued/V14_GJR_state_continuation_risk_21` | 21 | 2026-12-24 | Pending own original target18:00IST guard |
| 17 | `V23-issued/V17_GIFT_0855_anchored_opening_gap` | 1 | 2026-11-26 | Original opening-only settlement unchanged |

Original V4 weekly late diagnostic settlement remains exact (November 25 return 0.017010406737200334); its December 17 monthly target remains pending. The genuine November 26 GIFT opening-only issue remains exact: reference25819.25, opening 25873.20, gap 0.002089526225588, p 0.921875, mean 0.003427850596730, median 0.003728040006521, Brier 0.006103515625000, log loss 0.081345639453952, CRPS 0.000971262832982, absolute mean error 0.001338324371142. Its scope remains one opening target, not a weekly/monthly close result.

Both V5 weekly laws originally issued November 18 22:51:50.449640IST target November 19,20,23,25,26 against reference 25227.95. Verified completed November 26 close 25884.50 gives 0.02602470672408974(+2.602470672408974%). Unchanged actual append times are November 30 07:33:15.423050UTC and 07:33:15.542452UTC, after their original November 26 18:00IST guard. Both original laws and issue hash remain exact; V29 creates no duplicate settlement.

| Original law | p(up) | Predicted mean | Brier | Log loss | CRPS |
|---|---:|---:|---:|---:|---:|
| `h5-I03_nosize` | 0.681746031746032 | 0.011057757228633 | 0.101285588309398 | 0.383098077961268 | 0.011474996204308 |
| `h5-L01` | 0.790079365079365 | 0.019110101117523 | 0.044066672965483 | 0.235621876441273 | 0.006581310603771 |

The two V5 models share one observed weekly outcome window. Pending entries also overlap; neither record counts nor the original V4/GIFT resolved records form a large independent sample or establish directional skill. V29 verifies source/law/receipt custody and score arithmetic only. Native/late classifications, original probabilities, complete laws and append-only settlement metadata remain unchanged. [Settlement verification](operations/settlement-verification.json).

Existing scheduler state is Ready; action and before/after XML are identical. Next November 30 18:05 IST trigger is scheduled, not claimed executed. No task launch, scheduler repair, panel change, model promotion, alert, credential read or data request was performed. Frozen `V26-panel001` and the staged-only Gaussian candidate remain separate. The four blocked configurations retain their exact unresolved production gates; V29 audits their prior state without repair. [Operational audit](V29_OPERATIONAL_STATUS.md), [current facts](operations/current-facts.json).

The entire 310-file runtime, wrapper and 180-file sealed V28 record are unchanged across the audit boundary. All V29 evidence is written only under this new research run. Future automated outputs remain outside it in `artifacts/nifty_forecast_v26/forward_runtime`. [Verification](operations/verification.json), [completion](operations/completion.json).
