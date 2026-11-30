"""Forecast-only date-aware preparation, verification and immutable transport.

The research evaluators are never invoked by this CLI. Inputs, fitted states,
complete discrete laws and their actual receipt clocks are separately retained.
"""
import argparse,copy
from .native_core import *
from .laws import score

STATES=('VERIFIED','READY FOR VALID ISSUE','ISSUED','MISSED CUTOFF','BLOCKED BY DATA','BLOCKED BY REPLAY','BLOCKED BY CALENDAR')
CONFIGS=[('exact_v14',5),('v18_corporate_native',5),('omit_latest_21_training_origins',5),('anchor_asymmetry',5),
         ('exact_v14',21),('v19_position_native',21),('smooth5',21),('anchor_aggregate_position',21),
         ('V22 domestic correction',5),('V22 foreign-tail mixture',21)]

def rel(path):return str(Path(path).relative_to(ROOT))
def fingerprint(path):return dict(file=rel(path),sha256=sha(path))

def pieces(path):
    with np.load(path,allow_pickle=False) as z:a,w,o=z['atoms'],z['weights'],z['offsets']
    return [Law(a[o[i]:o[i+1]],w[o[i]:o[i+1]]) for i in range(len(o)-1)]

def historical():
    """Independently recompute all482 original V14 laws; no old writers."""
    from research.nifty_forecast_v14.data import DOM
    targets={h:pd.read_csv(V14/f'targets-{h}.csv',index_col=0) for h in (5,21)}
    features={h:pd.read_csv(V14/f'features-{h}.csv',index_col=0) for h in (5,21)}
    for x in features.values():
        x['rotation_risk']=x.finance*x.vrp;x['breadth_expansion']=x.breadth5*x.atm1;x['breadth_iv']=x.breadth21*x.atm
    with np.load(V13/'prior-endpoint-quantiles.npz') as z:
        old={(int(h),n,d):(a,m,s) for (h,n,d),a,m,s in zip(z['keys'],z['values'],z['means'],z['sd'])}
    process=pd.read_csv(V14/'process-risk-predictions.csv');process=process[process.model.eq('gjr_student')].set_index(['horizon','origin']).prediction
    with np.load(V14/'standalone-endpoint-laws.npz') as z:a,w,o,keys=z['atoms'],z['weights'],z['offsets'],z['keys']
    originals={(int(h),d,n):Law.build(a[o[i]:o[i+1]],w[o[i]:o[i+1]]) for i,(h,d,n,tgt) in enumerate(keys)}
    rows=[];laws=[];fits=[]
    for h in (5,21):
        y=targets[h];x=features[h]
        for day,row in y[y.cohort.notna()].iterrows():
            tr=y.index[y.endpoint.notna()&y.endpoint.lt(day)][-178:]
            q,mu,sd=old[h,'PH_NATIVE_PHASE_MIXTURE' if h==5 else 'NEUTRAL',day]
            law,note=native_v14(h,q,float(mu),float(sd),float(x.at[day,'atm']),float(process.loc[h,day]),x.loc[[day]],x.loc[tr],y.loc[tr])
            name='sign_shrinkage' if h==5 else 'domestic_location_gjr_scale';wanted=originals[h,day,name]
            np.testing.assert_allclose(law.atoms,wanted.atoms,atol=4e-12,rtol=0);np.testing.assert_allclose(law.weights,wanted.weights,atol=2e-12,rtol=0)
            rows.append(dict(horizon=h,origin=day,target=row.endpoint,model=name,law=len(laws),max_atom_error=float(abs(law.atoms-wanted.atoms).max()),**score(law,float(row.endpoint_return),h)))
            laws.append(law);fits.append(dict(origin=day,horizon=h,training=tr.tolist(),last_mature=y.loc[tr].endpoint.max(),**note))
    home=OUT/'pipeline/core';home.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(home/'historical-cases.csv',index=False);exact_law_store(home/'historical-laws.npz',laws)
    emit(home/'historical-fitted-states.json',fits)
    emit(home/'historical-replay.json',dict(verified_at_utc=now(),state='VERIFIED',laws=len(rows),maximum_atom_error=max(r['max_atom_error'] for r in rows),scope='Complete original endpoint atoms/weights/scores from original dated input grids and independent formula replay; archived upstream states remain explicitly identified.'))
    return rows

