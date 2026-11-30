# V29 operational status — read-only audit

Verified 2026-11-30T09:18:19.731198+00:00. **All 36 checks passed. The existing scheduler, entire forward runtime, operational wrapper and sealed V28 record remained unchanged.** V29 performed no repair, task launch, settlement, forecast issuance, data acquisition, credential access, panel change, promotion, deployment, alert or order. Operational verification is separate from the new research results.

The existing task is `Codex_NIFTY_V26_Forecast_Only_2026`, state Ready. Its action remains `C:\Python3\pythonw.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 scheduled`. Before/after XML has the same SHA-256 `374c00f256dabcce093657de1f7dbb3fe3c6a164a9615b4aff8a12203cff6b4f`. Wrapper SHA-256 remains `1809831bc41ba3a3fbdaafdeb3dff799c5e52276ddda422bec63ce5f79aa5c23`. Exactly one matching NIFTY forecast task is registered. [Before readback](operations/live-task.json), [after readback](operations/scheduler-after.json), [before XML](operations/scheduler-before.xml), [after XML](operations/scheduler-after.xml).

Triggers remain explicitly IST(+05:30): daily 08:15 preparation from November 27 and daily 18:05 settlement from November 26; both stop 2026-12-31T23:59:59+05:30. Native information cutoff is 08:55 and issue window 09:10–09:11:15. Next scheduled trigger is **November 30 12:35 UTC =18:05 IST**, not an observed execution at this audit; next morning trigger is December 1 08:15 IST. InteractiveToken/Limited, IgnoreNew,90-minute limit, no stored password, StartWhenAvailable=false and WakeToRun=false remain unchanged. The machine must be awake, user signed in, network and required primary-source data available. The next trigger is not an execution guarantee. No catchup issue was attempted.

Actual event 153 warnings at November 30 12:04:42 IST record missed schedules. Historical LastTaskResult remains 2147946720(0x800710E0), with LastRunTime field 06:34:42 UTC and NumberOfMissedRuns 0. Live querying succeeds; these events are not a blanket permission restriction or proof of Python execution. The November 26 evening task receipt finished 12:35:21 UTC but its old source cache omitted the completed 26th and left V5 outcomes blocked. V27's preserved repair, not V29, refreshed verified cache and fixed blocked-result reporting. Latest retained wrapper receipt is the November 30 manual idempotent settlement smoke check, finished 07:46:53 UTC with no blocked rows. No new execution or issue receipt has appeared since the V28 audit. [Scheduler events](operations/scheduler-events.json), [copied execution/ledger evidence](operations/audit-copies.json).

Before/after hashing covers **all 310 files (117,709,643 bytes) in the existing forward runtime**, including cached sources, state/laws, ledgers, immutable settlements, source-custody objects and execution receipts. Every file path, size and SHA-256 is unchanged. All 180 sealed V28 artifact/linked files and its manifest remain exact; all 178 files in the newly sealed V27 review also verify. No protected file was written. [Before snapshot](operations/before.json), [after snapshot](operations/after-final.json), [V27 checks](operations/v27-integrity.json).

The forward ledger preserves **17 original issue records, two unchanged V5 settlement records on one shared weekly window, 13 original records still pending, and zero new issues/orders**. Original probabilities, full laws, timestamps and native/late classifications remain exact. Both V5 laws issued 2026-11-18T22:51:50.449640+05:30 target November 19,20,23,25,26 from reference 25227.95. Authentic completed November 26 close 25884.50 gives +2.602470672408974%. Settlement append times remain November 30 07:33:15.423050UTC(L01) and 07:33:15.542452UTC(I03), after the original November 26 18:00IST guard. V29 neither settles again nor backdates an issue.

| Original law | p(up) | Predicted mean | Brier | Log loss | CRPS |
|---|---:|---:|---:|---:|---:|
| `h5-I03_nosize` | 0.681746031746032 | 0.011057757228633 | 0.101285588309398 | 0.383098077961268 | 0.011474996204308 |
| `h5-L01` | 0.790079365079365 | 0.019110101117523 | 0.044066672965483 | 0.235621876441273 | 0.006581310603771 |

Read-only verification confirms the original issue SHA, both unchanged settlement-file hashes, exact immutable outcome receipt hashes and 14 nested source-body/sidecar bindings. Official/authenticated OHLC agree within 0.05 points on every reference/target date; independent scalar CDF-integral scores agree within 7.12e-17. V27's disclosed timestamp-only exact-SHA recovery of the reused receipt is preserved through its append-only custody mapping, with no settlement-byte rewrite. [Settlement audit](operations/settlement-verification.json).

