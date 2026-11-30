# V27 — Operational Status

Checked 2026-11-26T17:14:42.029781+05:30 (IST). **The existing V26 forecast-only operation is intact, unmodified and was not duplicated: 14/14 static checks pass, no new scheduler was created, no forecast was issued by V27, nothing was settled early and no orders exist.** The 18:05 IST November 26 settlement trigger was **NOT YET DUE at check time**; no execution receipt after the November 26 10:08 UTC launch-probe exists, so V27 makes no claim that the 18:05 or the November 27 08:15/09:10 runs have executed.

## A1. Operational state

The registered task is `Codex_NIFTY_V26_Forecast_Only_2026`: `C:\Python3\pythonw.exe -X utf8 -W ignore -m research.nifty_forecast_v26.forecast_daemon scheduled`, triggers 2026-11-27T08:15:00+05:30, 2026-11-26T18:05:00+05:30, end boundary 2026-12-31T23:59:59+05:30, logon InteractiveToken, multiple instances IgnoreNew, execution limit PT1H30M, StartWhenAvailable absent (false). Task XML SHA-256 `72ff861e73ccb413bdb75d0c825ee07eed121b0e4c34396662416d00c464b2d8` equals the hash recorded at V26 registration.

| check | passed |
|---|---|
| explicit IST offsets on every trigger boundary | True |
| settlement trigger 2026-11-26 18:05 IST | True |
| morning preparation 2026-11-27 08:15 IST | True |
| end boundary inside 2026 | True |
| no catch-up StartWhenAvailable | True |
| IgnoreNew prevents concurrent duplicate runs | True |
| interactive least-privilege principal, no stored password | True |
| task runs only the forecast-only daemon module | True |
| recorded task XML hash unchanged since V26 registration | True |
| daemon routes all output to forward_runtime | True |
| no order-placement / mutating HTTP call in runner code (static scan) | True |
| runner source copies unchanged since bootstrap | True |
| seeded runtime state files unchanged | True |
| total orders across runtime execution receipts is zero | True |

**Live scheduler readback was not performed.** NOT PERFORMED IN V27: the session permission policy declined the read-only Get-ScheduledTask query. Configuration is verified from the V26-recorded task XML (hash-pinned) only; live registration/next-run state is unverified here. To confirm the live registration yourself, run `! schtasks /query /tn Codex_NIFTY_V26_Forecast_Only_2026 /v /fo list` in this session.

Calendar, cutoff, idempotency and duplicate-issue protections are the V26 runner's own guards (25 runner checks, exclusive-file archive, 18:00 IST outcome guard, 2027 refusal), re-verified here only to the extent that the runner source copies and seeded runtime state are byte-identical to the V26 bootstrap record. Runtime output remains confined to `artifacts/nifty_forecast_v26/forward_runtime`; V27 wrote nothing there. Runtime issue files: 0; settlement files: 0. Execution receipts present: 1 (the November 26 MISSED CUTOFF guard receipt, 0 orders, 0 issues).

## A2. Existing candidates

The verified V26 research panel is preserved unchanged. The four blocked items remain blocked and are **not** substituted with approximations under their original identifiers: full V23 worst-environment weekly direction (international/GIFT feature and error states not reproducible), V24 rolling-shape production, new-day GIFT opening continuation, and VAR production. V27 did not attempt their repair; all V27 compute went to the statistical workstream. This is a deferral, not a resolution.

## A3. Settlement

| record | target | reference | original_issue | original_p_positive | guard |
|---|---|---|---|---|---|
| V5 h5-L01 | 2026-11-26 close | 25227.950000 | 2026-11-18T22:51:50.449640+05:30 | 0.790079 | 2026-11-26T18:00:00+05:30 |
| V5 h5-I03_nosize | 2026-11-26 close | 25227.950000 | 2026-11-18T22:51:50.449640+05:30 | 0.681746 | 2026-11-26T18:00:00+05:30 |

None by V27. The original 18:00 IST guard had not elapsed when V27 checked; settlement belongs to the V26 runner (18:05 IST trigger) using dual authoritative sources. Original probabilities, complete laws, issue timestamps and late/genuine classifications remain exactly as preserved in the V26 ledger.

## A4. New risk candidate

Gaussian EGARCH is staged as `V27_STAGED_Gaussian_EGARCH_risk_v1`: STAGED RESEARCH-ONLY CANDIDATE - not issued, not wired into Codex_NIFTY_V26_Forecast_Only_2026, not part of the verified prospective panel. Reproduction: 265/265 origin-level path hashes match V26 in the V27 factorial and 795/795 in the path experiment; the four monthly reference metrics recompute exactly. GJR and Student-EGARCH references are unchanged. Requires explicit authorization to add to the runner, then genuine prospective issues scored after their own 18:00 IST guards. Retrospective exposed scores alone never promote it. Full specification: [staged candidate](operations/staged-gaussian-egarch-candidate.json) · [status evidence](operations/status.json).