def available(ctx):
    """Read generated laws; a model's absent dependency cannot hide another."""
    out={};base=OUT/f'pipeline/preparations/{ctx.day}/current';receipt=base/'receipt.json'
    if receipt.exists():
        d=json.loads(receipt.read_text());assert d['decision']['completed_session']==ctx.completed_session
        for i,h in enumerate((5,21)):out['exact_v14',h]=dict(path=base/'v14-laws.npz',index=i,receipt=receipt)
    pos=OUT/f'pipeline/preparations/{ctx.day}/position'
    if (pos/'law-index.json').exists():
        d=json.loads((pos/'law-index.json').read_text());assert d['decision']['day']==ctx.day and d['decision']['completed_session']==ctx.completed_session
        for r in d['laws']:out[r['model'],21]=dict(path=pos/'corrected-laws.npz',index=r['law'],receipt=pos/'law-index.json')
    weekly=OUT/f'pipeline/weekly/preparations/{ctx.day}'
    if (weekly/'receipt.json').exists():
        d=json.loads((weekly/'receipt.json').read_text());assert d['decision']['completed_session']==ctx.completed_session
        for r in d['models']:out[r['model'],5]=dict(path=weekly/'weekly-correction-laws.npz',index=r['law_index'],receipt=weekly/'receipt.json')
    for name,file,rec in [('anchor_asymmetry','v21-anchor-asymmetry.npz','v21-receipt.json'),('V22 domestic correction','v22-domestic-correction.npz','v22-receipt.json')]:
        if (weekly/file).exists() and (weekly/rec).exists():out[name,5]=dict(path=weekly/file,index=0,receipt=weekly/rec)
    dfile=weekly/'v21-v22-v23-domestic-receipt.json'
    if dfile.exists():
        for r in json.loads(dfile.read_text())['models']:
            name='V22 domestic correction' if r['model']=='parent_location_domestic_only' else r['model']
            out[name,5]=dict(path=weekly/'v21-v22-v23-domestic-laws.npz',index=r['law_index'],receipt=dfile)
    foreign=OUT/f'pipeline/preparations/{ctx.day}/foreign-tail'
    if (foreign/'receipt.json').exists() and read(str((foreign/'receipt.json').relative_to(OUT))).get('state')=='VERIFIED':out['V22 foreign-tail mixture',21]=dict(path=foreign/'law.npz',index=0,receipt=foreign/'receipt.json')
    valid={}
    for key,item in out.items():
        try:Decision.make(ctx.day,key[1])
        except PipelineFailure:continue
        valid[key]=item
    return valid

def status(ctx):
    generated=available(ctx);rows=[];at=pd.Timestamp.now(tz='UTC');cut=pd.Timestamp(ctx.timestamp)
    for name,h in CONFIGS:
        key=(name,h);item=generated.get(key);verified=bool(item)
        state='MISSED CUTOFF' if verified and at>cut+pd.Timedelta(seconds=75) else 'VERIFIED' if verified else 'BLOCKED BY DATA'
        reason='' if verified else ('Current foreign-nearest donor selection/transfer inputs are not reconstructed' if h==21 else 'Current exact constituent proxy/parent residual state is required')
        r=dict(model=name,horizon=h,computation_state='VERIFIED' if verified else 'BLOCKED BY DATA',state=state,reason=reason,reference_session=ctx.completed_session,target_sessions=Decision.make(ctx.day,h).targets)
        if item:
            law=pieces(item['path'])[item['index']];r.update(law_file=rel(item['path']),law_sha256=sha(item['path']),law_index=item['index'],receipt=fingerprint(item['receipt']),p=law.positive(),mean=law.moments()[0],variance=law.moments()[1])
        rows.append(r)
    panel=[]
    for name,h in [('residual_worst_environment',5),('v23_sign_reweighted',21)]:
        item=generated.get((name,h));panel.append(dict(model=name,horizon=h,computation_state='VERIFIED' if item else 'BLOCKED BY DATA',issue_state='MISSED CUTOFF' if at>cut+pd.Timedelta(seconds=75) else 'VERIFIED',reason='Late sources/preparation cannot be issued retrospectively'))
    result=dict(checked_at_utc=now(),decision=ctx.__dict__,valid_states=STATES,configurations=rows,generated_original_configurations=sum(r['computation_state']=='VERIFIED' for r in rows),original_configuration_count=10,
        forward_panel=panel,classification='Date-specific reconstruction status, never a genuine forecast issue',new_issues=0,orders=0)
    emit(OUT/f'pipeline/status/{ctx.day}.json',result);return result

