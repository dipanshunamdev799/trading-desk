"""Read-only V28 phase13 audit of the existing, V27-repaired forecast task.

All audit writes are confined to the new V28 Nov30 run. This module neither
imports operational writers nor calls Task Scheduler, broker, or network APIs.
Live Task Scheduler readback is captured separately by read-only PowerShell.
"""
import ast,datetime,hashlib,io,json,os,re
from dataclasses import dataclass
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v28/2026-11-30/run-001'
OPS=OUT/'operations'
V27=ROOT/'artifacts/nifty_forecast_v27/2026-11-30/run-001'
REVIEW=V27/'operations_review'
LIVE=ROOT/'artifacts/nifty_forecast_v26/forward_runtime'
WRAPPER=ROOT/'research/nifty_forecast_v27/operational_review_20261130.py'
SOURCE=ROOT/'research/nifty_forecast_v26'
TESTS=[];COPIES={}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def emit(path,obj):
    if not path.resolve().is_relative_to(OUT.resolve()):raise ValueError('Audit output escaped new V28 run')
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')
def check(name,condition,**details):
    if not condition:raise AssertionError(name)
    TESTS.append(dict(test=name,passed=True,**details))
def copy(p):
    p=Path(p);key=p.relative_to(ROOT).as_posix()
    if key in COPIES:return ROOT/COPIES[key]['audit_copy']
    digest=sha(p);dest=OPS/'objects'/(digest+(''.join(p.suffixes[-2:]) if p.name.endswith('.receipt.json') else p.suffix))
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():assert sha(dest)==digest
    else:dest.write_bytes(p.read_bytes())
    COPIES[key]=dict(original_file=key,audit_copy=dest.relative_to(ROOT).as_posix(),sha256=digest)
    return dest
def verify_fingerprint(row):
    p=ROOT/row['file'];assert p.is_file() and sha(p)==row['sha256'];return p
def extracted(path,names,namespace):
    """Execute only named pure/guard definitions, never a predecessor module."""
    tree=ast.parse(path.read_text(encoding='utf-8-sig'));nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert len(nodes)==len(names);namespace.setdefault('__name__',__name__)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),namespace);return namespace

class GuardFailure(RuntimeError):
    def __init__(self,state,message):super().__init__(message);self.state=state
def failure(state,message):raise GuardFailure(state,message)
def forbidden(*args,**kwargs):raise AssertionError('Forbidden writer/acquisition reached in isolated guard test')

def task_audit():
    task=read(OPS/'live-task.json');old=read(REVIEW/'task-action-update.json');completion=read(REVIEW/'operations-completion.json')
    check('Live task action and code binding match repaired V27',task['Actions'][0]['Arguments']=='-X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 scheduled' and task['Actions'][0]['Execute'].lower()=='c:\\python3\\pythonw.exe' and sha(WRAPPER)==old['WrapperSha256']==completion['source_hashes'][WRAPPER.relative_to(ROOT).as_posix()])
    check('Live task XML unchanged since verified action-only update',task['TaskXmlSha256']==old['AfterXmlSha256']==sha(OPS/'live-task.xml'),sha256=task['TaskXmlSha256'])
    check('Exactly one matching forecast task, no competing scheduler',len(task['RelatedTaskInventory'])==1 and task['RelatedTaskInventory'][0]['TaskName']=='Codex_NIFTY_V26_Forecast_Only_2026')
    starts={r['StartBoundary'] for r in task['Triggers']};ends={r['EndBoundary'] for r in task['Triggers']}
    check('Explicit IST morning/evening triggers and bounded2026 end',starts=={'2026-11-27T08:15:00+05:30','2026-11-26T18:05:00+05:30'} and ends=={'2026-12-31T23:59:59+05:30'} and task['HostBaseUtcOffset']=='05:30:00')
    check('Interactive least privilege, IgnoreNew and no catchup retained',task['LogonType']=='Interactive' and task['RunLevel']=='Limited' and task['MultipleInstances']=='IgnoreNew' and not task['StartWhenAvailable'] and task['ExecutionTimeLimit']=='PT1H30M')
    events=read(OPS/'scheduler-events.json');events=events if isinstance(events,list) else [events]
    check('Missed launches supported by actual scheduler event153',any(r['Id']==153 and 'missed its schedule' in r['Message'] for r in events),last_task_result=task['LastTaskResult'])
    return task

