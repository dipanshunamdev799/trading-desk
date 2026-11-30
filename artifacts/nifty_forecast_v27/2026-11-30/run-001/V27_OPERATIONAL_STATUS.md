# V27 operational review — November 30, 2026

Audited 2026-11-30T07:53:00.328615+00:00. **The existing task is registered and Ready with its action repaired,16/16 guarded checks pass,17 original issue records remain exact, two original V5 laws are settled, and 0 new forecasts/orders were created.** Nov 30's native cutoff has passed. No morning task was started manually and no forecast was backdated. This current report leaves the sealed V1–V28 reports/code unchanged.

## Live scheduler evidence

The live query succeeded under current host permissions. `Codex_NIFTY_V26_Forecast_Only_2026` now runs `C:\Python3\pythonw.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 scheduled` from this repository. Only its action changed: before/after trigger, settings and principal XML are equivalent. No competing scheduler was created. The hidden pythonw executable smoke check used eligible idempotent **settle**, completed exit 0 atNov 30 07:46:54 UTC, and was not a scheduler run. [Task action readback](operations_review/task-action-update.json), [original live XML](operations_review/task-before-action-update.xml), [updated XML](operations_review/task-after-action-update.xml), [hidden executable test](operations_review/hidden-cli-check.json).

Morning remains 08:15 IST fromNov 27 with 09:10–09:11:15 IST issuance only; evening remains 18:05 IST fromNov 26. Both endDec 31 at 23:59:59+05:30. All trigger boundaries have explicit+05:30; host zone is India Standard Time(+05:30). Live next run is **Nov 30 12:35 UTC =18:05 IST**; next morning trigger isDec 1 08:15 IST. InteractiveToken/Limited,IgnoreNew,90-minute limit,no stored password and StartWhenAvailable=false remain unchanged. A logged-in user, awake machine, working network and complete required primary sources are necessary; registration does not guarantee execution. No delayed catchup issue is enabled. Original calendar 2027 target refusal remains. The known omitted observed 2025-02-01 special session is an inherited early-warmup calendar exception; no old calendar was silently patched.

Task Scheduler Operational log is enabled and contains two event 153 warnings atNov 30 12:04:42 IST explicitly stating the task did not launch because it missed its schedule. LastTaskResult is 2147946720 (0x800710E0; Windows text “The operator or administrator has refused the request”); LastRunTime field isNov 30 06:34:42 UTC. That is a scheduler attempt/status, not a Python completion. NumberOfMissedRuns reads 0 despite the event warnings. There are no receipts proving Nov 27/Nov 30 morning issuance and zero issueJSONs exist. The oldNov 26 report's historical permission-declined statement does not describe this session. [Initial live query](operations_review/live-task.json), [events](operations_review/scheduler-events.json).

## Actual defect and settlement repair

The Nov 26 18:05 task actually executed: the retained latest-command receipt finished 12:35:21 UTC. Its top-level VERIFIED status concealed two blocked outcomes. The HTTP 200 authenticated candle body contained onlyNov 18–25 and omitted completedNov 26; the old getter reused that cache forever. Old source bodies/receipts were retained before a fresh, fully dual-verified mutable-cache replacement. The versioned wrapper now checks required date coverage and hashes, refreshes incomplete mature sources, and verifies every required official/authenticated OHLC before replacing cache bytes. Any nonempty blocked-result list now produces a blocked status/nonzero exit while retaining successful partial settlements. [Cache repair](operations_review/cache-repair.json).

OnNov 30 at 07:33:15 UTC, the unchanged scoring function settled the originalNov 18 V5 weekly laws, after the originalNov 26 18:00 IST guard. NSE/authenticated OHLC match within 0.05 points on reference/target datesNov 18,19,20,23,25,26. Reference 25227.95; Nov 26 close 25884.50; arithmetic return **+2.602470672408974%**. Original issueSHA `0f4908480d4d4d56b7013d62267489f2526cd77e58647c5eec60ad2b4bf99a9a`, issue time 2026-11-18T22:51:50.449640+05:30, complete laws and probabilities remain exact. These two model scores share one market window and are not two independent observations.

| Original law | Original p(up) | Predicted mean | Brier | Log loss | CRPS |
|---|---:|---:|---:|---:|---:|
| h5-I03_nosize | 0.681746031746032 | 0.011057757228633 | 0.101285588309398 | 0.383098077961268 | 0.011474996204308 |
| h5-L01 | 0.790079365079365 | 0.019110101117523 | 0.044066672965483 | 0.235621876441273 | 0.006581310603771 |

The original writer reused `verified.json` for each model and changed its timestamp, breaking the first pathname/hash pair. Both original expected receipt hashes were recovered exactly. One was recovered by bounded timestamp-only search and accepted only after the complete bytes matched the SHA already in the immutable settlement; this is disclosed receipt metadata recovery, not a new claim of contemporaneous capture. Immutable objects plus an append-only resolution map now resolve both original pointers without changing either settlement. Every nested source body and exact receipt sidecar is archived separately by hash with its own custody mapping, so later cache refreshes cannot erase the evidence. [Custody repair](operations_review/receipt-custody-repair.json), [runtime audit copy](operations_review/runtime-point-in-time-manifest.json).

## Frozen panel and four requested implementations

V26-panel001 remains: historical_symmetric252 at 5/21; exact_v14,v18_corporate_native,component_location_only at 5; anchor_aggregate_position,v23_sign_reweighted at 21; rawIV and fixedIV/RV risk at 5; GJR and Student-EGARCH risk at 21. The lateNov 26 rehearsal validated all 11 identities/laws/source certificates and added the wrapper's exact code hash to a new versioned preparation/snapshot. This is not a freshNov 30 pre-cutoff state. Point-volatility/Bernoulli expansion laws retain their own target labels. Gaussian EGARCH stays staged research-only; no blocked family or Gaussian law was promoted into this task.

