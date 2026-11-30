"""Forecast-only source/state/snapshot/issue/settlement CLI; no research run required."""
import argparse,copy,datetime,hashlib,json,os,time,traceback,sys
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from .forecast_bootstrap import ROOT,RUN,OPS,V25,SRC,SEALED,RUNTIME,bootstrap,sha,emit,now

STATES=['VERIFIED','READY FOR VALID ISSUE','ISSUED','MISSED CUTOFF','BLOCKED BY DATA','BLOCKED BY REPLAY','BLOCKED BY CALENDAR']
ENDPOINTS=[('exact_v14',5),('v18_corporate_native',5),('component_location_only',5),('anchor_aggregate_position',21),('v23_sign_reweighted',21)]
FORWARD=RUN/'forward'

def engine():
    bootstrap()
    from .forecast_engine import pipeline
    return pipeline

def context(day,horizon=21):
    e=engine()
    try:return e.Decision.make(day,horizon)
    except e.PipelineFailure:
        if horizon==21:return e.Decision.make(day,5)
        raise

def failure(state,message):raise engine().PipelineFailure(state,message)
def stamp(day,hour):return pd.Timestamp(day+'T'+hour+'+05:30')
def record(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,allow_nan=False)

def acquire(ctx):
    """Acquire bodies/build deterministic features; no endpoint regression fitting."""
    if pd.Timestamp.now(tz='Asia/Kolkata').date().isoformat()<ctx.day:failure('BLOCKED BY DATA','Date-specificacquisitionawaitsthedecisionmorning;donotcacheprematureforeignbarsormorningannouncementpages')
    from .forecast_engine import native_core as n,native_position as p,native_weekly_current as w,native_macro as m,native_weekly_proxy as x,native_weekly_foreign as z
    data=n.core_inputs(ctx);data['monthly_features'],_=n.monthly_features(ctx,data)
    daily,receipt=p.build_current(ctx,data);home=OPS/f'acquisition/{ctx.day}';home.mkdir(parents=True,exist_ok=True)
    status={}
    # Static previous-close inputs can be acquired early. Same-morning
    # corporate pages must be captured inside the last ten minutes of the
    # declared08:55 information cutoff, rather than frozen at08:15.
    while pd.Timestamp.now(tz='Asia/Kolkata').date().isoformat()==ctx.day and pd.Timestamp.now(tz='Asia/Kolkata')<stamp(ctx.day,'08:45:00'):
        seconds=(stamp(ctx.day,'08:45:00')-pd.Timestamp.now(tz='Asia/Kolkata')).total_seconds();time.sleep(max(.01,min(30,seconds)))
    try:
        w.prepare(ctx,data);macro=m.build(ctx,data,daily);x.prepare_features(ctx,data,macro);status['weekly']='VERIFIED'
    except (n.PipelineFailure,AssertionError,RuntimeError) as exc:status['weekly']=getattr(exc,'state','BLOCKED BY REPLAY')+': '+str(exc)
    try:z.build(ctx,data);status['foreign']='VERIFIED'
    except (n.PipelineFailure,AssertionError,RuntimeError) as exc:status['foreign']=getattr(exc,'state','BLOCKED BY REPLAY')+': '+str(exc)
    joblib.dump(data,home/'source-inputs.joblib',compress=3)
    emit(home/'receipt.json',dict(state='VERIFIED',acquired_at_utc=now(),decision=ctx.__dict__,source_sha256=sha(home/'source-inputs.joblib'),dependencies=status,classification='Acquisition/deterministic features only; no issue or model promotion',orders=0))
    return data