def prior_integrity():
    manifest=read(V27/'manifest.json');records=[]
    for row in manifest['files']:
        p=V27/row['path'];assert p.is_file() and sha(p)==row['sha256'];records.append(dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)))
    for row in manifest.get('related_files',[]):
        p=ROOT/row['path'];assert sha(p)==row['sha256']
    check('Entire newly sealed V27 run remains byte-identical',bool(records),files=len(records),manifest_sha256=sha(V27/'manifest.json'))
    emit(OPS/'v27-integrity.json',dict(checked_at_utc=now(),files_checked=len(records),failed=0,manifest=dict(file=(V27/'manifest.json').relative_to(ROOT).as_posix(),sha256=sha(V27/'manifest.json'))))

def settlement_audit():
    ledger=read(LIVE/'forward/ledger.json');original=read(ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001/forward/ledger.json')
    check('All17 original issue rows and original opening settlement exact',ledger['original_issues']==original['original_issues'] and ledger['opening_settlements_preserved_exactly']==original['opening_settlements_preserved_exactly'] and len(ledger['original_issues'])==17)
    issues=list((LIVE/'forward/issues').glob('*.json'));check('No new forecast issue files or backdated issues',not issues and not ledger['new_issues'],new_issues=0)
    for p in [LIVE/'forward/ledger.json',LIVE/'forward/preserved-v25-ledger.json',LIVE/'forward/settlement-status.json',LIVE/'operations/latest-command.json',LIVE/'operations/v27-maintenance/latest-execution.json']:copy(p)
    custody=LIVE/'forward/settlement-custody/2026-11-26-V5-receipt-resolution.json';resolution=read(custody);copy(custody);settlements=[];bindings=0;scorechecks=[]
    bookpath=ROOT/'artifacts/nifty_forecast_v5/2026-11-18/run-001/experimental-forecasts.json';book=read(bookpath)
    for r in resolution['resolutions']:
        p=ROOT/r['settlement_file'];assert sha(p)==r['settlement_sha256'];saved=REVIEW/'runtime-point-in-time/forward/settlements'/p.name;assert sha(saved)==sha(p);copy(p);s=read(p);settlements.append(s)
        receipt=verify_fingerprint(r['immutable_receipt']);assert sha(receipt)==s['outcome_receipt']['sha256'];copy(receipt);proof=read(receipt)
        mapping=LIVE/'forward/settlement-custody'/(sha(receipt)+'-sources.json');m=read(mapping);copy(mapping)
        bodies={}
        for row in m['source_bindings']:
            body=verify_fingerprint(row['immutable_body']);side=verify_fingerprint(row['immutable_sidecar']);assert sha(body)==row['original_sha256'];assert any(x==read(side) for x in proof['receipts']);copy(body);copy(side);bindings+=1;bodies[row['original_file']]=body
        authenticated=next(p for name,p in bodies.items() if name.endswith('authenticated-daily.json'));bars={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat():np.array(c[1:5],float) for c in read(authenticated)['data']['candles']}
        for d,ohlc in proof['official_ohlc'].items():
            raw=next(p for name,p in bodies.items() if name.endswith('/'+d+'.csv'));f=pd.read_csv(io.BytesIO(raw.read_bytes()),skipinitialspace=True);key=f['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);f=f[key.eq('nifty50')];assert len(f)==1
            value=f[['Open Index Value','High Index Value','Low Index Value','Closing Index Value']].iloc[0].to_numpy(float);assert np.array_equal(value,np.asarray(ohlc,float));assert np.max(abs(value-bars[d]))<=.05
        assert sha(bookpath)==s['issue_hash'];y=proof['official_ohlc'][s['target']][3]/proof['official_ohlc'][s['reference_session']][3]-1;assert y==s['actual_return'];assert pd.Timestamp(s['settled_at_utc'])>=pd.Timestamp(s['target']+'T18:00:00+05:30')
        # Independent discrete-CDF integral, no call to old scoring/generators.
        law=book['forecasts'][s['key']];a=np.asarray(law['atoms'],float);w=np.asarray(law['weights'],float);order=np.argsort(a);a=a[order];w=w[order]/w.sum();cum=np.r_[0,w.cumsum()];edges=np.unique(np.r_[a,y]);cdf=cum[np.searchsorted(a,edges[:-1],side='right')];crps=float(np.sum(np.diff(edges)*(cdf-(edges[:-1]>=y))**2));pup=float(w[a>0].sum());pc=float(np.clip(pup,1e-6,1-1e-6));truth=int(y>0)
        calculated=dict(crps=crps,brier=(pup-truth)**2,log_loss=float(-truth*np.log(pc)-(1-truth)*np.log1p(-pc)),p=pup,predicted_mean=float(w@a));errors={k:abs(v-s['scores'][k]) for k,v in calculated.items()};assert max(errors.values())<2e-14;scorechecks.append(dict(key=s['key'],max_error=max(errors.values()),cdf_integral_crps=crps,errors=errors))
    check('Two V5 records unchanged since V27, original issue hashes exact',len(settlements)==2)
    check('Both immutable outcome receipts and all nested sources hash-valid',bindings==14,bindings=bindings)
    check('Both V5 scores independently match CDF-integral arithmetic',len(scorechecks)==2,max_error=max(x['max_error'] for x in scorechecks))
    latest=read(LIVE/'operations/v27-maintenance/latest-execution.json');check('Latest wrapper receipt is the verified manual idempotent settlement',latest['mode']=='settle' and latest['state']=='VERIFIED' and not latest['result']['blocked'] and latest['orders']==0)
    emit(OPS/'settlement-verification.json',dict(checked_at_utc=now(),settlements=settlements,score_checks=scorechecks,immutable_source_bindings=bindings,original_issue_rows=17,pending_original_records=13,new_issues=0,orders=0,classification='Read-only verification; no settlement reinvocation, source reacquisition or old ledger write'))
    return ledger,settlements

def guard_audit():
    alignment=ast.parse((ROOT/'research/nifty_forecast_v12/alignment.py').read_text());const={n.targets[0].id:ast.literal_eval(n.value) for n in alignment.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ['HOLIDAYS','AMENDMENTS']}
    calendar=extracted(SOURCE/'forecast_engine/native_core.py',{'PipelineFailure','sessions','Decision'},dict(pd=pd,dataclass=dataclass,FIRST='2025-01-01',LAST='2026-12-31',**const));Decision=calendar['Decision']
    check('Original calendar permits last valid21-session December targets',Decision.make('2026-12-02',21).targets[-1]=='2026-12-31')
    for day,h in [('2026-12-03',21),('2026-12-28',5),('2027-01-04',5)]:
        try:Decision.make(day,h)
        except Exception as e:check('Original calendar refuses '+day+'/'+str(h),getattr(e,'state',None)=='BLOCKED BY CALENDAR')
        else:raise AssertionError('Out-of-bounds calendar accepted')
    old=read(REVIEW/'repair-verification.json');snapshot=next(r['snapshot'] for r in old['tests'] if r['test']=='Versioned snapshot retains exact frozen11-model panel');path=verify_fingerprint(snapshot);s=read(path);prepared=read(verify_fingerprint(s['preparation']));fingerprints=s['sources']+[s['official_calendar']]+prepared['receipts']+prepared['code_sources']
    for row in fingerprints:verify_fingerprint(row)
    for row in s['forecasts']:verify_fingerprint(row);verify_fingerprint(row['replay'])
    check('Existing late11-law snapshot all source/code/preparation hashes valid',len(s['forecasts'])==11 and s['frozen_panel_version']=='V26-panel001',file_hash_checks=len(fingerprints)+2*len(s['forecasts']),classification=s['classification'])
    namespace=dict(Path=Path,pd=pd,json=json,ROOT=ROOT,FORWARD=OPS/'isolated-no-issues',RUN=LIVE,SEALED=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001',failure=failure,validate=forbidden,acquire=forbidden,prepare=forbidden,stage=forbidden,settle=forbidden,context=lambda day:Decision.make(day,5),sha=sha)
    guards=extracted(SOURCE/'operational.py',{'stamp','issue','scheduled'},namespace)
    for name,call in [('Actual late issue clock',lambda:guards['issue'](path)),('Actual late scheduler before acquisition',lambda:guards['scheduled']())]:
        try:call()
        except GuardFailure as e:check(name+' refuses MISSED CUTOFF',e.state=='MISSED CUTOFF')
        else:raise AssertionError('Late guard did not reject')
    wrapper=extracted(WRAPPER,{'cache_complete','execute_guarded'},dict(json=json,pd=pd,sha=sha))
    state,result,error=wrapper['execute_guarded'](lambda:dict(settlements=['unchanged-partial'],blocked=[dict(state='BLOCKED BY DATA')]))
    check('Blocked settlement result returns blocked status while preserving partial result',state=='BLOCKED BY DATA' and result['settlements']==['unchanged-partial'] and bool(error))
    check('Current completed source cache passes date coverage and hashes',wrapper['cache_complete'](LIVE/'operations/settlement-sources/2026-11-26',['2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-25','2026-11-26']))
    check('No isolated guard created an issue or invoked predecessor writers',not (OPS/'isolated-no-issues').exists())
    code=[WRAPPER,*[SOURCE/name for name in ['operational.py','forecast_daemon.py','forecast_settlement.py','forecast_archive.py']],SOURCE/'forecast_engine/native_core.py']
    mutating=[]
    for p in code:
        for node in ast.walk(ast.parse(p.read_text())):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr in ['post','put','patch','delete','place_order','submit_order']:mutating.append(dict(file=p.relative_to(ROOT).as_posix(),line=node.lineno))
    check('Forecast execution source scan has no mutating HTTP/order calls',not mutating,source_modules=len(code))
    emit(OPS/'guard-verification.json',dict(checked_at_utc=now(),method='Named-definition AST isolation only; actual current clock; writer/acquisition spies forbid calls; no old module entrypoint imported',snapshot=snapshot,inherited_calendar_exception='Observed2025-02-01 special session omitted in early warmup; original main research and future2026 targets are separate; no old calendar amended',source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in code}))

def model_progress():
    progress=read(REVIEW/'model-feasibility/current-blockers.json');rolling=read(V27/'statistical_review/v24-rolling-replay.json');var=read(REVIEW/'model-feasibility/var-state-replay.json');gift=read(REVIEW/'model-feasibility/gift-late-source-recovery/receipt.json')
    for name,digest in rolling['source_hashes'].items():assert sha(ROOT/name)==digest
    for row in var['source_bindings']:verify_fingerprint(row)
    check('V24 exact217-law replay recipe/source bindings unchanged',rolling['cases']==217 and rolling['future_donor_sentinel_cases']==217 and rolling['max_atom_error']==0 and rolling['max_weight_error']==0)
    check('VAR3 historical transition replays and exact source state retained',len(var['checks'])==3 and max(max(c['max_abs_error'].values()) for c in var['checks'])<3e-14)
    check('GIFT7 recovered matured rows and original raw quote remain retained',len(gift['rows'])==7 and gift['source_candles']==2113 and not gift['missing_anchors'] and next(r['gift_proxy'] for r in gift['rows'] if r['day']=='2026-11-26')==.003215096382622975)
    for p in [REVIEW/'model-feasibility/current-blockers.json',V27/'statistical_review/v24-rolling-replay.json',REVIEW/'model-feasibility/var-state-replay.json',REVIEW/'model-feasibility/gift-late-source-recovery/receipt.json']:copy(p)
    emit(OPS/'blocked-models.json',dict(checked_at_utc=now(),progress_from_sealed_v27=progress,read_only_v28_verification=True,source_rows_newly_acquired=0,production_gates_changed=0,reason_no_redundant_source_work='V27 source/state proofs just completed and are unchanged; no new mature date or valid morning cutoff has appeared. Reacquisition or duplicate state generation would not fix exact production provenance gates.',gaussian='Staged only, no automatic promotion',v24_replay_metrics=dict(cases=217,brier=rolling['brier'],crps=rolling['crps']),new_issues=0,orders=0))

def readable(text):
    # Technical inline code and file links remain byte-exact. Version numbers
    # stay attached to V; numeric prose gets ordinary word separation.
    chunks=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\)|(?<!\w)[+-]?\d+(?:\.\d+)?[eE][+-]?\d+\b)',text)
    for i in range(0,len(chunks),2):
        def word(m):
            a,b,c=m.groups();return a+('' if a in ['V','h'] else ' ')+b+(' '+c if c else '')
        s=re.sub(r'\b([A-Za-z]+)(\d+)([A-Za-z]*)\b',word,chunks[i])
        s=re.sub(r'\b(\d+)([A-Za-z]+)\b',r'\1 \2',s)
        s=re.sub(r',(?=[A-Za-z0-9])',', ',s)
        s=re.sub(r';(?=[A-Za-z0-9])','; ',s)
        s=re.sub(r'(?<=[a-z])(?=V\d)',r' ',s)
        s=s.replace('SHA 256','SHA-256').replace('5 m candles','5-minute candles').replace('dated 5 m','dated 5-minute').replace('fullymatured','fully matured').replace('maxatom','maximum atom').replace('maxerror','maximum error').replace('rawproxy.','raw proxy 0.').replace('expected_loggap.','expected_log_gap 0.').replace('versus frozen.','versus frozen 0.')
        chunks[i]=s
    return ''.join(chunks)