| Family | New repair/verification | Exact remaining gate |
|---|---|---|
| V23/residual_worst_environment | Recovered 2113 original-instrument dated 5 m GIFT candles,7 newly matured gap-minus-GIFT residuals and rolling 160 expectations including Nov 18/26. Exact Nov 26 original raw quote matches. | All 17 exact current and matching newly matured origin-state rows; Original six-market foreign_sd using DAX total return, not German DAXprice or V22 dispersion; Original iv_skew/iv_term inherited expiry-selection/handoff; Combined prior_ret5/prior_ret21/vix_level and exact parent/error maturity source bindings |
| V24/shape_rolling_median_idr | 217 archived monthly laws and 217 future-donor-poison checks exact;0 maxatom/weight error. Original last 126 fullymatured India h21 arithmetic returns median/IDR-mapped onto exact V21 parent. | Fresh source-bound India donor continuation; Exact current V22/anchor_aggregate_position parent and dated donor maturity proof; Separate integration qualification; no automatic frozen-panel expansion |
| GIFT opening continuation | All 7 matured original-instrument anchor/gap residual rows recovered,all 8 cash dates official/authenticated verified. Nov 26 rawproxy.003215096382622975; updated rolling 160 expected_loggap.003416233398840137 versus frozen.003419186428681641. | Actual new-day pre 08:55 capture with original 20/25-minute ages and 5-minute availability buffer; Versioned source-bound live adapter/mature rolling 160 history; Original resolved Nov 26 opening law remains exact; late recovery cannot create a genuine issue |
| V25 fitted-state VAR | Latest 3 archived transition states independently refit: center/scale/A/training exact; joint standardized residual maxerror 2.2371 e-14;251 paired rows and 5 residual columns each. | Six exact dated features and original release-lag/transform rules; Every new prequential daily ridge mu_log and joint return/next-state residual continuation; Current monthly variance fit/filter, fullOHLC replay and complete prospective source binding; native_v25 implements fixed-November zero-GJR control only, not VAR |

GIFT's 7 residual rows use 2113 authenticated original GLOBAL_INDEX|SGX NIFTY 5 m candles, original 15:30 reference/08:55 buffered bar selection, and official/authenticated OHLC for all 8 cash dates. Nov 26 prior 25929.5 and morning 26013.0 exactly recover rawproxy 0.003215096382622975. Updating the 160 matured errors changes expected_log_gap to 0.003416233398840137 from frozen 0.003419186428681641; the old forecast mean therefore cannot silently replace a refitted feature. These are late source recoveries, not historical actual-download proof or genuine issues. VAR uses daily log-return units and prequential mu_log; arithmetic innovations cannot substitute. Its percent GARCH filter variance must divide 10000; the exact six-feature/sampleSD/state recipe remains required. V24 rolling uses original last 126 fullymatured India h21 arithmetic returns and the exact V21 parent; its verified 217-law Brier is 0.21233685486483378 andCRPS 0.022704701828717394. [All concrete model gaps](operations_review/model-feasibility/current-blockers.json), [GIFT recovery](operations_review/model-feasibility/gift-late-source-recovery/receipt.json), [VAR replay](operations_review/model-feasibility/var-state-replay.json), [V24 replay](statistical_review/v24-rolling-replay.json).

## Verification and commands

| Check | Passed |
|---|---|
| Two repeated settlements leave all existing record bytes unchanged | Yes |
| Both V5 original laws resolved with zero blocked eligible laws | Yes |
| Successive verified outcomes each retain immutable content-addressed receipts | Yes |
| All nested source bodies and sidecars have immutable hash-valid copies | Yes |
| Nonempty blocked settlement result fails status and preserves partial success | Yes |
| Outcome authenticated and official close still 25884.50 | Yes |
| Cached HTTP 200 without mature Nov 26 is rejected | Yes |
| Refreshed complete dual-source runtime cache accepted | Yes |
| Versioned snapshot retains exact frozen 11-model panel | Yes |
| Wrapper code hash is in prepared source binding | Yes |
| Repeated versioned stage validates and is idempotent | Yes |
| Actual midday issue attempt fails MISSED CUTOFF | Yes |
| Actual midday scheduled guard rejects before acquisition | Yes |
| 2027 decision refused by original calendar guard | Yes |
| Future close fails actual 18:00 guard before source use | Yes |
| No new issues and no original settlement mutation after all tests | Yes |

The verified manual command, from the repository, is `C:\Python3\python.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 settle`. It is idempotent and retains actual 18:00 guards. Calling scheduled after 08:55 fails closed and cannot recover a missed issue. No midday task restart was performed. The action changed only after 16 checks and hidden CLI validation. [Verification receipt](operations_review/repair-verification.json).

Wrapper SHA-256 `1809831bc41ba3a3fbdaafdeb3dff799c5e52276ddda422bec63ce5f79aa5c23`. Task XML SHA-256 `374c00f256dabcce093657de1f7dbb3fe3c6a164a9615b4aff8a12203cff6b4f`. All future logs/caches/status/laws/issues/settlements remain under `artifacts/nifty_forecast_v26/forward_runtime`, outside sealedNov 30 OUT. This review retains a separate point-in-time copy, with custody objects flattened only in that audit copy to avoid Windows CopyFile2 path limits. Credential values/Authorization headers were not serialized; scan of new owned source/output found 0 JWT credential matches. The credential helper reads ignored backend configuration privately. [Current facts](operations_review/current-operational-status.json).