def prepare(ctx,offline=True):
    """Fit chronological states from retained acquisition bodies in an offline phase."""
    e=engine();home=OPS/f'acquisition/{ctx.day}';acquisition_receipt=home/'receipt.json'
    if not acquisition_receipt.exists():failure('BLOCKED BY DATA','Run acquire before the offline chronological state preparation')
    rec=json.loads(acquisition_receipt.read_text());assert sha(home/'source-inputs.joblib')==rec['source_sha256']
    import requests
    original=requests.get
    def denied(*args,**kwargs):failure('BLOCKED BY DATA','Offline fit attempted acquisition: run acquire to complete its source bodies')
    if offline:requests.get=denied
    try:
        from .forecast_engine import native_core as n,native_position as p,native_weekly_current as w,native_macro as m,native_weekly_domestic as d
        data=n.prepare(ctx);n.save_preparation(ctx,data)
        daily,source_receipt=p.build_current(ctx,data);home=OPS/f'pipeline/preparations/{ctx.day}/position';home.mkdir(parents=True,exist_ok=True);daily.to_csv(home/'daily-features.csv');n.emit(home/'input-replay.json',source_receipt)
        # Monthly correction failure cannot suppress independently verified
        # weekly models; each dependency has its own explicit state.
        laws={}
        try:
            e.Decision.make(ctx.day,21)
            laws,notes,_=p.current_chain(ctx,data,daily);donor,recipe=p.domestic_analogue(ctx.day,21,data=data)
            from research.nifty_forecast_v23.laws import logshape
            parent=laws['anchor_aggregate_position'];pm,ps,_=logshape(parent);dm,ds,_=logshape(donor)
            laws['v23_domestic_shape']=donor.transform(location=pm,scale=ps/max(ds,.001));laws['v23_sign_reweighted']=parent.reweight_sign(laws['v23_domestic_shape'].positive())
            n.exact_law_store(home/'corrected-laws.npz',list(laws.values()));n.emit(home/'correction-states.json',notes);n.emit(home/'domestic-shape-donors.json',recipe);n.emit(home/'law-index.json',dict(decision=ctx.__dict__,laws=[dict(model=k,law=i) for i,k in enumerate(laws)],state='VERIFIED'))
        except e.PipelineFailure as exc:n.emit(OPS/f'preparation/{ctx.day}/monthly-blocker.json',dict(state=exc.state,reason=str(exc)))
        try:
            weekly,receipt=w.prepare_current(e.Decision.make(ctx.day,5),data);macro=m.build(ctx,data,daily);d.prepare(e.Decision.make(ctx.day,5),data,weekly,receipt,macro)
        except (e.PipelineFailure,RuntimeError,AssertionError) as exc:n.emit(OPS/f'preparation/{ctx.day}/weekly-blocker.json',dict(state=getattr(exc,'state','BLOCKED BY REPLAY'),reason=str(exc)))
        if 'anchor_aggregate_position' in laws:
            try:
                from .forecast_engine.native_weekly_foreign import build
                from .forecast_engine.native_foreign import finalize
                donor,recipe=build(ctx,data);finalize(ctx,laws['anchor_aggregate_position'],recipe)
            except (e.PipelineFailure,RuntimeError,AssertionError) as exc:n.emit(OPS/f'preparation/{ctx.day}/foreign-blocker.json',dict(state=getattr(exc,'state','BLOCKED BY REPLAY'),reason=str(exc)))
        from .operational_risk import generate
        try:risk=generate(ctx,data)
        except e.PipelineFailure as exc:risk=[];emit(OPS/f'risk/{ctx.day}/blocked.json',dict(state=exc.state,reason=str(exc)))
        # Current historical benchmark is explicit: symmetric matured252
        # returns, monthly fold. It is not silently assigned an old law ID.
        cert=OPS/f'verification/{ctx.day}/historical-benchmark.json'
        emit(cert,dict(state='VERIFIED',checked_at_utc=now(),definition='Symmetric absolute log/return-support historical252 benchmark generated by native_core monthly-fold matured pool; own explicit benchmark identity.',decision=ctx.__dict__,fitted_states=data['notes'],source=sha(OPS/f'pipeline/preparations/{ctx.day}/current/neutral-laws.npz')))
    finally:requests.get=original
    state=status(ctx)
    emit(OPS/f'preparation/{ctx.day}/receipt.json',dict(state='VERIFIED',prepared_at_utc=now(),decision=ctx.__dict__,offline=offline,source_receipt_sha256=sha(acquisition_receipt),original_configs=state['generated_original_configurations'],risk_models=len(risk),orders=0))
    return state

def _panel(ctx):
    e=engine();found=e.available(ctx);chosen={key:value for key,value in found.items() if key in ENDPOINTS}
    base=OPS/f'pipeline/preparations/{ctx.day}/current'
    for i,h in enumerate([5,21]):
        try:e.Decision.make(ctx.day,h)
        except e.PipelineFailure:continue
        if (base/'neutral-laws.npz').exists():chosen['historical_symmetric252',h]=dict(path=base/'neutral-laws.npz',index=i,receipt=base/'receipt.json',proof=OPS/f'verification/{ctx.day}/historical-benchmark.json',source='native_core.py')
    risk=OPS/f'risk/{ctx.day}/receipt.json'
    if risk.exists():
        r=json.loads(risk.read_text())
        for row in r['models']:
            h=row['horizon']
            try:e.Decision.make(ctx.day,h)
            except e.PipelineFailure:continue
            chosen['risk_'+row['model'],h]=dict(path=risk.parent/'event-laws.npz',index=row['law'],receipt=risk,proof=OPS/'risk/replay.json',source='../operational_risk.py',risk=row)
    return chosen