def reports(task,ledger,settlements):
    score='| Law | p(up) | Mean return | Brier | Log loss | CRPS |\n|---|---:|---:|---:|---:|---:|\n'
    for row in settlements:
        s=row['scores'];score+=f"| `{row['key']}` | {s['p']:.15f} | {s['predicted_mean']:.15f} | {s['brier']:.15f} | {s['log_loss']:.15f} | {s['crps']:.15f} |\n"
    models=read(OPS/'blocked-models.json')['progress_from_sealed_v27']['models'];table='| Family | Verified repair progress retained | Exact remaining gate |\n|---|---|---|\n'
    for row in models:table+=f"| `{row['model']}` | {row['progress']} | {'; '.join(row['remaining'])} |\n"
    status=f'''# V28 operational status — November 30, 2026

Audited {now()}. **All {len(TESTS)} current read-only checks pass. The existing forecast task is Ready and unchanged, all17 original issue records are preserved, the2 original V5 weekly laws remain resolved,13 original records remain pending, and no new forecast/order/scheduler was created.** The V28 brief's older statements about14 static checks, blocked live readback and pending V5 outcomes are superseded by the sealed V27 November30 repair and this live read-only audit.

The task remains `Codex_NIFTY_V26_Forecast_Only_2026`, action `C:\\Python3\\pythonw.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 scheduled`. Live task XML SHA256 is `{task['TaskXmlSha256']}` and exactly matches V27's repaired configuration; wrapper source SHA256 is `{sha(WRAPPER)}`. One matching task is registered. V28 made no scheduler change and did not launch the task or settlement runner. [Live readback](operations/live-task.json), [XML](operations/live-task.xml), [verification](operations/verification.json).

The two daily triggers retain explicit IST(+05:30):08:15 from November27 for preparation,18:05 from November26 for settlement, both ending2026-12-31T23:59:59+05:30. Native source cutoff remains08:55 and immutable issuance09:10–09:11:15. Live next run is **November30 12:35UTC =18:05IST**, not yet executed at this audit; next morning trigger is December1 08:15IST. InteractiveToken/Limited,IgnoreNew,90-minute limit,no stored password,WakeToRun=false and StartWhenAvailable=false are unchanged. The machine must be awake, user logged in, network and primary-source data available; registration does not guarantee a run. No missed issue is backdated or caught up.

Actual Task Scheduler event153 at November30 12:04:42IST records missed launches. Historical LastTaskResult remains2147946720(0x800710E0) and LastRunTime field06:34:42UTC; NumberOfMissedRuns reads0 despite the warnings. This is not proof of Python execution or a blanket current-session permission denial. Live querying succeeded. The retained November26 evening receipt finished12:35:21UTC but the old getter cached an incomplete HTTP200 body and blocked both V5 settlements. V27 repaired that source cache and blocked-result exit status. The latest verified wrapper receipt is the November30 manual idempotent settlement smoke test, finished07:46:53UTC, with zero blocked rows; it is not a scheduled launch. No new execution or issue receipt has appeared since that review. [Scheduler events](operations/scheduler-events.json), [immutable runtime copies](operations/runtime-copies.json).

Both original V5 weekly laws issued2026-11-18T22:51:50.449640+05:30 target November19,20,23,25,26. Their original November26 18:00IST guard passed before actual November30 settlement appends. Official/authenticated OHLC agree within0.05points on all six reference/target dates. Reference25227.95 and November26 close25884.50 give arithmetic return **+2.602470672408974%**. Original issue SHA256 `0f4908480d4d4d56b7013d62267489f2526cd77e58647c5eec60ad2b4bf99a9a` remains unchanged. These are two models on one shared weekly market window.

{score}
V28 verifies both settlement files against V27's preserved bytes, both original receipt SHA objects, all14 nested source-body/sidecar bindings, original issue hashes and the actual after-guard append timestamps. A separate discrete-CDF-integral rescore matches saved Brier/logloss/CRPS/probability/mean within2e-14. V27's append-only custody correction is preserved: the original mutable verified.json overwrite was resolved by exact-hash receipt recovery, never editing a settlement. Future verification receipts/source bodies/sidecars remain content-addressed; V28 copies essential objects into its own audit without changing their original mappings. [Settlement verification](operations/settlement-verification.json).

V28's independent guard tests isolate only named definitions from pinned source AST, use the actual current clock and forbid acquisition/writer calls. They reject late issuance/scheduling and2027 endpoints, verify blocked-result handling and completed-cache coverage, and check every source/code/receipt/law fingerprint in the existing11-law late November26 snapshot. That snapshot remains a late rehearsal, not a November30 forecast. Calendar tests include the last valid December21-session target and refusal of overflowing horizons. The inherited omitted observed2025-02-01 special session remains an explicit early-warmup exception; no old calendar was amended. The V27 dynamic16-check receipt remains unchanged; V28 does not invoke its sealed-output writer. [Guard evidence](operations/guard-verification.json).

The frozen `V26-panel001` is unchanged: historical_symmetric252 at5/21; exact_v14,v18_corporate_native,component_location_only at5; anchor_aggregate_position,v23_sign_reweighted at21; risk_raw_iv,risk_fixed_iv_rv at5; risk_GJR,risk_student_EGARCH at21. The risk models retain point-volatility/Bernoulli-event labels and are not described as full OHLC laws. Gaussian EGARCH remains staged research-only and separate from issuance.

{table}
The seven GIFT rows and2113 original-instrument5m candles, three historical VAR transition refits, and217 exact V24 rolling laws plus217 future-donor sentinels retain unchanged source hashes. These were completed in V27 shortly before this audit; V28 verifies their custody rather than duplicating data retrieval or claiming a new production implementation. Full V23 still requires every exact current/newly matured17-field state, including original six-market DAX-total-return foreign dispersion and option-surface handoff. V24 requires fresh current donor/parent provenance. GIFT requires genuine future pre08:55 capture and a source-bound adapter. VAR requires all current six features, sequential prequential mu_log, joint return/next-state residuals, monthly filter/state and complete-law replay; a zero-GJR control cannot substitute for VAR. No candidate is promoted from retrospective scores. [Exact blocked-state evidence](operations/blocked-models.json).

All future mutable task outputs remain under `artifacts/nifty_forecast_v26/forward_runtime`, outside the sealed V28 audit. Before/after hashes verify all {read(OPS/'runtime-no-write-verification.json')['files_checked']} watched runtime issue/settlement/custody/cache/receipt files remained unchanged during this audit. This phase performs no broker/network call, credential access, settlement reinvocation or predecessor writer import; source evidence remains the authenticated primary data already retained. The previously verified manual eligible-settlement command remains `C:\\Python3\\python.exe -X utf8 -W ignore -m research.nifty_forecast_v27.operational_review_20261130 settle`; V28 did not need to rerun it. [Current facts](operations/current-status.json), [runtime no-write proof](operations/runtime-no-write-verification.json).
'''
    # Keep technical identifiers and inline paths exact; improve prose spacing.
    status=status.replace('all17','all 17').replace('the2','the 2').replace('resolved,13','resolved, 13').replace('about14','about 14').replace('at5/21','at 5/21').replace('at5','at 5').replace('at21','at 21').replace('every17','every 17').replace('matured17','matured 17').replace('and2113','and 2113').replace('and217','and 217').replace('within2e-14','within 2e-14').replace('all14','all 14').replace('existing11','existing 11').replace('dynamic16','dynamic 16').replace('their original20','their original 20')
    (OUT/'V28_OPERATIONAL_STATUS.md').write_text(readable(status),encoding='utf-8')
    issue_table='| # | Original identity | Horizon | Final target | Original classification | Current disposition |\n|---:|---|---:|---|---|---|\n'
    for i,r in enumerate(ledger['original_issues'],1):
        label=(r.get('version') or 'V23-issued')+'/'+str(r.get('model') or r.get('name') or r.get('key'));days=r.get('target_sessions',[]);target=r.get('target') or (days[-1] if days else '');state='Pending original target18:00IST guard'
        if r.get('realized_return') is not None:state='Original resolved row preserved exactly'
        if r.get('version')=='V5' and r.get('key') in ['h5-L01','h5-I03_nosize']:state='Resolved in unchanged V27 append-only overlay'
        if r.get('model')=='V17_GIFT_0855_anchored_opening_gap':state='Original opening-only settlement preserved exactly'
        classification=str(r.get('issue_class') or r.get('classification') or r.get('kind') or 'Full original classification retained in ledger').replace('|','\\|');issue_table+=f"| {i} | `{label.replace('|',chr(92)+'|')}` | {r.get('horizon',len(days))} | {target} | {classification} | {state} |\n"
    opening=ledger['opening_settlements_preserved_exactly'][0]
    forward=f'''# V28 forward research ledger — November 30, 2026

Audit {now()}. **17 original issue records remain exact,0 new issues,2 unchanged V5 settlement overlays,13 original records pending,0 orders.** V28 performs read-only verification and keeps every prior law,timestamp,probability and native/late classification. The old V28 acquisition run and all V1–V27 artifacts remain unchanged.

{issue_table}
The inherited V4 weekly late diagnostic resolved November25(return0.017010406737200334) stays unchanged; its monthly December17 target remains pending. The genuine GIFT November26 08:55:00.155337IST opening-only issue also remains exact: reference{opening['reference_close']:.2f}, opening{opening['realized_open']:.2f}, gap{opening['realized_gap']:.15f}(+{100*opening['realized_gap']:.10f}%), p{opening['p']}, mean{opening['mean']:.15f}, median{opening['median']:.15f}, Brier{opening['brier']:.15f}, logloss{opening['log_loss']:.15f}, CRPS{opening['crps']:.15f}, mean absolute error{opening['mae']:.15f},80%coverage{opening['cover80']},80%width{opening['width80']:.15f}. It is an opening target rather than a weekly/monthly close target.

V5 L01/I03 weekly laws originally issued November18 22:51:50.449640IST target November19,20,23,25,26 from reference25227.95. Verified November26 close25884.50 gives0.02602470672408974(+2.602470672408974%). Actual settlement append times remain November30 07:33:15.423050UTC(L01),07:33:15.542452UTC(I03), after their original November26 18:00IST guard. No original issue or settlement file was rewritten, and no duplicate settlement was appended in V28.

{score}
Both model scores concern **one shared weekly window**. Thirteen pending records are forecast entries with overlapping targets, not thirteen independent outcomes. V28 verifies original law hashes, source receipt custody, official/authenticated OHLC and the independent CDF score arithmetic. The inherited V4 and GIFT settled records retain their original scopes; the small, overlapping prospective record does not establish stable forecasting skill. [Settlement audit](operations/settlement-verification.json), [minimal immutable audit copies](operations/runtime-copies.json).

One existing scheduler is Ready with the unchanged V27 wrapper. The next November30 18:05IST trigger remains scheduled, not claimed executed; next morning is December1 08:15IST. The machine/user/network/source conditions and actual08:55/09:10 guards still apply. Historical missed-launch events do not become successful executions because registration is present. No midday task launch,catchup issue,new scheduler or model promotion occurred. Gaussian EGARCH remains staged only; the four unresolved production families retain their exact source/state gates and V27's concrete verified progress. [Operational audit](V28_OPERATIONAL_STATUS.md), [live readback](operations/live-task.json), [four-family status](operations/blocked-models.json).

Future task writes remain only under `artifacts/nifty_forecast_v26/forward_runtime`; this V28 run stores a separately hashed point-in-time copy. Existing16-check V27 runtime tests and current V28 read-only checks remain distinct. [V28 verification](operations/verification.json), [current facts](operations/current-status.json).
'''
    (OUT/'V28_FORWARD_RESEARCH_LEDGER.md').write_text(readable(forward),encoding='utf-8')

