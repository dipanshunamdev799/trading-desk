"""V29 read-only operations audit. Writes only the new V29 audit directory.

No task invocation, repair, model fitting, forecast creation, settlement,
credential access, market-data request, promotion or deployment is permitted.
Pinned pure V28 verification definitions are AST-isolated with V29-only output.
"""
import argparse,ast,datetime,hashlib,io,json,os,re,sys
from dataclasses import dataclass
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v29/2026-11-30/run-001'
OPS=OUT/'operations'
V28=ROOT/'artifacts/nifty_forecast_v28/2026-11-30/run-001'
V27=ROOT/'artifacts/nifty_forecast_v27/2026-11-30/run-001'
LIVE=ROOT/'artifacts/nifty_forecast_v26/forward_runtime'
WRAPPER=ROOT/'research/nifty_forecast_v27/operational_review_20261130.py'
OLD_SOURCE=ROOT/'research/nifty_forecast_v28/operations_20261130.py'
TESTS=[];COPIES={}

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def emit(p,value):
    if not p.resolve().is_relative_to(OUT.resolve()):raise ValueError('V29 audit write outside authorized new output')
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8')
def check(name,condition,**details):
    if not condition:raise AssertionError(name)
    TESTS.append(dict(test=name,passed=True,**details))
def file_tree(home):
    return {p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(home.rglob('*')) if p.is_file()}
def v28_record():
    manifest=read(V28/'manifest.json');records={}
    for row in manifest['files']:
        p=V28/row['path'];actual=sha(p)
        if actual!=row['sha256']:raise AssertionError('V28 sealed artifact checksum mismatch: '+row['path'])
        records[p.relative_to(ROOT).as_posix()]=actual
    for row in manifest.get('related_files',[]):
        p=ROOT/row['path'];actual=sha(p)
        if actual!=row['sha256']:raise AssertionError('V28 linked file checksum mismatch')
        records[p.relative_to(ROOT).as_posix()]=actual
    for name,digest in manifest.get('prior_source_bindings',{}).items():
        if sha(ROOT/name)!=digest:raise AssertionError('V28 prior-source checksum mismatch')
    return dict(manifest_sha256=sha(V28/'manifest.json'),files=len(records),hashes=records)
def snapshot():return dict(captured_at_utc=now(),runtime=file_tree(LIVE),wrapper_sha256=sha(WRAPPER),v28_sealed=v28_record())

class GuardFailure(RuntimeError):
    def __init__(self,state,message):super().__init__(message);self.state=state
def failure(state,message):raise GuardFailure(state,message)
def forbidden(*args,**kwargs):raise AssertionError('Writer/acquisition forbidden in V29 isolated guard verification')

def pure_checks():
    manifest=read(V28/'manifest.json');pin=next(r for r in manifest['files'] if r['path']=='code_snapshot/operations_20261130.py')['sha256']
    check('V28 verifier source matches its sealed source snapshot',sha(OLD_SOURCE)==pin,sha256=pin)
    names={'copy','verify_fingerprint','extracted','task_audit','prior_integrity','settlement_audit','guard_audit','model_progress'}
    tree=ast.parse(OLD_SOURCE.read_text(encoding='utf-8-sig'));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert len(nodes)==len(names)
    namespace=dict(__name__=__name__,Path=Path,pd=pd,np=np,ast=ast,dataclass=dataclass,datetime=datetime,hashlib=hashlib,io=io,json=json,re=re,ROOT=ROOT,OUT=OUT,OPS=OPS,V27=V27,REVIEW=V27/'operations_review',LIVE=LIVE,WRAPPER=WRAPPER,SOURCE=ROOT/'research/nifty_forecast_v26',TESTS=TESTS,COPIES=COPIES,sha=sha,read=read,now=now,emit=emit,check=check,GuardFailure=GuardFailure,failure=failure,forbidden=forbidden)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(OLD_SOURCE),'exec'),namespace)
    namespace['prior_integrity']();task=namespace['task_audit']();ledger,settlements=namespace['settlement_audit']();namespace['guard_audit']();namespace['model_progress']()
    emit(OPS/'audit-copies.json',dict(captured_at_utc=now(),files=list(COPIES.values()),meaning='Essential original records/custody/state proofs copied by exact content hash; original files never written'))
    emit(OPS/'current-facts.json',dict(checked_at_utc=now(),task=task,preserved_original_issues=17,unchanged_v5_settlement_records=2,shared_v5_market_windows=1,pending_original_records=13,new_issues=0,new_settlements=0,new_schedulers=0,repairs=0,promotions=0,orders=0,market_data_requests=0,credential_reads=0,task_invocations=0,old_runtime_writes=0,operational_panel='V26-panel001',gaussian='Staged only; no panel change',reused_pure_verifier_sha256=pin))