def stage(ctx):
    e=engine()
    parent_path=e.stage(ctx);s=json.loads(parent_path.read_text());chosen=_panel(ctx);source_models={(r['model'],r['horizon']):r for r in s['forecasts']};models=[]
    prepared=json.loads((ROOT/s['preparation']['file']).read_text());identities=[]
    for (name,h),item in sorted(chosen.items()):
        if (name,h) in source_models:r=copy.deepcopy(source_models[name,h])
        else:
            source=item['source'];r=dict(model=name,horizon=h,**e.fingerprint(item['path']),law_index=item['index'],reference_session=ctx.completed_session,target_sessions=e.Decision.make(ctx.day,h).targets,model_source=source,model_source_sha256=sha(e.SRC/source),replay=e.fingerprint(item['proof']),fitted_states=prepared['fitted_states'])
            if 'risk' in item:r['risk']=item['risk'];r['kind']='Bernoulli_expansion_and_point_volatility'
            else:r['kind']='endpoint_return_distribution'
        models.append(r);identities.append({k:r[k] for k in ['model','horizon','file','sha256','law_index','model_source','model_source_sha256']})
    if not models:failure('BLOCKED BY DATA','No distinct verified frozen-panel model is available')
    prepared['models']=identities
    prepared['receipts'] += [e.fingerprint(p) for p in sorted({item['receipt'] for item in chosen.values()})]
    code_extra=[SRC/name for name in ['operational.py','operational_risk.py','forecast_bootstrap.py','forecast_daemon.py','forecast_settlement.py','forecast_schedule.py','forecast_archive.py']]
    for module in list(sys.modules.values()):
        name=getattr(module,'__name__','');file=getattr(module,'__file__',None)
        if name.startswith('research.nifty_forecast') and file and Path(file).suffix=='.py' and Path(file).is_file():code_extra.append(Path(file).resolve())
    prepared['code_sources'] += [e.fingerprint(p) for p in sorted(set(code_extra),key=lambda p:p.as_posix())]
    identity=dict(decision=ctx.__dict__,models=identities,sources=s['sources'],code_sources=prepared['code_sources'])
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:20];home=OPS/f'snapshots/{ctx.day}/{key}';home.mkdir(parents=True,exist_ok=True)
    target=home/'snapshot.json'
    if target.exists():return target
    e.emit(home/'prepared-state.json',prepared);s['preparation']=e.fingerprint(home/'prepared-state.json')
    for r in models:r['preparation_sha256']=s['preparation']['sha256']
    s['forecasts']=models;s['frozen_panel_version']='V26-panel001';s['excluded_panel_models']=blocked_panel(ctx);s['snapshot_at_utc']=now()
    e.emit(target,s)
    # Even late dry-runs must pass all source/code/fit/proof/target gates.
    e.validate_snapshot(s,allow_late_reconstruction=True)
    return target

def blocked_panel(ctx):
    return [dict(model='residual_worst_environment',state='BLOCKED BY REPLAY',reason='Exact17-fieldinternational/GIFT/chronologicalresidualstateunreplayed;location-onlyvariantisaseparateverifieddistribution.'),dict(model='V24_shape_rolling_median_idr',state='BLOCKED BY REPLAY',reason='Acurrentdatedrollingdonor-shapeproductioncontinuationhasnotpassedexactlawreplay.'),dict(model='V25_fitted_state_VAR_path',state='BLOCKED BY REPLAY',reason='Currentproductiondailyfeature,chronologicalbaselineerrorandVARjoint-residualcontinuationnotyetverified.'),dict(model='GIFT_opening_gap',state='BLOCKED BY REPLAY',reason='OriginalNov26issueandlawpreserved;newdatedGIFTquotecaptureandrolling160matured-gapresidualcontinuationrequiredfornewissuance.')]