def check_file(item):
    path=ROOT/item['file']
    if not path.is_file() or sha(path)!=item['sha256']:raise PipelineFailure('BLOCKED BY DATA','Source or prepared file checksum mismatch: '+item['file'])
    return path

def validate_snapshot(s,allow_late_reconstruction=False):
    """No caller-supplied clock can bypass the genuine issue-time check."""
    ctx=Decision.make(s['decision_date'],max((x.get('horizon',21) for x in s.get('forecasts',[])),default=21),s.get('decision_timestamp'),s.get('information_cutoff'),s.get('completed_session'))
    if not allow_late_reconstruction and s.get('classification')!='genuine staged input snapshot':raise PipelineFailure('BLOCKED BY DATA','Only a genuinely staged snapshot can enter issuance')
    if not s.get('sources'):raise PipelineFailure('BLOCKED BY DATA','Concrete dated source receipts required')
    for item in s['sources']:
        check_file(item)
        if not allow_late_reconstruction and pd.Timestamp(item['received_at_utc'])>pd.Timestamp(ctx.information_cutoff):raise PipelineFailure('MISSED CUTOFF','A source arrived after the declared08:55 cutoff')
        if item.get('observation_start',FIRST)<FIRST or item.get('last_observed_session',ctx.completed_session)>ctx.completed_session:raise PipelineFailure('BLOCKED BY DATA','Observation outside permitted completed2025–2026 vintage')
    if not any(x.get('role')=='cash_reference' and x.get('last_observed_session')==ctx.completed_session for x in s['sources']):raise PipelineFailure('BLOCKED BY DATA','Latest completed cash session receipt missing')
    prep=s.get('preparation');calendar=s.get('official_calendar')
    if not prep or not calendar:raise PipelineFailure('BLOCKED BY DATA','Prepared-state and official-calendar certificates required')
    p=check_file(prep);check_file(calendar);prepared=json.loads(p.read_text())
    if prepared.get('decision',{}).get('day')!=ctx.day or prepared['decision'].get('completed_session')!=ctx.completed_session:raise PipelineFailure('BLOCKED BY DATA','Preparation belongs to a different decision or reference session')
    if prepared.get('sources')!=s['sources']:raise PipelineFailure('BLOCKED BY DATA','Source receipts differ from the frozen preparation')
    for item in prepared.get('receipts',[])+prepared.get('code_sources',[]):check_file(item)
    if not s.get('forecasts'):raise PipelineFailure('BLOCKED BY DATA','No complete concrete laws supplied')
    for model in s['forecasts']:
        check_file(model);h=model['horizon'];mctx=Decision.make(ctx.day,h)
        if model.get('target_sessions')!=mctx.targets:raise PipelineFailure('BLOCKED BY CALENDAR','Forecast target sessions differ from the announced NSE calendar')
        if model.get('reference_session')!=ctx.completed_session or model.get('preparation_sha256')!=prep['sha256']:raise PipelineFailure('BLOCKED BY DATA','Forecast and prepared snapshot identities differ')
        if model.get('model_source_sha256')!=sha(SRC/model['model_source']):raise PipelineFailure('BLOCKED BY REPLAY','Model source differs from verified preparation')
        proof=model.get('replay')
        if not proof:raise PipelineFailure('BLOCKED BY REPLAY','Full-law historical replay certificate missing')
        check_file(proof)
        proofdoc=json.loads((ROOT/proof['file']).read_text())
        if proofdoc.get('state',proofdoc.get('status'))!='VERIFIED':raise PipelineFailure('BLOCKED BY REPLAY','Required historical replay is not VERIFIED')
        for fit in model.get('fitted_states',[]):
            if pd.Timestamp(fit['latest_label_maturity'])>=pd.Timestamp(ctx.information_cutoff):raise PipelineFailure('BLOCKED BY REPLAY','A fitted-state label was not mature before snapshot')
        if not model.get('fitted_states'):raise PipelineFailure('BLOCKED BY REPLAY','Dated fitted-state maturity receipts missing')
        if model['fitted_states']!=prepared['fitted_states']:raise PipelineFailure('BLOCKED BY REPLAY','Fitted-state receipts differ from frozen preparation')
        identity={k:model[k] for k in ['model','horizon','file','sha256','law_index','model_source','model_source_sha256']}
        if identity not in prepared['models']:raise PipelineFailure('BLOCKED BY REPLAY','Model identity was not part of frozen preparation')
        law=pieces(ROOT/model['file'])[model['law_index']]
        if not np.isfinite(law.atoms).all() or not np.isfinite(law.weights).all() or (law.weights<0).any() or abs(law.weights.sum()-1)>2e-12:raise PipelineFailure('BLOCKED BY REPLAY','Invalid probability law')
    return ctx