def audit():
    OPS.mkdir(parents=True,exist_ok=True);emit(OPS/'before.json',snapshot());pure_checks();after=snapshot();before=read(OPS/'before.json')
    check('Entire forward runtime tree unchanged during V29 audit',before['runtime']==after['runtime'],files=len(before['runtime']),bytes=sum(r['bytes'] for r in before['runtime'].values()))
    check('Operational wrapper unchanged during V29 audit',before['wrapper_sha256']==after['wrapper_sha256'])
    check('Entire V28 sealed record unchanged during V29 audit',before['v28_sealed']==after['v28_sealed'],files=before['v28_sealed']['files'])
    emit(OPS/'after.json',after);emit(OPS/'verification.json',dict(checked_at_utc=now(),state='VERIFIED',tests=TESTS,passed=len(TESTS),failed=0,mode='Read-only AST-isolated verification; no predecessor writer/entrypoint import',prohibited_actions_performed=0))
    print('V29 audit:',len(TESTS),'checks passed;',len(before['runtime']),'runtime files unchanged;0operational actions',flush=True)

def finalize():
    before=read(OPS/'before.json');after=snapshot();verify=read(OPS/'verification.json');task=read(OPS/'live-task.json');final=read(OPS/'scheduler-after.json')
    if before['runtime']!=after['runtime'] or before['wrapper_sha256']!=after['wrapper_sha256'] or before['v28_sealed']!=after['v28_sealed']:raise AssertionError('A protected runtime/wrapper/V28 record changed before finalization')
    if sha(OPS/'scheduler-before.xml')!=sha(OPS/'scheduler-after.xml') or task['TaskXmlSha256']!=final['TaskXmlSha256']:raise AssertionError('Scheduler configuration changed across audit boundary')
    if task['Actions'][0]['Arguments']!=final['Arguments']:raise AssertionError('Scheduler action changed across audit')
    emit(OPS/'after-final.json',after)
    linkchecks=[]
    for name,passed in [('Scheduler before/after XML exact',True),('Scheduler action unchanged',True),('Full runtime unchanged through finalization',True),('Wrapper unchanged through finalization',True),('V28 sealed record unchanged through finalization',True)]:linkchecks.append(dict(test=name,passed=passed))
    final_names={r['test'] for r in linkchecks};verify['tests']=[r for r in verify['tests'] if r['test'] not in final_names]+linkchecks;verify['passed']=len(verify['tests']);verify['checked_at_utc']=now();emit(OPS/'verification.json',verify)
    make_reports(before,verify,task,final)
    snap=OPS/'source_snapshot/operations.py';snap.parent.mkdir(parents=True,exist_ok=True);snap.write_bytes(Path(__file__).read_bytes())
    receipt=dict(completed_at_utc=now(),state='VERIFIED',source=dict(file=Path(__file__).relative_to(ROOT).as_posix(),sha256=sha(__file__),snapshot=snap.relative_to(ROOT).as_posix()),reports={p.name:sha(p) for p in [OUT/'V29_OPERATIONAL_STATUS.md',OUT/'V29_FORWARD_LEDGER.md']},checks_passed=verify['passed'],runtime_files_unchanged=len(before['runtime']),runtime_bytes_unchanged=sum(r['bytes'] for r in before['runtime'].values()),v28_sealed_files_unchanged=before['v28_sealed']['files'],v28_manifest_sha256=before['v28_sealed']['manifest_sha256'],wrapper_sha256=before['wrapper_sha256'],scheduler_before_after_sha256=task['TaskXmlSha256'],original_issues=17,original_v5_settlement_records=2,shared_market_windows=1,pending_original_records=13,new_forecasts=0,new_settlements=0,new_schedulers=0,scheduler_changed=False,task_invocations=0,repairs=0,panel_changes=0,promotions=0,credential_reads=0,market_data_calls=0,orders=0,old_runtime_writes=0,source_frozen_for_parent_manifest=True)
    emit(OPS/'completion.json',receipt);print(json.dumps(receipt,indent=2),flush=True)