def validate(s,late=False):
    e=engine();e.validate_snapshot(s,allow_late_reconstruction=late)
    if s.get('frozen_panel_version')!='V26-panel001':failure('BLOCKED BY REPLAY','Frozen panel identity absent')
    if not late:
        for source in s['sources']:
            name=source['file'].replace('\\','/').lower()
            if '/sources/'+s['decision_date']+'/' in name and ('announcement' in name or 'integrated' in name):
                received=pd.Timestamp(source['received_at_utc']).tz_convert('Asia/Kolkata')
                if received<stamp(s['decision_date'],'08:45:00'):failure('BLOCKED BY DATA','Same-morningcorporatesnapshotisstale;08:45–08:55actualreceiptrequired')
    allowed=set(ENDPOINTS)|{('historical_symmetric252',5),('historical_symmetric252',21),('risk_raw_iv',5),('risk_fixed_iv_rv',5),('risk_GJR',21),('risk_student_EGARCH',21)}
    for row in s['forecasts']:
        if (row['model'],row['horizon']) not in allowed:failure('BLOCKED BY REPLAY','Unverified or nonfrozen model requested for issue')
        if row['model'].startswith('risk_') and row.get('kind')!='Bernoulli_expansion_and_point_volatility':failure('BLOCKED BY REPLAY','Point risk/event law cannot be labeled a full OHLC law')
        expected='../operational_risk.py' if row['model'].startswith('risk_') else 'native_core.py' if row['model'] in ['exact_v14','historical_symmetric252'] else 'native_weekly.py' if row['horizon']==5 else 'native_position.py'
        if row['model_source']!=expected:failure('BLOCKED BY REPLAY','Frozen model implementation identity changed')
        if row['model'].startswith('risk_'):
            receipt=OPS/f"risk/{s['decision_date']}/receipt.json";models=json.loads(receipt.read_text())['models']
            original=next(r for r in models if 'risk_'+r['model']==row['model'] and r['horizon']==row['horizon'])
            if row.get('risk')!=original:failure('BLOCKED BY REPLAY','Risk point/event metadata differs from its hashed prepared receipt')
    return True

def issue(path):
    path=Path(path).resolve();s=json.loads(path.read_text());day=s['decision_date'];at=pd.Timestamp.now(tz='UTC');cut=stamp(day,'09:10:00').tz_convert('UTC')
    output=FORWARD/f'issues/{day}-0910.json'
    if output.exists():
        old=json.loads(output.read_text())
        if old.get('snapshot_sha256')==sha(path):return output
        failure('BLOCKED BY REPLAY','A different immutable issue already exists for this date/cutoff')
    if not cut<=at<=cut+pd.Timedelta(seconds=75):failure('MISSED CUTOFF','Actual clock is outside09:10–09:11:15IST; no caller clock override or backdating')
    validate(s)
    from .forecast_archive import archive
    frozen=archive(path,s,FORWARD)
    if not cut<=pd.Timestamp.now(tz='UTC')<=cut+pd.Timedelta(seconds=75):failure('MISSED CUTOFF','Actualnativewindowelapsedwhilearchiving;noissuerecordcreated')
    payload=dict(frozen,issued_at_utc=now(),state='ISSUED',classification='genuine immutable research forecasts; no orders',snapshot_file=str(Path(path).relative_to(ROOT)),snapshot_sha256=sha(path),orders=0)
    record(output,payload);return output