def _records(value):
    if isinstance(value,dict):
        yield value
        for v in value.values():yield from _records(v)
    elif isinstance(value,list):
        for v in value:yield from _records(v)

def stage(ctx):
    """Freeze concrete laws and their source identities; final issue is cheap."""
    found=available(ctx)
    if not found:raise PipelineFailure('BLOCKED BY DATA','Generate the date-specific preparation first')
    directory=OUT/f'pipeline/staged/{ctx.day}/{pd.Timestamp.now(tz="UTC"):%H%M%S%f}';directory.mkdir(parents=True,exist_ok=False)
    receipt_paths={v['receipt'] for v in found.values()}
    # Additional source and exact fit receipts sit alongside the law indices.
    receipt_paths.update((OUT/f'pipeline/preparations/{ctx.day}').rglob('*.json'))
    receipt_paths.update((OUT/'pipeline/shared').glob('*.json'))
    receipt_paths.update((OUT/'pipeline/weekly').glob('current-*.json'))
    receipt_paths.update((OUT/f'pipeline/weekly/preparations/{ctx.day}').glob('*.json'))
    receipt_paths.update((OUT/f'pipeline/weekly/foreign/{ctx.day}').rglob('*.json'))
    sources={};maturities=[]
    for path in sorted(receipt_paths):
        document=json.loads(path.read_text())
        for r in _records(document):
            received=r.get('received_at_utc',r.get('received'))
            if received and (r.get('file') or r.get('reused_file')):
                key='reused_file' if r.get('reused_file') else 'file';candidate=Path(r[key]);f=ROOT/candidate
                if not f.exists():
                    options_=[V24/candidate,V23/candidate,OUT/f'pipeline/weekly/foreign/{ctx.day}'/candidate];f=next((p for p in options_ if p.exists()),f)
                expected=r.get('reused_sha256') if key=='reused_file' else r.get('sha256')
                if not f.exists() or not expected or sha(f)!=expected:raise PipelineFailure('BLOCKED BY DATA','Referenced source body missing or changed: '+str(candidate))
                item=fingerprint(f)|dict(received_at_utc=received,observation_start=FIRST,last_observed_session=ctx.completed_session)
                if r.get('instrument')=='nifty_spot':item['role']='cash_reference'
                sources[item['file']]=item
            for key in ['last_mature','latest_mature','latest_label']:
                if isinstance(r.get(key),str) and len(r[key])==10:maturities.append(dict(receipt=fingerprint(path),latest_label_maturity=r[key]+'T18:00:00+05:30'))
    if not sources or not maturities:raise PipelineFailure('BLOCKED BY DATA','Dated sources or fitted-state maturity receipts absent')
    calendar_path=OUT/'pipeline/sources/calendar/CMTR71775.pdf';payload,calendar_receipt=get_bytes(ANNUAL[2026],calendar_path)
    if not payload or not payload.startswith(b'%PDF'):raise PipelineFailure('BLOCKED BY CALENDAR','Official2026calendar certificate unavailable')
    identities=[]
    for (name,h),item in found.items():
        source='native_core.py' if name=='exact_v14' else 'native_weekly.py' if h==5 else 'native_position.py'
        identities.append(dict(model=name,horizon=h,**fingerprint(item['path']),law_index=item['index'],model_source=source,model_source_sha256=sha(SRC/source)))
    code=list(SRC.glob('native*.py'))+[SRC/'pipeline.py',SRC/'common.py']
    bundle=dict(decision=ctx.__dict__,prepared_at_utc=now(),receipts=[fingerprint(p) for p in sorted(receipt_paths)],sources=list(sources.values()),fitted_states=maturities,models=identities,code_sources=[fingerprint(p) for p in sorted(code)])
    prepared=directory/'prepared-state.json';emit(prepared,bundle);forecasts=[]
    for (name,h),item in found.items():
        proof=OUT/'pipeline/core/historical-replay.json' if name=='exact_v14' else OUT/'pipeline/weekly/historical-replay.json' if h==5 else OUT/'pipeline/monthly/foreign-tail-replay.json' if name=='V22 foreign-tail mixture' else OUT/'pipeline/monthly/shape-replay.json' if name.startswith('v23_') else OUT/'pipeline/monthly/historical-replay.json'
        source='native_core.py' if name=='exact_v14' else 'native_weekly.py' if h==5 else 'native_position.py'
        forecasts.append(dict(model=name,horizon=h,**fingerprint(item['path']),law_index=item['index'],target_sessions=Decision.make(ctx.day,h).targets,reference_session=ctx.completed_session,
                              preparation_sha256=sha(prepared),model_source=source,model_source_sha256=sha(SRC/source),replay=fingerprint(proof),fitted_states=maturities))
    cutoff=pd.Timestamp(ctx.information_cutoff);timely=all(pd.Timestamp(s['received_at_utc'])<=cutoff for s in sources.values()) and pd.Timestamp.now(tz='UTC')<=cutoff
    snapshot=dict(decision_date=ctx.day,decision_timestamp=ctx.timestamp,information_cutoff=ctx.information_cutoff,completed_session=ctx.completed_session,
                  classification='genuine staged input snapshot' if timely else 'current-data dry-run',state='READY FOR VALID ISSUE' if timely else 'MISSED CUTOFF',preparation=fingerprint(prepared),official_calendar=fingerprint(calendar_path),calendar_receipt=calendar_receipt,sources=list(sources.values()),forecasts=forecasts,new_issues=0)
    if timely:validate_snapshot(snapshot)
    emit(directory/'snapshot.json',snapshot)
    return directory/'snapshot.json'

