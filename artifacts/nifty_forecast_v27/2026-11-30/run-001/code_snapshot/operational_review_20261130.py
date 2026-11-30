"""Nov30 live operational audit and guarded stale-outcome-cache repair.

Writes a new V27 review and the existing mutable forward runtime only. No
V1–V28 sealed code/artifact is amended and no scheduler is created here.
"""
import argparse,datetime,hashlib,io,json,os,shutil,subprocess,sys,time
from pathlib import Path
from urllib.parse import quote
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import numpy as np
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v27/2026-11-30/run-001'
REVIEW=OUT/'operations_review'
RUNTIME=ROOT/'artifacts/nifty_forecast_v26/forward_runtime'
DAY='2026-11-26';DATES=['2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-25','2026-11-26']
LIVE=RUNTIME/'operations/v27-maintenance'

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def emit(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8')

def get(url,path,auth=None):
    headers={'User-Agent':'Mozilla/5.0','Accept':'application/json,text/csv,*/*'}
    if auth:headers['Authorization']='Bearer '+auth
    rec=dict(url=url,sent_at_utc=now())
    try:
        r=requests.get(url,headers=headers,timeout=(8,25));rec.update(status=r.status_code,received_at_utc=now(),server_date=r.headers.get('Date'))
        if not r.ok:emit(path.with_suffix(path.suffix+'.receipt.json'),rec);return None,rec
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(r.content);rec.update(file=path.relative_to(ROOT).as_posix(),sha256=sha(path));emit(path.with_suffix(path.suffix+'.receipt.json'),rec);return r.content,rec
    except requests.RequestException as exc:
        rec.update(error=type(exc).__name__,received_at_utc=now());emit(path.with_suffix(path.suffix+'.receipt.json'),rec);return None,rec

def refreshed_outcome():
    if pd.Timestamp.now(tz='Asia/Kolkata')<pd.Timestamp(DAY+'T18:00:00+05:30'):raise RuntimeError('Original18:00ISTguardnotpassed')
    from research.nifty_forecast_v24.forward import credential
    auth=credential()
    if not auth:raise RuntimeError('Read-onlycredentialunavailable')
    home=REVIEW/'fresh-sources'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')
    url='https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|Nifty 50',safe='')+'/days/1/'+DAY+'/'+DATES[0]
    body,authrec=get(url,home/'authenticated-daily.json',auth)
    if body is None:raise RuntimeError('Freshauthenticatedcompletedcandlesunavailable')
    bars={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat():np.array(c[1:5],float) for c in json.loads(body)['data']['candles']}
    if not set(DATES)<=set(bars):raise RuntimeError('Freshauthenticatedbodyisstillmissingcompletedtargets')
    receipts=[authrec];marks={};files=[home/'authenticated-daily.json',home/'authenticated-daily.json.receipt.json']
    for day in DATES:
        path=home/(day+'.csv');raw,rec=get(f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(day):%d%m%Y}.csv',path);receipts.append(rec)
        if raw is None:raise RuntimeError('Freshofficialarchiveunavailable:'+day)
        f=pd.read_csv(io.BytesIO(raw),skipinitialspace=True);key=f['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);f=f[key.eq('nifty50')]
        if len(f)!=1 or pd.to_datetime(f['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').iloc[0]!=day:raise RuntimeError('Officialidentity/datefailure:'+day)
        values=f[['Open Index Value','High Index Value','Low Index Value','Closing Index Value']].iloc[0].to_numpy(float)
        if not np.isfinite(values).all() or values.min()<=0 or np.max(abs(values-bars[day]))>.05:raise RuntimeError('Dual-sourceOHLCmismatch:'+day)
        marks[day]=values.tolist();files.extend([path,path.with_suffix('.csv.receipt.json')])
    proof=dict(state='VERIFIED',checked_at_utc=now(),original_guard=DAY+'T18:00:00+05:30',reference=25227.95,original_reference_matches=abs(marks[DATES[0]][3]-25227.95)<.05,official_ohlc=marks,receipts=receipts,classification='Freshcompletedoutcomereconstruction;notanewforecastorindependentoutcome')
    if not proof['original_reference_matches']:raise RuntimeError('OriginalV5referenceclosechanged')
    emit(home/'dual-source-verification.json',proof);return home,files,proof

def repair_and_settle():
    home,files,proof=refreshed_outcome();cache=RUNTIME/'operations/settlement-sources'/DAY
    if not cache.resolve().is_relative_to(RUNTIME.resolve()):raise RuntimeError('Runtimecacheescapedallowedroot')
    archive=REVIEW/'stale-cache-before-refresh'/home.name;archive.mkdir(parents=True,exist_ok=True)
    changed=[]
    for source in files:
        dest=cache/source.name
        if dest.exists():shutil.copy2(dest,archive/source.name)
        if source.suffix=='.json' and source.name.endswith('.receipt.json'):
            rec=json.loads(source.read_text());rec['file']=(cache/source.name.removesuffix('.receipt.json')).relative_to(ROOT).as_posix();data=json.dumps(rec,indent=2).encode()
        else:data=source.read_bytes()
        cache.mkdir(parents=True,exist_ok=True);temporary=dest.with_name(dest.name+'.nov30-refresh-tmp');temporary.write_bytes(data);os.replace(temporary,dest)
        changed.append(dict(file=dest.relative_to(ROOT).as_posix(),sha256=sha(dest)))
    emit(REVIEW/'cache-repair.json',dict(state='VERIFIED',repaired_at_utc=now(),reason='The18:05Nov26HTTP200authenticatedbodycontainedonlyNov18–25;unconditionalcache-reusepreventedcompletedNov26retry.',old_cache_preserved=archive.relative_to(ROOT).as_posix(),fresh_dual_source_receipt=(home/'dual-source-verification.json').relative_to(ROOT).as_posix(),changed_mutable_runtime_files=changed,sealed_files_changed=0,code_changed=0,new_schedulers=0,orders=0))
    # Set the runtime routing before importing the unchanged existing runner.
    import research.nifty_forecast_v26.forecast_daemon
    from research.nifty_forecast_v26.operational import settle
    result=settle();emit(REVIEW/'settlement-invocation.json',dict(invoked_at_utc=now(),mode='Existingunchangeddaemonsettlementfunction',result=result,orders=0))
    print('Freshdual-sourcesverified;unchangedrunnercompletedsettlements:',len(result['settlements']),'blocked:',len(result['blocked']),flush=True)
    return result

def immutable(path,data):
    """Create once; repeated calls must agree byte for byte."""
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        with path.open('xb') as f:f.write(data)
    except FileExistsError:
        if path.read_bytes()!=data:raise RuntimeError('Immutable object collision: '+str(path))
    return path

def freeze_receipt(path):
    raw=Path(path).read_bytes();digest=hashlib.sha256(raw).hexdigest()
    target=RUNTIME/'forward/settlement-custody/objects'/(digest+'.json')
    immutable(target,raw);bindings=[]
    # Keep the original receipt's SHA unchanged, and append a separate mapping
    # to immutable copies of every nested source body and its exact sidecar.
    for rec in json.loads(raw).get('receipts',[]):
        body=ROOT/rec['file'];expected=rec['sha256'];data=body.read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('Outcome source changed before immutable custody copy')
        home=RUNTIME/'forward/settlement-custody/source-objects';copy=immutable(home/(expected+'.body'),data)
        sidecar=body.with_suffix(body.suffix+'.receipt.json');side_raw=sidecar.read_bytes();side_hash=hashlib.sha256(side_raw).hexdigest();side=immutable(home/(side_hash+'.receipt.json'),side_raw)
        if json.loads(side_raw)!=rec:raise ValueError('Outcome source sidecar differs from the verified embedded receipt')
        bindings.append(dict(original_file=rec['file'],original_sha256=expected,immutable_body=dict(file=copy.relative_to(ROOT).as_posix(),sha256=sha(copy)),original_sidecar=sidecar.relative_to(ROOT).as_posix(),immutable_sidecar=dict(file=side.relative_to(ROOT).as_posix(),sha256=sha(side))))
    mapping=dict(verified_receipt=dict(file=target.relative_to(ROOT).as_posix(),sha256=digest),source_bindings=bindings,classification='Immutable source custody mapping; original verified receipt bytes unchanged')
    immutable(RUNTIME/'forward/settlement-custody'/f'{digest}-sources.json',json.dumps(mapping,indent=2).encode());return target

def repair_existing_custody():
    """Append a hash-exact resolution, never rewrite a settlement record.

    The original writer changed only checked_at_utc between two calls. Search
    the one-second interval preceding the first settlement for the exact old
    serialized timestamp; the original settlement SHA256 must match all bytes.
    This is explicitly a recovered receipt, not a new contemporaneous capture.
    """
    canonical=RUNTIME/'operations/settlement-sources'/DAY/'verified.json'
    current=canonical.read_bytes();doc=json.loads(current);first=RUNTIME/'forward/settlements/2026-11-26-V5-h5-L01.json'
    rows=[]
    for record in sorted((RUNTIME/'forward/settlements').glob(DAY+'-V5-*.json')):
        row=json.loads(record.read_text());expected=row['outcome_receipt']['sha256'];raw=current;method='Existing exact receipt body'
        if hashlib.sha256(raw).hexdigest()!=expected:
            timestamp=doc['checked_at_utc'].encode();prefix,suffix=current.split(timestamp)
            hasher=hashlib.sha256(prefix);settled=datetime.datetime.fromisoformat(row['settled_at_utc']);raw=None
            for us in range(1000001):
                candidate=(settled-datetime.timedelta(microseconds=us)).isoformat().encode();h=hasher.copy();h.update(candidate);h.update(suffix)
                if h.hexdigest()==expected:
                    raw=prefix+candidate+suffix;break
            if raw is None:raise RuntimeError('Cannot recover original exact receipt hash; no record changed')
            method='Recovered checked_at_utc by bounded timestamp search; full original SHA256 matched'
        target=immutable(RUNTIME/'forward/settlement-custody/objects'/(expected+'.json'),raw);freeze_receipt(target)
        rows.append(dict(settlement_file=record.relative_to(ROOT).as_posix(),settlement_sha256=sha(record),original_receipt=row['outcome_receipt'],immutable_receipt=dict(file=target.relative_to(ROOT).as_posix(),sha256=sha(target)),recovery_method=method))
    amendment=dict(appended_at_utc=now(),classification='Append-only custody resolution; original issue and settlement bytes unchanged',cause='Original verified.json pathname was reused for each model; outcome and source bytes agree',resolutions=rows,orders=0)
    path=RUNTIME/'forward/settlement-custody/2026-11-26-V5-receipt-resolution.json'
    if not path.exists():immutable(path,json.dumps(amendment,indent=2).encode())
    saved=json.loads(path.read_text())
    for row in saved['resolutions']:
        assert sha(ROOT/row['settlement_file'])==row['settlement_sha256']
        assert sha(ROOT/row['immutable_receipt']['file'])==row['original_receipt']['sha256']
    emit(REVIEW/'receipt-custody-repair.json',dict(state='VERIFIED',amendment=dict(file=path.relative_to(ROOT).as_posix(),sha256=sha(path)),resolutions=saved['resolutions'],settlement_bytes_changed=0))
    return saved

def runtime_modules():
    # Import daemon before modules whose RUN/OPS constants are computed once.
    import research.nifty_forecast_v26.forecast_daemon
    from research.nifty_forecast_v26 import operational as op,forecast_settlement as fs
    if op.RUN!=RUNTIME:raise RuntimeError('Wrapper must route exclusively to forward_runtime')
    return op,fs

def cache_complete(home,required):
    """A successful HTTP status does not imply mature date coverage."""
    try:
        for name in ['authenticated-daily.json',*[d+'.csv' for d in required]]:
            path=home/name;rec=json.loads(path.with_suffix(path.suffix+'.receipt.json').read_text())
            if rec.get('status')!=200 or rec.get('sha256')!=sha(path):return False
        candles=json.loads((home/'authenticated-daily.json').read_text())['data']['candles']
        dates={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat() for c in candles}
        return set(required)<=dates
    except (OSError,KeyError,ValueError,TypeError):return False

def refresh_completed_cache(day,reference,targets):
    """Acquire and dual-verify everything before replacing mutable cache bytes."""
    _,fs=runtime_modules();required=[reference,*targets]
    if not '2025-01-01'<=reference<=day<='2026-12-31':raise fs.PipelineFailure('BLOCKED BY CALENDAR','Outcome outside bounded 2025–26 research dates')
    if pd.Timestamp.now(tz='Asia/Kolkata')<pd.Timestamp(day+'T18:00:00+05:30'):raise fs.PipelineFailure('BLOCKED BY DATA','Original target18:00 IST outcome guard not passed')
    if [d for d in fs.sessions(day) if reference<d<=day]!=targets:raise fs.PipelineFailure('BLOCKED BY CALENDAR','Original target sequence conflicts with calendar')
    token=fs.credential()
    if not token:raise fs.PipelineFailure('BLOCKED BY DATA','Read-only authenticated outcome credential unavailable')
    attempt=LIVE/'source-refresh'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');attempt.mkdir(parents=True)
    body,rec=get('https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|Nifty 50',safe='')+'/days/1/'+day+'/'+reference,attempt/'authenticated-daily.json',token)
    if body is None:raise fs.PipelineFailure('BLOCKED BY DATA','Fresh authenticated completed candles unavailable')
    bars={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat():np.asarray(c[1:5],float) for c in json.loads(body)['data']['candles']}
    if not set(required)<=bars.keys():raise fs.PipelineFailure('BLOCKED BY DATA','Fresh authenticated response still lacks completed sessions')
    marks={}
    for d in required:
        raw,_=get(f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(d):%d%m%Y}.csv',attempt/(d+'.csv'))
        if raw is None:raise fs.PipelineFailure('BLOCKED BY DATA','Fresh official archive unavailable: '+d)
        f=pd.read_csv(io.BytesIO(raw),skipinitialspace=True);key=f['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);f=f[key.eq('nifty50')]
        if len(f)!=1 or pd.to_datetime(f['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').iloc[0]!=d:raise fs.PipelineFailure('BLOCKED BY DATA','Official identity/date failure: '+d)
        value=f[['Open Index Value','High Index Value','Low Index Value','Closing Index Value']].iloc[0].to_numpy(float)
        if not np.isfinite(value).all() or value.min()<=0 or np.max(abs(value-bars[d]))>.05:raise fs.PipelineFailure('BLOCKED BY DATA','Official/authenticated OHLC mismatch: '+d)
        marks[d]=value.tolist()
    cache=RUNTIME/'operations/settlement-sources'/day;cache.mkdir(parents=True,exist_ok=True);changed=[]
    for source in sorted(attempt.iterdir()):
        dest=cache/source.name
        if dest.exists():immutable(attempt/'previous-cache'/source.name,dest.read_bytes())
        if source.name.endswith('.receipt.json'):
            receipt=json.loads(source.read_text());receipt['file']=(cache/source.name.removesuffix('.receipt.json')).relative_to(ROOT).as_posix();data=json.dumps(receipt,indent=2).encode()
        else:data=source.read_bytes()
        temporary=dest.with_name(dest.name+'.v27-refresh-tmp');temporary.write_bytes(data);os.replace(temporary,dest);changed.append(dict(file=dest.relative_to(ROOT).as_posix(),sha256=sha(dest)))
    emit(attempt/'completed-refresh.json',dict(state='VERIFIED',checked_at_utc=now(),day=day,reference=reference,target_sessions=targets,official_ohlc=marks,changed_mutable_cache=changed,sealed_files_changed=0,orders=0))
    return attempt

def bind_stage(op):
    original=op.stage
    def stage(ctx):
        path=original(ctx);s=json.loads(path.read_text());e=op.engine();prepared=json.loads((ROOT/s['preparation']['file']).read_text());binding=e.fingerprint(Path(__file__).resolve())
        if not any(r.get('file')==binding['file'] for r in prepared['code_sources']):prepared['code_sources'].append(binding)
        key=hashlib.sha256((sha(path)+binding['sha256']).encode()).hexdigest()[:24];home=LIVE/f'bound-snapshots/{ctx.day}/{key}';target=home/'snapshot.json'
        if target.exists():
            op.validate(json.loads(target.read_text()),late=True);return target
        emit(home/'prepared-state.json',prepared);s['preparation']=e.fingerprint(home/'prepared-state.json')
        for row in s['forecasts']:row['preparation_sha256']=s['preparation']['sha256']
        s['maintenance_wrapper']=binding;s['parent_snapshot']=e.fingerprint(path);s['snapshot_at_utc']=now()
        op.validate(s,late=True);emit(target,s);return target
    op.stage=stage
    return stage

def install_runtime_repairs():
    op,fs=runtime_modules();original=fs.outcome
    def outcome(day,reference,targets):
        # Preserve original clock and calendar gates even when cache is missing.
        if pd.Timestamp.now(tz='Asia/Kolkata')<pd.Timestamp(day+'T18:00:00+05:30'):raise fs.PipelineFailure('BLOCKED BY DATA','Original target18:00 IST outcome guard not passed')
        if not '2025-01-01'<=reference<=day<='2026-12-31':raise fs.PipelineFailure('BLOCKED BY CALENDAR','Outcome outside bounded 2025–26 dates')
        if [d for d in fs.sessions(day) if reference<d<=day]!=targets:raise fs.PipelineFailure('BLOCKED BY CALENDAR','Original target sequence conflicts with calendar')
        home=RUNTIME/'operations/settlement-sources'/day;refreshed=False
        if not cache_complete(home,[reference,*targets]):refresh_completed_cache(day,reference,targets);refreshed=True
        try:marks,receipt=original(day,reference,targets)
        except fs.PipelineFailure:
            if refreshed:raise
            refresh_completed_cache(day,reference,targets);marks,receipt=original(day,reference,targets)
        frozen=freeze_receipt(receipt);return marks,frozen
    fs.outcome=outcome;bind_stage(op);return op,fs

def execute_guarded(operation):
    state='VERIFIED';result=None;error=None
    try:
        result=operation()
        if isinstance(result,dict) and result.get('blocked'):
            state=next((row.get('state') for row in result['blocked'] if row.get('state') in ['BLOCKED BY DATA','BLOCKED BY REPLAY','BLOCKED BY CALENDAR','MISSED CUTOFF']),'BLOCKED BY REPLAY')
            error='One or more eligible settlements remain blocked; successful partial settlements are retained'
    except Exception as exc:
        state=getattr(exc,'state','BLOCKED BY REPLAY');error=type(exc).__name__+': '+str(exc)
    return state,result,error

def run_live(mode):
    """Versioned wrapper: same frozen panel/actual-clock runner; no order APIs."""
    op,fs=install_runtime_repairs();start=now();state,result,error=execute_guarded(op.scheduled if mode=='scheduled' else op.settle)
    record=dict(started_at_utc=start,finished_at_utc=now(),mode=mode,state=state,result=str(result) if isinstance(result,Path) else result,error=error,wrapper=dict(file=Path(__file__).relative_to(ROOT).as_posix(),sha256=sha(__file__)),frozen_panel='V26-panel001',orders=0)
    immutable(LIVE/'executions'/(start.replace(':','').replace('.','').replace('+','')+'-'+mode+'.json'),json.dumps(record,indent=2,default=str).encode());emit(LIVE/'latest-execution.json',record)
    print(state,flush=True);return 0 if state=='VERIFIED' else 1

def verify_repairs():
    op,fs=install_runtime_repairs();tests=[]
    def check(name,condition,**details):
        if not condition:raise AssertionError(name)
        tests.append(dict(test=name,passed=True,**details))
    settlements=RUNTIME/'forward/settlements';before={p.name:sha(p) for p in settlements.glob('*.json')};issues=RUNTIME/'forward/issues';issues_before={p.name:sha(p) for p in issues.glob('*.json')}
    a=op.settle();b=op.settle();after={p.name:sha(p) for p in settlements.glob('*.json')}
    check('Two repeated settlements leave all existing record bytes unchanged',before==after and len(before)==2,count=len(after))
    check('Both V5 original laws resolved with zero blocked eligible laws',len(a['settlements'])==2 and len(b['settlements'])==2 and not a['blocked'] and not b['blocked'])
    marks,r1=fs.outcome(DAY,DATES[0],DATES[1:]);h1=sha(r1);_,r2=fs.outcome(DAY,DATES[0],DATES[1:]);h2=sha(r2)
    check('Successive verified outcomes each retain immutable content-addressed receipts',r1!=r2 and sha(r1)==h1 and sha(r2)==h2,receipts=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in [r1,r2]])
    mappings=[json.loads((RUNTIME/'forward/settlement-custody'/(h+'-sources.json')).read_text()) for h in [h1,h2]]
    check('All nested source bodies and sidecars have immutable hash-valid copies',all(sha(ROOT/r[k]['file'])==r[k]['sha256'] for m in mappings for r in m['source_bindings'] for k in ['immutable_body','immutable_sidecar']),source_bindings=sum(len(m['source_bindings']) for m in mappings))
    state,partial,error=execute_guarded(lambda:dict(settlements=['preserved-partial-success'],blocked=[dict(state='BLOCKED BY DATA',reason='Isolated spy fixture')]))
    check('Nonempty blocked settlement result fails status and preserves partial success',state=='BLOCKED BY DATA' and partial['settlements']==['preserved-partial-success'] and bool(error))
    check('Outcome authenticated and official close still25884.50',marks[DAY][3]==25884.5)
    # Use an isolated copy of the actual broken HTTP200 body, never rewrite it.
    fixture=REVIEW/'test-fixture-incomplete-cache';fixture.mkdir(exist_ok=True)
    old=next((REVIEW/'stale-cache-before-refresh').glob('*/authenticated-daily.json'))
    raw=old.read_bytes();immutable(fixture/'authenticated-daily.json',raw)
    emit(fixture/'authenticated-daily.json.receipt.json',dict(status=200,sha256=sha(fixture/'authenticated-daily.json')))
    check('Cached HTTP200 without mature Nov26 is rejected',not cache_complete(fixture,DATES))
    check('Refreshed complete dual-source runtime cache accepted',cache_complete(RUNTIME/'operations/settlement-sources'/DAY,DATES))
    # The original bootstrap intentionally seeds historical pipeline state but
    # excludes dated verification/risk outputs. Copy Nov26's already sealed
    # late-reconstruction certificates for this rehearsal only. This is not
    # a new dated fit or an as-of Nov30 forecast.
    sealed=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001/operations';seeded=[]
    paths=[sealed/'verification/2026-11-26/historical-benchmark.json',*sorted((sealed/'risk/2026-11-26').glob('*'))]
    for source in paths:
        if not source.is_file():continue
        dest=RUNTIME/'operations'/source.relative_to(sealed);immutable(dest,source.read_bytes());seeded.append(dict(source=source.relative_to(ROOT).as_posix(),copy=dest.relative_to(ROOT).as_posix(),sha256=sha(dest)))
    emit(REVIEW/'late-rehearsal-input-copies.json',dict(classification='Read-only Nov26 research certificates copied to mutable runtime for late rehearsal; no new fit/forecast',files=seeded))
    ctx=op.context(DAY);snap=op.stage(ctx);s=json.loads(snap.read_text());prepared=json.loads((ROOT/s['preparation']['file']).read_text());op.validate(s,late=True)
    panel=[(r['model'],r['horizon']) for r in s['forecasts']];expected=set(op.ENDPOINTS)|{('historical_symmetric252',5),('historical_symmetric252',21),('risk_raw_iv',5),('risk_fixed_iv_rv',5),('risk_GJR',21),('risk_student_EGARCH',21)}
    check('Versioned snapshot retains exact frozen11-model panel',set(panel)==expected and len(panel)==11,panel=panel,snapshot=dict(file=snap.relative_to(ROOT).as_posix(),sha256=sha(snap)))
    check('Wrapper code hash is in prepared source binding',any(r['file'].replace('\\','/')==Path(__file__).relative_to(ROOT).as_posix() and r['sha256']==sha(__file__) for r in prepared['code_sources']))
    check('Repeated versioned stage validates and is idempotent',op.stage(ctx)==snap)
    try:op.issue(snap)
    except Exception as exc:check('Actual midday issue attempt fails MISSED CUTOFF',getattr(exc,'state',None)=='MISSED CUTOFF',state=getattr(exc,'state',None))
    else:raise AssertionError('Midday issue unexpectedly passed')
    # This is a bounded direct guard test, not a Task Scheduler restart. A spy
    # makes it impossible to start expensive acquisition at the midday clock.
    acquire=op.acquire
    def forbidden(*args,**kwargs):raise AssertionError('Late guard called acquisition')
    op.acquire=forbidden
    try:
        try:op.scheduled()
        except Exception as exc:check('Actual midday scheduled guard rejects before acquisition',getattr(exc,'state',None)=='MISSED CUTOFF',state=getattr(exc,'state',None))
        else:raise AssertionError('Midday schedule unexpectedly passed')
    finally:op.acquire=acquire
    try:op.context('2027-01-04')
    except Exception as exc:check('2027 decision refused by original calendar guard',getattr(exc,'state',None)=='BLOCKED BY CALENDAR',state=getattr(exc,'state',None))
    else:raise AssertionError('2027 accepted')
    try:fs.outcome('2026-12-31','2026-12-30',['2026-12-31'])
    except Exception as exc:check('Future close fails actual18:00 guard before source use',getattr(exc,'state',None)=='BLOCKED BY DATA')
    else:raise AssertionError('Future outcome accepted')
    check('No new issues and no original settlement mutation after all tests',issues_before=={p.name:sha(p) for p in issues.glob('*.json')} and before=={p.name:sha(p) for p in settlements.glob('*.json')},new_issues=0,orders=0)
    result=dict(state='VERIFIED',checked_at_utc=now(),tests=tests,passed=len(tests),failed=0,source=dict(file=Path(__file__).relative_to(ROOT).as_posix(),sha256=sha(__file__)),orders=0)
    emit(REVIEW/'repair-verification.json',result);print('Verified',len(tests),'repair checks;0newissues;2unchangedsettlementrecords',flush=True);return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',nargs='?',choices=['scheduled','settle','custody-repair','verify-repairs']);p.add_argument('--repair-and-settle',action='store_true');a=p.parse_args()
    if a.mode in ['scheduled','settle']:return run_live(a.mode)
    REVIEW.mkdir(parents=True,exist_ok=True)
    if a.repair_and_settle:repair_and_settle()
    if a.mode=='custody-repair':repair_existing_custody()
    if a.mode=='verify-repairs':verify_repairs()
    return 0

if __name__=='__main__':raise SystemExit(main())