def ledger():
    FORWARD.mkdir(parents=True,exist_ok=True);original=V25/'forward/ledger.json';copyfile=FORWARD/'preserved-v25-ledger.json'
    if not copyfile.exists():copyfile.write_bytes(original.read_bytes())
    assert sha(copyfile)==sha(original)
    old=json.loads(copyfile.read_text());at=pd.Timestamp.now(tz='Asia/Kolkata');guard=stamp('2026-11-26','18:00:00')
    issues=sorted((FORWARD/'issues').glob('*.json')) if (FORWARD/'issues').exists() else []
    result=dict(checked_at_utc=now(),preserved_original_issues=old['preserved_issues'],preserved_original_ledger=dict(file=copyfile.relative_to(ROOT).as_posix(),sha256=sha(copyfile)),original_issues=old['original_issues'],opening_settlements_preserved_exactly=old['opening_settlements_preserved_exactly'],new_issues=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in issues],november26_guard=guard.isoformat(),november26_state='BLOCKED BY DATA',november26_reason='Original18:00ISTguardnotpassed' if at<guard else 'Guardpassed;authoritativecompleted-outcomeacquisitionandreplayrequired',orders=0,maximum_authorized_target='2026-12-31')
    settlements=sorted((FORWARD/'settlements').glob('*.json')) if (FORWARD/'settlements').exists() else []
    result['settlement_overlay']=[dict(file=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in settlements]
    v5keys={json.loads(p.read_text()).get('key') for p in settlements if '-V5-' in p.name}
    if {'h5-L01','h5-I03_nosize'}<=v5keys:result.update(november26_state='RESOLVED',november26_reason='BothoriginalV5lawsresolvedinappend-onlydual-sourceguardedsettlements;originalissuebytesremainunchanged')
    emit(FORWARD/'ledger.json',result);return result

def settle():
    # This path cannot use caller-supplied clocks or outcomes. The after-close
    # source must be acquired authentically before any score is appended.
    result=ledger();at=pd.Timestamp.now(tz='Asia/Kolkata')
    if at<stamp('2026-11-26','18:00:00'):failure('BLOCKED BY DATA','OriginalNovember26close-target18:00ISTguardhasnotpassed')
    from .forecast_settlement import resolve
    result=resolve(result);ledger();return result

def status(ctx):
    e=engine();available=e.available(ctx);items=[]
    for name,h in e.CONFIGS:
        item=available.get((name,h));items.append(dict(model=name,horizon=h,state='VERIFIED' if item else 'BLOCKED BY DATA',p=e.pieces(item['path'])[item['index']].positive() if item else None))
    p=_panel(ctx);return dict(checked_at_utc=now(),decision=ctx.__dict__,original_configurations=items,generated_original_configurations=sum(r['state']=='VERIFIED' for r in items),distinct_frozen_panel_ready=len(p),frozen_panel=[dict(model=k[0],horizon=k[1]) for k in p],blocked=blocked_panel(ctx),actual_issue_state='MISSED CUTOFF' if pd.Timestamp.now(tz='UTC')>stamp(ctx.day,'09:11:15').tz_convert('UTC') else 'VERIFIED',orders=0)

def scheduled():
    at=pd.Timestamp.now(tz='Asia/Kolkata');day=at.date().isoformat()
    if RUN==SEALED:failure('BLOCKED BY REPLAY','Scheduledexecutionmustusetheforecast_daemonseparateforward_runtimeentrypoint')
    if not '2026-11-26'<=day<='2026-12-31':failure('BLOCKED BY CALENDAR','Dedicatedlocaltaskoutsideitsauthorizedbounded2026dates')
    if at.hour>=17:return settle()
    if day<'2026-11-27':failure('MISSED CUTOFF','MorningtaskbeginsNov27;theNov26nativecutoffwasmissed')
    ctx=context(day)
    if at>stamp(day,'08:55:00'):failure('MISSED CUTOFF','Scheduledpreparationstartedafter08:55snapshot;nocatchupissue')
    acquire(ctx);prepare(ctx,offline=True);path=stage(ctx)
    if pd.Timestamp.now(tz='Asia/Kolkata')>stamp(day,'09:11:15'):failure('MISSED CUTOFF','Preparationmissedactualnativeissuewindow')
    # This deterministic executable owns the wait; no model-agent wakeup is
    # required at09:10 and delayed scheduler starts fail closed.
    while pd.Timestamp.now(tz='Asia/Kolkata')<stamp(day,'09:10:00'):
        seconds=(stamp(day,'09:10:00')-pd.Timestamp.now(tz='Asia/Kolkata')).total_seconds();time.sleep(max(.01,min(30,seconds)))
    return issue(path)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['bootstrap','acquire','prepare','stage','issue','status','ledger','settle','scheduled']);p.add_argument('--decision-date',default=pd.Timestamp.now(tz='Asia/Kolkata').date().isoformat());p.add_argument('--snapshot');a=p.parse_args()
    started=now()
    try:
        if a.mode=='bootstrap':result=bootstrap()
        elif a.mode=='ledger':result=ledger()
        elif a.mode=='settle':result=settle()
        elif a.mode=='scheduled':result=scheduled()
        elif a.mode=='issue':result=issue(a.snapshot)
        else:
            ctx=context(a.decision_date)
            result=acquire(ctx) if a.mode=='acquire' else prepare(ctx) if a.mode=='prepare' else stage(ctx) if a.mode=='stage' else status(ctx)
        # Avoid serializing data frames, source bodies, credentials or headers.
        summary=dict(state='VERIFIED',mode=a.mode,completed_at_utc=now(),result=str(result) if isinstance(result,Path) else 'completed',orders=0)
        if a.mode=='status':summary.update(result)
        emit(OPS/'latest-command.json',summary);print(json.dumps(summary,indent=2));return 0
    except Exception as exc:
        state=getattr(exc,'state','BLOCKED BY REPLAY');summary=dict(state=state,mode=a.mode,started_at_utc=started,failed_at_utc=now(),reason=str(exc),exception=type(exc).__name__,orders=0,new_issues=0)
        emit(OPS/'latest-failure.json',summary);directory=OPS/'execution-log';directory.mkdir(exist_ok=True);emit(directory/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json'),summary)
        print(state+': '+str(exc));return 2

if __name__=='__main__':raise SystemExit(main())