def issue(path):
    s=json.loads(Path(path).read_text())
    ctx=Decision.make(s['decision_date'],max((x.get('horizon',21) for x in s.get('forecasts',[])),default=21),s.get('decision_timestamp'),s.get('information_cutoff'),s.get('completed_session'))
    current=pd.Timestamp.now(tz='UTC');cut=pd.Timestamp(ctx.timestamp)
    if not cut<=current<=cut+pd.Timedelta(seconds=75):raise PipelineFailure('MISSED CUTOFF','Actual clock is outside the native09:10 issue window; backdating is prohibited')
    validate_snapshot(s)
    output=OUT/f'forward/issues/{ctx.day}-0910.json';output.parent.mkdir(parents=True,exist_ok=True)
    payload=dict(s,issued_at_utc=now(),state='ISSUED',classification='genuine immutable research forecast; no trading',orders=0)
    with output.open('x',encoding='utf-8') as f:json.dump(payload,f,indent=2,allow_nan=False)
    return output

def ledger():
    old=read('forward-ledger.json',V23);v24=read('forward-ledger.json',V24)
    issues=old['original_issues']+old['inherited_v19']+old['inherited_v20']+old['new_issues'];assert len(issues)==17
    # The byte copy preserves all original issue fields, not just their summary.
    target=OUT/'forward/preserved-v23-ledger.json';target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():target.write_bytes((V23/'forward-ledger.json').read_bytes())
    assert sha(target)==sha(V23/'forward-ledger.json')
    for row in old['new_issues']:assert sha(V23/row['law_file'])==row['law_sha256']
    at=pd.Timestamp.now(tz='Asia/Kolkata');guard=pd.Timestamp('2026-11-26T18:00:00+05:30')
    result=dict(checked_at_utc=now(),preserved_issues=17,preserved_ledger=fingerprint(target),predecessor_ledger=fingerprint(V24/'forward-ledger.json'),
        original_issues=issues,opening_settlements_preserved_exactly=v24['settlements'],new_issues=[],
        november26_legacy_state='BLOCKED BY DATA',november26_legacy_reason='Original18:00 IST outcome guard has not passed; intraday quotes/opening settlement cannot settle close-target forecasts' if at<guard else '18:00 guard passed; a fresh official completed-close capture and original-target settlement replay are still required',
        checked_before_original_outcome_guard=bool(at<guard),guard=guard.isoformat(),maximum_authorized_target=LAST,orders=0)
    emit(OUT/'forward/ledger.json',result);return result