def make_reports(before,verify,task,final):
    settlement=read(OPS/'settlement-verification.json');score='| Original law | p(up) | Predicted mean | Brier | Log loss | CRPS |\n|---|---:|---:|---:|---:|---:|\n'
    for row in settlement['settlements']:
        s=row['scores'];score+=f"| `{row['key']}` | {s['p']:.15f} | {s['predicted_mean']:.15f} | {s['brier']:.15f} | {s['log_loss']:.15f} | {s['crps']:.15f} |\n"
    tests='| Audit | Passed |\n|---|---|\n'+''.join(f"| {r['test']} | Yes |\n" for r in verify['tests'])
    status=f'''# V29 operational status — read-only audit

Verified {now()}. **All {verify['passed']} checks passed. The existing scheduler, entire forward runtime, operational wrapper and sealed V28 record remained unchanged.** V29 performed no repair, task launch, settlement, forecast issuance, data acquisition, credential access, panel change, promotion, deployment, alert or order. Operational verification is separate from the new research results.

The existing task is `Codex_NIFTY_V26_Forecast_Only_2026`, state {final['State']}. Its action remains `C:\\Python3\\pythonw.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 scheduled`. Before/after XML has the same SHA-256 `{task['TaskXmlSha256']}`. Wrapper SHA-256 remains `{before['wrapper_sha256']}`. Exactly one matching NIFTY forecast task is registered. [Before readback](operations/live-task.json), [after readback](operations/scheduler-after.json), [before XML](operations/scheduler-before.xml), [after XML](operations/scheduler-after.xml).

Triggers remain explicitly IST(+05:30): daily08:15 preparation from November27 and daily18:05 settlement from November26; both stop2026-12-31T23:59:59+05:30. Native information cutoff is08:55 and issue window09:10–09:11:15. Next scheduled trigger is **November30 12:35UTC =18:05IST**, not an observed execution at this audit; next morning trigger is December1 08:15IST. InteractiveToken/Limited, IgnoreNew,90-minute limit, no stored password, StartWhenAvailable=false and WakeToRun=false remain unchanged. The machine must be awake, user signed in, network and required primary-source data available. The next trigger is not an execution guarantee. No catchup issue was attempted.

Actual event153 warnings at November30 12:04:42IST record missed schedules. Historical LastTaskResult remains2147946720(0x800710E0), with LastRunTime field06:34:42UTC and NumberOfMissedRuns0. Live querying succeeds; these events are not a blanket permission restriction or proof of Python execution. The November26 evening task receipt finished12:35:21UTC but its old source cache omitted the completed26th and left V5 outcomes blocked. V27's preserved repair, not V29, refreshed verified cache and fixed blocked-result reporting. Latest retained wrapper receipt is the November30 manual idempotent settlement smoke check, finished07:46:53UTC with no blocked rows. No new execution or issue receipt has appeared since the V28 audit. [Scheduler events](operations/scheduler-events.json), [copied execution/ledger evidence](operations/audit-copies.json).

Before/after hashing covers **all {len(before['runtime'])} files ({sum(r['bytes'] for r in before['runtime'].values()):,} bytes) in the existing forward runtime**, including cached sources, state/laws, ledgers, immutable settlements, source-custody objects and execution receipts. Every file path, size and SHA-256 is unchanged. All {before['v28_sealed']['files']} sealed V28 artifact/linked files and its manifest remain exact; all178 files in the newly sealed V27 review also verify. No protected file was written. [Before snapshot](operations/before.json), [after snapshot](operations/after-final.json), [V27 checks](operations/v27-integrity.json).

The forward ledger preserves **17 original issue records, two unchanged V5 settlement records on one shared weekly window,13 original records still pending, and zero new issues/orders**. Original probabilities, full laws, timestamps and native/late classifications remain exact. Both V5 laws issued2026-11-18T22:51:50.449640+05:30 target November19,20,23,25,26 from reference25227.95. Authentic completed November26 close25884.50 gives+2.602470672408974%. Settlement append times remain November30 07:33:15.423050UTC(L01) and07:33:15.542452UTC(I03), after the original November26 18:00IST guard. V29 neither settles again nor backdates an issue.

{score}
Read-only verification confirms the original issue SHA, both unchanged settlement-file hashes, exact immutable outcome receipt hashes and14 nested source-body/sidecar bindings. Official/authenticated OHLC agree within0.05points on every reference/target date; independent scalar CDF-integral scores agree within7.12e-17. V27's disclosed timestamp-only exact-SHA recovery of the reused receipt is preserved through its append-only custody mapping, with no settlement-byte rewrite. [Settlement audit](operations/settlement-verification.json).

The frozen `V26-panel001` is unchanged: historical_symmetric252 at5/21; exact_v14,v18_corporate_native,component_location_only at5; anchor_aggregate_position,v23_sign_reweighted at21; risk_raw_iv,risk_fixed_iv_rv at5; risk_GJR,risk_student_EGARCH at21. The retained11-law November26 snapshot is a late rehearsal, not a fresh November30 forecast. Its source/code/preparation/law hashes verify. Risk event/point models retain their own target labels; no fullOHLC claim is added. Gaussian EGARCH remains staged only.

The four blocked production families are audited without repair: full V23 direction still needs exact17-field current/newly matured states, original six-market DAX-total-return dispersion and option-surface handoff; V24 rolling needs source-bound fresh donors and exact current V21 parent; GIFT needs genuinely timely new-day capture and its source-bound adapter; VAR needs current six-feature/prequential-log-mean/joint-residual/monthly-state continuation and full-law replay. Retained V27 engineering evidence remains unchanged:7 GIFT matured residual rows from2113 authenticated5m candles,3 historical VAR state refits,217 exact V24 rolling laws and217 future-donor sentinels. None is repaired or promoted in V29. [Exact retained model gates](operations/blocked-models.json).

The independent clock/calendar/cache/blocked-result checks use named-definition AST isolation and writer/acquisition spies, with no operational module entrypoint imported. The actual late clock refuses issuance/scheduling before acquisition; original calendar tests refuse2027 endpoints and December horizon overflow. Known omitted observed2025-02-01 special-session early warmup remains disclosed and unmodified. No credential is read and no market-data network call is made. Future task writes remain outside this research run under `artifacts/nifty_forecast_v26/forward_runtime`. [All checks](operations/verification.json), [current facts](operations/current-facts.json).

{tests}
'''
    # Preserve inline paths/identifiers and scientific notation when spacing prose.
    parts=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\)|(?<!\w)\d+(?:\.\d+)?[eE][+-]?\d+\b)',status)
    for i in range(0,len(parts),2):
        s=parts[i]
        for a,b in [('daily08','daily 08'),('daily18','daily 18'),('November27','November 27'),('November26','November 26'),('November30','November 30'),('December1','December 1'),('stop2026','stop 2026'),('is08','is 08'),('window09','window 09'),('12:35UTC','12:35 UTC'),('18:05IST','18:05 IST'),('08:15IST','08:15 IST'),('09:11:15IST','09:11:15 IST'),('12:04:42IST','12:04:42 IST'),('remains214','remains 214'),('field06','field 06'),('06:34:42UTC','06:34:42 UTC'),('NumberOfMissedRuns0','NumberOfMissedRuns 0'),('finished12','finished 12'),('finished07','finished 07'),('12:35:21UTC','12:35:21 UTC'),('07:46:53UTC','07:46:53 UTC'),('completed26th','completed 26th'),('all178','all 178'),('window,13','window, 13'),('issued2026','issued 2026'),('November19','November 19'),('reference25227','reference 25227'),('close25884','close 25884'),('gives+','gives +'),('and07','and 07'),('and14','and 14'),('within0','within 0'),('0.05points','0.05 points'),('within7','within 7'),('at5','at 5'),('at21','at 21'),('retained11','retained 11'),('exact17','exact 17'),('unchanged:7','unchanged: 7'),('from2113','from 2113'),('authenticated5m','authenticated 5-minute'),('candles,3','candles, 3'),('refits,217','refits, 217'),('and217','and 217'),('refuse2027','refuse 2027'),('observed2025','observed 2025')]:s=s.replace(a,b)
        s=s.replace('event153','event 153');s=re.sub(r',(?=[A-Za-z])',', ',s);parts[i]=s
    (OUT/'V29_OPERATIONAL_STATUS.md').write_text(''.join(parts),encoding='utf-8')
    ledger=read(LIVE/'forward/ledger.json');opening=ledger['opening_settlements_preserved_exactly'][0];rows='| # | Original identity | Horizon | Target | Preserved disposition |\n|---:|---|---:|---|---|\n'
    for i,r in enumerate(ledger['original_issues'],1):
        days=r.get('target_sessions',[]);target=r.get('target') or (days[-1] if days else '');label=(r.get('version') or 'V23-issued')+'/'+str(r.get('model') or r.get('name') or r.get('key'));state='Pending own original target18:00IST guard'
        if r.get('realized_return') is not None:state='Original resolved row preserved'
        if r.get('version')=='V5' and r.get('key') in ['h5-L01','h5-I03_nosize']:state='Original V27 append-only settlement unchanged'
        if r.get('model')=='V17_GIFT_0855_anchored_opening_gap':state='Original opening-only settlement unchanged'
        rows+=f"| {i} | `{label.replace('|',chr(92)+'|')}` | {r.get('horizon',len(days))} | {target} | {state} |\n"
    forward=f'''# V29 forward ledger — read-only verification

Checked {now()}. **17 original issue records, two unchanged V5 settlements, one shared V5 weekly market window,13 pending original forecast records, zero new forecasts/settlements/orders.** V29 does not invoke the forecasting task or modify any original record. [Exact audit copies](operations/audit-copies.json), [complete runtime hashes](operations/after-final.json).

{rows}
Original V4 weekly late diagnostic settlement remains exact (November25 return0.017010406737200334); its December17 monthly target remains pending. The genuine November26 GIFT opening-only issue remains exact: reference{opening['reference_close']:.2f}, opening{opening['realized_open']:.2f}, gap{opening['realized_gap']:.15f}, p{opening['p']}, mean{opening['mean']:.15f}, median{opening['median']:.15f}, Brier{opening['brier']:.15f}, logloss{opening['log_loss']:.15f}, CRPS{opening['crps']:.15f}, absolute mean error{opening['mae']:.15f}. Its scope remains one opening target, not a weekly/monthly close result.

Both V5 weekly laws originally issued November18 22:51:50.449640IST target November19,20,23,25,26 against reference25227.95. Verified completed November26 close25884.50 gives0.02602470672408974(+2.602470672408974%). Unchanged actual append times are November30 07:33:15.423050UTC and07:33:15.542452UTC, after their original November26 18:00IST guard. Both original laws and issue hash remain exact; V29 creates no duplicate settlement.

{score}
The two V5 models share one observed weekly outcome window. Pending entries also overlap; neither record counts nor the original V4/GIFT resolved records form a large independent sample or establish directional skill. V29 verifies source/law/receipt custody and score arithmetic only. Native/late classifications, original probabilities, complete laws and append-only settlement metadata remain unchanged. [Settlement verification](operations/settlement-verification.json).

Existing scheduler state is {final['State']}; action and before/after XML are identical. Next November30 18:05IST trigger is scheduled, not claimed executed. No task launch, scheduler repair, panel change, model promotion, alert, credential read or data request was performed. Frozen `V26-panel001` and the staged-only Gaussian candidate remain separate. The four blocked configurations retain their exact unresolved production gates; V29 audits their prior state without repair. [Operational audit](V29_OPERATIONAL_STATUS.md), [current facts](operations/current-facts.json).

The entire {len(before['runtime'])}-file runtime, wrapper and {before['v28_sealed']['files']}-file sealed V28 record are unchanged across the audit boundary. All V29 evidence is written only under this new research run. Future automated outputs remain outside it in `artifacts/nifty_forecast_v26/forward_runtime`. [Verification](operations/verification.json), [completion](operations/completion.json).
'''
    for a,b in [('window,13','window, 13'),('November25','November 25'),('return0','return 0'),('December17','December 17'),('November26','November 26'),('reference25227','reference 25227'),('opening25873','opening 25873'),('gap0','gap 0'),('p0.','p 0.'),('mean0.','mean 0.'),('median0.','median 0.'),('Brier0.','Brier 0.'),('logloss0.','log loss 0.'),('CRPS0.','CRPS 0.'),('error0.','error 0.'),('November18','November 18'),('November19','November 19'),('November30','November 30'),('close25884','close 25884'),('gives0','gives 0'),('and07','and 07'),('18:05IST','18:05 IST')]:forward=forward.replace(a,b)
    (OUT/'V29_FORWARD_LEDGER.md').write_text(forward,encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase',choices=['audit','finalize']);a=p.parse_args()
    if a.phase=='audit':audit()
    else:finalize()

if __name__=='__main__':main()
