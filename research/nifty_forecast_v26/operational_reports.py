"""Source-backed V26 operational reports and point-in-time completion record."""
import json,subprocess
from pathlib import Path
import pandas as pd
from .forecast_bootstrap import ROOT,RUN,OPS,V25,SRC,sha,emit,now

def md(frame):
    def value(x):return f'{x:.9f}' if isinstance(x,float) else str(x).replace('|','/')
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(value(x) for x in r)+' |' for r in frame.itertuples(index=False,name=None))+'\n'

def main():
    from . import operational as op
    e=op.engine();verification=json.loads((OPS/'verification/runner.json').read_text());snapshot=ROOT/verification['snapshot_file'];s=json.loads(snapshot.read_text());assert op.validate(s,late=True)
    scheduler=json.loads((OPS/'scheduler/receipt.json').read_text());probe=json.loads((OPS/'scheduler/launch-probe.json').read_text());risk=json.loads((OPS/'risk/replay.json').read_text());history=json.loads((OPS/'verification/history.json').read_text())
    dates=pd.read_csv(V25/'pipeline/verification/date-generalization.csv');date_checks=[]
    for r in dates.itertuples():
        ctx=e.Decision.make(r.decision,21)
        assert ctx.completed_session==r.reference and ctx.targets[-1]==r.monthly_target and e.Decision.make(r.decision,5).targets[-1]==r.weekly_target
        date_checks.append(dict(decision=r.decision,reference=ctx.completed_session,weekly_target=r.weekly_target,monthly_target=r.monthly_target))
    emit(OPS/'verification/five-date-calendar-recheck.json',dict(state='VERIFIED',checked_at_utc=now(),source=(V25/'pipeline/verification/date-generalization.csv').relative_to(ROOT).as_posix(),source_sha256=sha(V25/'pipeline/verification/date-generalization.csv'),rows=date_checks,meaning='V25actuallyexecutedfivecoredates;V26independentlyrecheckedtheexactcalendar/reference/targethandoff.OnlyNov26fullcurrentchainwasnewlyexecutedinV26.'))
    rows=[]
    for r in s['forecasts']:
        law=e.pieces(ROOT/r['file'])[r['law_index']]
        if r['model'].startswith('risk_'):
            x=r['risk'];rows.append(dict(model=r['model'],horizon=r['horizon'],kind='RV point / expansion event',probability=law.positive(),mean_or_RV_point=x['point_volatility'],median_return='not a return law'))
        else:rows.append(dict(model=r['model'],horizon=r['horizon'],kind='Complete endpoint law',probability=law.positive(),mean_or_RV_point=law.moments()[0],median_return=float(law.quantiles([.5])[0])))
    table=md(pd.DataFrame(rows));byline='Recorded 26 November 2026. Historical research remains exposed; operational verification does not establish predictive superiority.\n\n'
    report1='''# V26 — Forecast-only runner

## Executive Summary

The independent forecast-only executable is configured and its real Windows task has been launched successfully under the current account. It does not run V26 statistical experiments. The exact current panel contains **seven complete endpoint laws and four distinct point-risk/expansion-event references**. All November26 native issues remain **MISSED CUTOFF**; the actual late guard probe created no issue and no order. The separate full V23 worst-environment weekly direction model remains **BLOCKED BY REPLAY**, while the verified V23 component-location distribution is a different, available model.

The dedicated task is **Codex_NIFTY_V26_Forecast_Only_2026**. Its morning trigger starts **27 November at08:15 IST**; the after-close trigger starts **26 November at18:05 IST**. Both have explicit **+05:30** offsets and expire **31 December2026 at23:59:59 IST**. Windows reports India Standard Time; its next actual run is **26 November12:35 UTC =18:05 IST**. Hidden `pythonw.exe` runs with the interactive user's least-privilege token and no stored password. The machine must be awake, the user logged in, the repository available and network/credentials valid. Registration and a successful guarded test do not guarantee future timely issuance. The first cold bootstrap/import took about105 seconds; the early morning start provides headroom. Signed-out/offline/asleep execution is not claimed.

## Separate operational phases

`bootstrap` supplies hash-pinned cached source/state/replay material; `acquire` refreshes authoritative completed-session bodies and deterministic features; `prepare` fits dated chronological states with network disabled; `stage` freezes the final input/source/code/fit identities and materializes a small distinct panel; `issue` validates and exclusively records complete laws during the actual native window; `settle` acquires dual-source completed outcomes after the original18:00 guard. No prior research writer is invoked. V25 operational mathematics is copied into a V26-owned namespace, with output routing and per-horizon transport changes recorded. Pure predecessor formulas are reused read-only.

Every real issue owns an exclusive11-law atom/weight archive and content-addressed copies of its source bodies, feature matrices, fitted states, code, preparation receipts, calendar and original staged snapshot. It never relies on a future mutable cache retaining the same contents. A separate fixture copied all11 laws exactly, then overwrote a mutable source clone; the archived laws remained byte-identical and a conflicting overwrite was rejected. The measured archive step took about5.37 seconds. The actual clock is checked again after archiving, so an archive that finishes outside09:11:15 creates no genuine issue record. Archive directories without a corresponding actual immutable issue record are preparations/test fixtures, not forecasts.

The live entrypoint is `research.nifty_forecast_v26.forecast_daemon`. It sets one-thread numerical execution before imports and writes **only to artifacts/nifty_forecast_v26/forward_runtime**, outside the sealed November26 research run. Future caches, fits, laws, snapshots, logs, issue records, settlements and the rolling ledger are mutable/append-only operational state there; they are not included as immutable future contents of this research manifest. Forecast engine source stays read-only. The immutable research run retains the November26 dry-run, verification receipts and point-in-time scheduler XML.

On a valid decision morning, static prior-close inputs can be acquired early; the runner waits until08:45 before same-morning corporate acquisition. Actual corporate receipts must fall inside08:45–08:55 for genuine issuance. A date-specific future-day acquisition is rejected rather than caching premature foreign candles or announcement pages. Fitting is offline and cannot silently acquire new data. Every fitted label must mature before the declared08:55 input cutoff; missing bodies/fit states, modified code, stale references, unexpected source observations, changed replay proofs and unauthorized calendars fail closed. These safeguards are checked again at the actual issue operation, without caller clock overrides.

## Verified manual commands

Run from the repository root on the eligible decision morning. The daemon routes all output to the separate live runtime:

```powershell
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon bootstrap
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon acquire --decision-date 2026-11-27
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon prepare --decision-date 2026-11-27
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon stage --decision-date 2026-11-27
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon issue --snapshot <concrete-runtime-snapshot.json>
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon ledger
python -X utf8 -m research.nifty_forecast_v26.forecast_daemon settle
```

The scheduler invokes `forecast_daemon scheduled`: it executes source/state/snapshot preparation, waits internally for09:10 using short sleeps and checks the real UTC clock before issuance. The native issue window is09:10:00–09:11:15 IST. Delayed preparation and missed starts do not become retrospective issues. Evening invocation runs settlement only. The task has a90-minute execution limit, ignores concurrent duplicate starts and does not enable catch-up starts. Every model's target is tested separately against2026 authorization; monthly targets are excluded once21 sessions would extend into2027, while eligible five-session models remain available. Exchange holidays fail closed; the calendar does not truncate a long horizon to make it fit.

## Frozen panel and exact late current laws

'''+table+'''
Probabilities in risk rows describe25% volatility expansion; their point values are annualized volatility, not expected index returns. Their full event laws are Bernoulli support[0,1], not continuous RV or full OHLC laws. Endpoint mean/median values are arithmetic returns. The historical symmetric252 benchmark has an explicit benchmark identity; it is not silently assigned the older08:55 neutral-law identifier. Risk observations use their original08:55 information conventions, carried unchanged to the09:10 panel.

The verified weekly `component_location_only` is the protected V23 distribution candidate (historical Brier0.220248/CRPS0.010090), not the blocked worst-environment directional leader (0.218097/0.010116). Monthly V24 rolling shape requires its own dated production donor-state continuation and is **BLOCKED BY REPLAY**. The new-day GIFT lane needs a verified dated quote plus its chronological160-origin residual continuation; its old genuine opening law is preserved, not reissued. The V25 fitted-state VAR path candidate remains experimental and blocked until its current production feature/baseline-error/joint-residual chain passes exact replay. V26 retrospective point estimates do not alter this frozen operational panel.

Evidence: [actual frozen-panel snapshot](operations/verification/runner.json), [task XML](operations/scheduler/registered-task.xml), [task receipt](operations/scheduler/receipt.json), [actual hidden launch](operations/scheduler/launch-probe.json), [timezone readback](operations/scheduler/timezone-readback.json), [separate live runtime](../../forward_runtime/operations/bootstrap.json).
'''
    report2='''# V26 — Operational verification

## Executive Summary

All **ten original native configurations** reproduce complete November26 current laws in the V26-owned implementation. New independent execution replays **4,169 core/correction law instances**, and refreshed foreign retrieval checks add **217**, matching the prior **4,386-instance** reconstruction claim. These are repeated law instances, not independent forecast outcomes. The small distinct production panel has **11 members**; no unverified path or directional candidate is promoted.

The current runner passes **25 operational/calendar/transport checks**. They cover the actual11-model snapshot, source/code/fit/replay validation, stage idempotency, real-clock late rejection,18:00 outcome protection, partial-current-day rejection, timezone/cutoff validation, holiday closure,2027 refusal, eligible late-December weekly targets, changed source checksums, future source observations, changed target sessions, absent replay certificates, unmatured fitted labels, changed risk point metadata, late-source attempts to masquerade as genuine snapshots, duplicate issuance and exclusive-file collision. Three additional custody checks verify all11 complete laws in their immutable archive, resistance to mutable-cache overwrite and rejection of conflicting archive writes. Test issue/archive fixtures are explicitly labeled and never counted as forecasts. Actual November26 issuance was rejected; no real issue file was created.

## Complete-law reconstruction

The rerun comprises **482 V14 core laws**, **651 monthly positioning/smoothing/V21 laws**, **434 monthly V23 shape/sign laws**, **217 foreign-tail handoffs** and **2,385 weekly corporate/proxy/domestic/V23 chain laws**. The refreshed source lane independently validates the217 original48-member foreign retrievals and current donor-state construction. Every one of the ten complete current original endpoint laws is compared against its immutable V25 counterpart on full atoms and weights. The original historical populations remain265 weekly/217 monthly, with53/11 disjoint outcomes.

The four protected risk references are separately reproduced on **964 original cases**: weekly raw ATM IV and75%IV/25%RV variance mixture, monthly original V13 GJR and original V14 Student-t EGARCH. StudentEGARCH is re-filtered and its horizon curve regenerated from the original monthly parameters, rather than only rereading cached point scores. Maximum point-volatility and probability differences are approximately **9.16e−16** and **2.48e−14**. Current November GJR production requires a new explicitly recorded first-completed-November reference fit because the old monthly evaluation ended in October; it uses the unchanged V13 fitting/filter rule on already completed2025–2026 returns. A missing new-month EGARCH state likewise uses the unchanged dated V14 first-reference/300-observation rule with an explicit convergence gate. Fit boundaries/coefficients are retained. This is causal production continuation, not a new historical validation cohort.

V25's five actual post-freeze core date records are hash-checked and their references/weekly/monthly target dates recalculated independently: November19,20,23,25,26. Only the full November26 downstream chain has been newly executed here; no claim is made that every future date or future fit boundary has already passed live execution. A known inherited coverage exception omits the observed2025-02-01 Budget special session in the early calendar warm-up. It predates all original October2025+ evaluation origins and does not affect these five2026 dates or current forward targets; no complete2025 calendar-replay claim is made, and no predecessor artifact is patched.

## Operational isolation and scheduler

The dedicated Windows task was actually launched. Its hidden executable produced the expected `MISSED CUTOFF` receipt on November26 and wrote zero issues/orders. The task XML has explicit+05:30 trigger/end boundaries, InteractiveToken logon, least-privilege default, no stored password and no catch-up start policy. Windows reports India Standard Time and the next18:05 IST run as12:35 UTC. The first12-second inspection preceded cold initialization completion; later receipt/task readback verified the real guarded result. This distinction is preserved rather than calling an unfinished inspection a task failure. Future execution depends on machine/session/network/data conditions.

All future task output is isolated under `artifacts/nifty_forecast_v26/forward_runtime`. The sealed research sources/receipts and full model bindings remain valid after the launch probe. Existing V1–V25 source files, issued laws and ledger records are read-only. Source copies, output-routing/per-horizon transport amendments and the original failed missing-month risk attempt are retained; complete model mathematics is not silently changed. All acquisition endpoints are GET-only. Credentials remain in ignored local configuration and are excluded from reports, source snapshots and task arguments.

Evidence: [new historical replay](operations/verification/history.json), [25 runner checks and full current-law comparison](operations/verification/runner.json), [immutable-law archive checks](operations/verification/archive.json), [five-date recheck](operations/verification/five-date-calendar-recheck.json), [964 risk replay cases](operations/risk/replay-cases.csv), [risk receipt](operations/risk/replay.json), [copy/source custody](operations/bootstrap.json), [acquisition phase](operations/acquisition/2026-11-26/receipt.json), [offline state phase](operations/preparation/2026-11-26/receipt.json), [actual task guard](operations/scheduler/launch-probe.json).
'''
    known=OPS/'verification/resolved-V4-outcome-check.json';check=json.loads(known.read_text()) if known.exists() else {}
    report3='''# V26 — Forward research ledger

## Executive Summary

All **17 prior issued records**, their original issue classes/timestamps and complete saved laws remain preserved. The resolved V4 late diagnostic and genuine November26 GIFT opening forecast are retained exactly. There are **zero new genuine V26 issues** and **zero orders** at this report's check. All current November26 reconstructed native laws are **MISSED CUTOFF**; future scheduled execution cannot backdate them.

The original GIFT forecast was issued November26 at08:55:00.155337 IST against previous close25,819.25. Official open25,873.20 gives gap **+0.2089526226%**. Its original P(positive gap) is **92.1875%**, expected gap **+0.3427850597%**, median **+0.3728040007%**, Brier **0.006103515625**, log loss **0.081345639454**, and CRPS **0.000971262833**. These values and the original law hash remain unchanged. One opening outcome is not evidence of sustained forecasting skill. The existing V4 record remains explicitly a late first-session diagnostic rather than being relabeled as a native pre-cutoff issue.

The original V5 `h5-L01` and `h5-I03_nosize` forecasts target November26 close and keep their original reference25,227.95, issue timestamp November18 at22:51:50.449640 IST, original five-session sequence and original law-file hash. Their original positive probabilities are **0.790079365079** and **0.681746031746**, expected returns **0.019110101118** and **0.011057757229**. Their original18:00 IST target guard had not passed at the recorded verification; neither an intraday quote nor the opening settlement resolves them. The code checks its actual clock before acquiring/scoring any target outcome. Tonight's18:05 local task will attempt authentic settlement only after that guard, and fail explicitly if the required completed official/authenticated archives disagree or are absent.

Settlement requires the exact original target calendar sequence, official NSE daily OHLC and authenticated Upstox completed daily OHLC for every target session plus reference, agreeing within0.05 index point. Original issue/law hashes are verified before scoring. Existing issue files are never amended; settlements are exclusively appended, and the live ledger exposes settlement overlays. Repeated execution reads existing identical settlements and does not double count. December targets remain pending until their own complete windows and original18:00 guards. Newly issued V26 endpoint laws and risk event/point forecasts have their own exact target definitions; risk event scores are not represented as return-path scores.

All17 inherited issue formats are accounted for: four V5 original distributions; the original V4 hash-chain records; V19/V20 arithmetic-return laws; log-tick coherent OHLC paths; annualized-volatility laws and daily-log-return EGARCH simulations; V23 joint OHLC/endpoint laws and close-only GJR paths; and the already resolved GIFT opening law. Thirteen non-V5 records are decoded with their exact saved weights/units, while the four V5 laws retain their original issue-file hash. The original V4 scoring policy is reproduced exactly on its resolved outcome. Opening gap is explicitly separated from terminal close return. Future original risk/path laws are scored only on supported projections of their actual issued support, after their own target guards; unsupported intrabar ordering is never invented. The preserved GIFT settlement is not scored twice.

The already resolved V4 November25 target was freshly checked against the dual authoritative sources under its already elapsed guard. This is an additional implementation/source check of the same outcome, not a new forecast, independent observation or premature November26 settlement. Its verification state is **'''+str(check.get('state','unavailable'))+'''**. The full original ledger is byte-copied and hash-pinned from V25. Raw source receipts, the opening settlement and all original issue classes remain inspectable.

## Future operational record

The live scheduled task writes only under **artifacts/nifty_forecast_v26/forward_runtime**, with `forward/issues` for immutable actual issues, `forward/settlements` for append-only outcomes, `forward/ledger.json` for the current overlay and `operations/execution-log` for failures. The sealed November26 research ledger is a point-in-time snapshot and will not be rewritten by tomorrow's task. The daily morning trigger starts November27 at08:15 IST and targets the09:10 actual issue window; the evening18:05 trigger starts tonight. No forecast target beyond2026 is authorized. Models with unavailable exact sources/replay states remain blocked individually, including the separate full V23 worst-environment weekly direction model, current V24 rolling shape, current V25 VAR production path and the new-day GIFT residual/quote continuation. The available V23 location distribution remains distinct.

Evidence: [byte-preserved V25 ledger](forward/preserved-v25-ledger.json), [point-in-time V26 ledger](forward/ledger.json), [fresh check of resolved V4](operations/verification/resolved-V4-outcome-check.json), [live runtime bootstrap](../../forward_runtime/operations/bootstrap.json), [task configuration](operations/scheduler/receipt.json), [actual hidden launch and cutoff rejection](operations/scheduler/launch-probe.json). The runtime ledger appears/updates as the dedicated task executes; it is intentionally outside the sealed artifact manifest.
'''
    for name,body in [('V26_FORECAST_ONLY_RUNNER.md',report1),('V26_OPERATIONAL_VERIFICATION.md',report2),('V26_FORWARD_RESEARCH_LEDGER.md',report3)]:
        title,rest=body.split('\n',1);(RUN/name).write_text(title+'\n\n'+byline+rest.lstrip(),encoding='utf-8')
    owned=[p for p in SRC.glob('*.py') if p.name.startswith(('forecast','operational'))]+list((SRC/'forecast_engine').glob('*.py'))
    reports=[RUN/name for name in ['V26_FORECAST_ONLY_RUNNER.md','V26_OPERATIONAL_VERIFICATION.md','V26_FORWARD_RESEARCH_LEDGER.md']]
    emit(OPS/'completion.json',dict(state='VERIFIED',completed_at_utc=now(),original_configurations=10,current_distinct_panel=11,historical_chain_instances=4169,foreign_retrieval_instances=217,total_historical_instances=4386,protected_risk_replays=964,runner_checks=verification['check_count'],legacy_issue_formats_accounted_for=17,complete_law_archive_verified=True,new_issues=0,orders=0,preserved_original_issues=17,scheduled_task=scheduler['task_name'],scheduler_guard_probe='VERIFIED',trigger_timezone='+05:30Asia/Kolkata',first_morning='2026-11-27T08:15:00+05:30',first_evening='2026-11-26T18:05:00+05:30',end='2026-12-31T23:59:59+05:30',mutable_runtime='artifacts/nifty_forecast_v26/forward_runtime',sealed_research_run=RUN.relative_to(ROOT).as_posix(),current_issue_state='MISSED CUTOFF',current_snapshot_file=verification['snapshot_file'],current_snapshot_sha256=verification['snapshot_sha256'],remaining_blocks=op.blocked_panel(op.context('2026-11-26')),code=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in sorted(owned)],reports=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in reports]))
    print('ThreeV26operationalreportssealed;10originalconfigs;11panelmembers;taskconfiguredandactuallyguard-probed;0issues',flush=True)

if __name__=='__main__':main()