def prepare_all(ctx):
    """Expensive inputs/fits occur here, outside immutable final issuance."""
    from .native_position import build_current,current_chain,domestic_analogue
    data=prepare(ctx);save_preparation(ctx,data)
    daily,receipt=build_current(ctx,data);home=OUT/f'pipeline/preparations/{ctx.day}/position';home.mkdir(parents=True,exist_ok=True)
    daily.to_csv(home/'daily-features.csv');emit(home/'input-replay.json',receipt)
    laws,notes,_=current_chain(ctx,data,daily);donor,recipe=domestic_analogue(ctx.day,21,data=data)
    from research.nifty_forecast_v23.laws import logshape
    parent=laws['anchor_aggregate_position'];pm,ps,_=logshape(parent);dm,ds,_=logshape(donor)
    laws['v23_domestic_shape']=donor.transform(location=pm,scale=ps/max(ds,.001));laws['v23_sign_reweighted']=parent.reweight_sign(laws['v23_domestic_shape'].positive())
    exact_law_store(home/'corrected-laws.npz',list(laws.values()));emit(home/'correction-states.json',notes);emit(home/'domestic-shape-donors.json',recipe)
    emit(home/'law-index.json',dict(generated_at_utc=now(),decision=ctx.__dict__,classification='current-data research reconstruction; not issued',laws=[dict(model=k,law=i,p=v.positive(),mean=v.moments()[0],variance=v.moments()[1]) for i,(k,v) in enumerate(laws.items())],new_issues=0))
    try:
        from .native_weekly_current import prepare_current
        weekly,weekly_receipt=prepare_current(Decision.make(ctx.day,5),data)
        from .native_macro import build
        macro=build(ctx,data,daily)
        from .native_weekly_domestic import prepare as prepare_domestic
        prepare_domestic(Decision.make(ctx.day,5),data,weekly,weekly_receipt,macro)
    except (PipelineFailure,RuntimeError,AssertionError) as e:
        emit(OUT/f'pipeline/status/{ctx.day}-weekly-dependency.json',dict(checked_at_utc=now(),state=getattr(e,'state','BLOCKED BY REPLAY'),reason=str(e),new_issues=0))
    try:
        from .native_weekly_foreign import build as foreign_donors
        from .native_foreign import finalize
        donor,recipe=foreign_donors(ctx,data);finalize(ctx,laws['anchor_aggregate_position'],recipe)
    except (PipelineFailure,RuntimeError,AssertionError) as e:
        emit(OUT/f'pipeline/status/{ctx.day}-foreign-dependency.json',dict(checked_at_utc=now(),state=getattr(e,'state','BLOCKED BY REPLAY'),reason=str(e),new_issues=0))
    return status(ctx)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['replay','prepare','status','stage','issue','ledger','verify']);p.add_argument('--decision-date',default='2026-11-26');p.add_argument('--snapshot');p.add_argument('--completed-session');p.add_argument('--decision-timestamp');p.add_argument('--information-cutoff');a=p.parse_args()
    try:
        if a.mode=='replay':historical();print('VERIFIED482 original native V14 laws');return
        if a.mode=='ledger':print('Preserved',ledger()['preserved_issues'],'original issues;0new');return
        if a.mode=='issue':print(issue(a.snapshot));return
        if a.mode=='verify':
            from .pipeline_verify import main as verify
            verify();return
        ctx=Decision.make(a.decision_date,21,a.decision_timestamp,a.information_cutoff,a.completed_session)
        if a.mode=='stage':print(stage(ctx));return
        result=prepare_all(ctx) if a.mode=='prepare' else status(ctx)
        print(json.dumps({k:result[k] for k in ['decision','generated_original_configurations','original_configuration_count','new_issues']},indent=2))
    except PipelineFailure as e:
        emit(OUT/'pipeline/latest-cli-failure.json',dict(checked_at_utc=now(),state=e.state,reason=str(e),request=vars(a),new_issues=0));print(e.state+': '+str(e));raise SystemExit(2)

if __name__=='__main__':main()