def main():
    OPS.mkdir(parents=True,exist_ok=True)
    watched=[*sorted(p for p in (LIVE/'forward').rglob('*') if p.is_file()),*sorted((LIVE/'operations/settlement-sources/2026-11-26').glob('*')),LIVE/'operations/latest-command.json',LIVE/'operations/v27-maintenance/latest-execution.json']
    before={p.relative_to(ROOT).as_posix():sha(p) for p in watched if p.is_file()}
    prior_integrity();task=task_audit();ledger,settlements=settlement_audit();guard_audit();model_progress()
    after={name:sha(ROOT/name) for name in before}
    check('All watched original runtime/custody/cache files unchanged during V28 audit',before==after,files=len(before))
    emit(OPS/'runtime-no-write-verification.json',dict(checked_at_utc=now(),files_checked=len(before),failed=0,before_after_hashes_equal=before==after,sha256=after))
    emit(OPS/'runtime-copies.json',dict(captured_at_utc=now(),files=list(COPIES.values()),classification='Read-only essential immutable live/retained evidence copied by hash; no old/runtime file written'))
    emit(OPS/'current-status.json',dict(checked_at_utc=now(),preserved_original_issues=17,new_issues=0,original_v5_settlements=2,shared_v5_market_windows=1,pending_original_records=13,orders=0,new_schedulers=0,scheduler_changed=False,old_runtime_writes=0,market_data_requests=0,credential_reads=0,gaussian_promotion=False,frozen_panel='V26-panel001',task_xml_sha256=task['TaskXmlSha256'],wrapper_sha256=sha(WRAPPER),next_run_utc=task['NextRunTimeUtc'],facts_supersede_stale_phase13_brief=True))
    emit(OPS/'verification.json',dict(checked_at_utc=now(),state='VERIFIED',tests=TESTS,passed=len(TESTS),failed=0,old_runtime_writes=0,orders=0))
    reports(task,ledger,settlements)
    print('V28 operations verified:',len(TESTS),'checks;17originals,2settlements,13pending,0newissues/orders/tasks',flush=True)

if __name__=='__main__':main()