The frozen `V26-panel001` is unchanged: historical_symmetric252 at 5/21; exact_v14, v18_corporate_native, component_location_only at 5; anchor_aggregate_position, v23_sign_reweighted at 21; risk_raw_iv, risk_fixed_iv_rv at 5; risk_GJR, risk_student_EGARCH at 21. The retained 11-law November 26 snapshot is a late rehearsal, not a fresh November 30 forecast. Its source/code/preparation/law hashes verify. Risk event/point models retain their own target labels; no fullOHLC claim is added. Gaussian EGARCH remains staged only.

The four blocked production families are audited without repair: full V23 direction still needs exact 17-field current/newly matured states, original six-market DAX-total-return dispersion and option-surface handoff; V24 rolling needs source-bound fresh donors and exact current V21 parent; GIFT needs genuinely timely new-day capture and its source-bound adapter; VAR needs current six-feature/prequential-log-mean/joint-residual/monthly-state continuation and full-law replay. Retained V27 engineering evidence remains unchanged: 7 GIFT matured residual rows from 2113 authenticated 5-minute candles, 3 historical VAR state refits, 217 exact V24 rolling laws and 217 future-donor sentinels. None is repaired or promoted in V29. [Exact retained model gates](operations/blocked-models.json).

The independent clock/calendar/cache/blocked-result checks use named-definition AST isolation and writer/acquisition spies, with no operational module entrypoint imported. The actual late clock refuses issuance/scheduling before acquisition; original calendar tests refuse 2027 endpoints and December horizon overflow. Known omitted observed 2025-02-01 special-session early warmup remains disclosed and unmodified. No credential is read and no market-data network call is made. Future task writes remain outside this research run under `artifacts/nifty_forecast_v26/forward_runtime`. [All checks](operations/verification.json), [current facts](operations/current-facts.json).

| Audit | Passed |
|---|---|
| V28 verifier source matches its sealed source snapshot | Yes |
| Entire newly sealed V27 run remains byte-identical | Yes |
| Live task action and code binding match repaired V27 | Yes |
| Live task XML unchanged since verified action-only update | Yes |
| Exactly one matching forecast task, no competing scheduler | Yes |
| Explicit IST morning/evening triggers and bounded2026 end | Yes |
| Interactive least privilege, IgnoreNew and no catchup retained | Yes |
| Missed launches supported by actual scheduler event 153 | Yes |
| All17 original issue rows and original opening settlement exact | Yes |
| No new forecast issue files or backdated issues | Yes |
| Two V5 records unchanged since V27, original issue hashes exact | Yes |
| Both immutable outcome receipts and all nested sources hash-valid | Yes |
| Both V5 scores independently match CDF-integral arithmetic | Yes |
| Latest wrapper receipt is the verified manual idempotent settlement | Yes |
| Original calendar permits last valid21-session December targets | Yes |
| Original calendar refuses 2026-12-03/21 | Yes |
| Original calendar refuses 2026-12-28/5 | Yes |
| Original calendar refuses 2027-01-04/5 | Yes |
| Existing late11-law snapshot all source/code/preparation hashes valid | Yes |
| Actual late issue clock refuses MISSED CUTOFF | Yes |
| Actual late scheduler before acquisition refuses MISSED CUTOFF | Yes |
| Blocked settlement result returns blocked status while preserving partial result | Yes |
| Current completed source cache passes date coverage and hashes | Yes |
| No isolated guard created an issue or invoked predecessor writers | Yes |
| Forecast execution source scan has no mutating HTTP/order calls | Yes |
| V24 exact217-law replay recipe/source bindings unchanged | Yes |
| VAR3 historical transition replays and exact source state retained | Yes |
| GIFT7 recovered matured rows and original raw quote remain retained | Yes |
| Entire forward runtime tree unchanged during V29 audit | Yes |
| Operational wrapper unchanged during V29 audit | Yes |
| Entire V28 sealed record unchanged during V29 audit | Yes |
| Scheduler before/after XML exact | Yes |
| Scheduler action unchanged | Yes |
| Full runtime unchanged through finalization | Yes |
| Wrapper unchanged through finalization | Yes |
| V28 sealed record unchanged through finalization | Yes |

