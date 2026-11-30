"""Forecast-only exact V14 engine, dependency gates and immutable issue transport.

Historical preparation never invokes predecessor research writers. A live snapshot
must supply every verified upstream node; missing nodes are explicit failures.
"""
from dataclasses import dataclass
import subprocess
from .common import *
from .laws import Law,score,store
from research.nifty_forecast_v14.volatility import robust_design,ridge,design_apply
from research.nifty_forecast_v14.endpoint import center_scale,mix_samples
from research.nifty_forecast_v14.data import DOM

V14=ROOT/'artifacts/nifty_forecast_v14/2026-11-25/run-001'
V13=sorted((ROOT/'artifacts/nifty_forecast_v13').glob('*/run-*'))[-1]
V12=ROOT/'artifacts/nifty_forecast_v12/2026-11-24/run-001'

class DependencyFailure(RuntimeError):
    pass

def native_v14(h,a,mu,sigma,atm,gjr,features=None,history=None,target=None):
    """Exact original weekly sign shrinkage and monthly domestic/GJR formulas."""
    w=np.full(len(a),1/len(a));h0=float(atm*np.sqrt(h/252))
    reference=mu+(a-mu)*np.clip(h0/sigma,.60,1.55)
    aw=center_scale(reference,w,mu,np.sqrt(w@np.square(reference-mu)))
    if h==5:
        probability=float(w@(aw>0));shrink=.70*probability+.15
        x,q=mix_samples(aw[aw>0],aw[aw<=0],shrink) if 0<probability<1 else (aw,w)
        return Law.build(x,q),dict(kind='sign_shrinkage',atm_horizon_sd=h0,original_p=probability,sign_mass=shrink)
    if features is None or history is None or target is None:
        raise DependencyFailure('Monthly exact V14 requires its dated domestic feature row, training matrix and matured target rows')
    fields=DOM+('rotation_risk','breadth_expansion','breadth_iv','atm','vrp','iv_skew','term_slope')
    z,current,transform=robust_design(history,features,fields)
    scales=history.atm.fillna(history.rv21).to_numpy().clip(.026)*np.sqrt(h/252)
    response=target.endpoint_return.to_numpy()/scales
    coefficient=ridge(z,response,250.)
    target_mu=float(np.clip(design_apply(current,coefficient)[0]*h0,-.032,.032))
    width=float(np.clip(gjr*np.sqrt(h/252)/sigma,.60,1.55)*sigma)
    shift=.19*(target_mu-mu)
    law=Law.build(center_scale(aw-mu,w,mu+shift,width),w)
    return law,dict(kind='domestic_location_gjr_scale',features=transform,coefficients=coefficient.tolist(),
        target_location=target_mu,location_shift=shift,gjr_horizon_sd=gjr*np.sqrt(h/252),parent_mean=mu,parent_sd=sigma)

def dependency_graph():
    return [
      dict(id='V12_PHASE',requires=['dated native feature row','frozen phase-calendar positions','phase outer/inner coefficient states','matured validation errors','historical fallback returns'],source='research/nifty_forecast_v12/phase.py',state='models/phase/*.joblib; laws/phase.npz',time='Monthly fold fit; all labels before fold boundary',transform='Five complete phase-law mixture with 65% residual / 35% history',replay='Re-evaluate cached phase betas on archived feature rows; compare exact atom law',blocker='Current complete native input matrix and its exact phase-state replay are required'),
      dict(id='V12_GROUP',requires=['V12_STAT','V12_IV_SCALE','V12_JOINT_IV','V12_PHASE','V12_HIST'],source='research/nifty_forecast_v12/ensemble.py',state='ensemble-registry.json; fixed group weights',time='Declared native decision and prior-session options',transform='Group-balanced complete distribution mixture',replay='Archived member atoms and exact fixed mixture',blocker='Fresh component laws require verified market features'),
      dict(id='V12_NEUTRAL',requires=['matured 2025+ return library','fixed neutral law configuration'],source='research/nifty_forecast_v10/experiments.py',state='neutral model configuration; law archive',time='Only outcomes ending before original origin',transform='Symmetric empirical law',replay='Exact quantile and moment reconstruction',blocker='Forward donor window and raw source references must be generated and checked'),
      dict(id='V13_GRID',requires=['V12_PHASE','V12_GROUP','V12_NEUTRAL'],source='research/nifty_forecast_v13/volatility.py',state='prior-endpoint-quantiles.npz',time='V12 law must exist before native issue',transform='512 fixed inverse-CDF points plus exact original arithmetic mean and SD',replay='Quantiles and moments compared to original V12 atoms',blocker='Fresh V12 laws; a historical lookup is insufficient'),
      dict(id='V14_GJR',requires=['published cash returns since 2025','frozen monthly GJR parameters'],source='research/nifty_forecast_v14/volatility.py',state='process-fits.json; exact variance filter',time='Reference cash close; fit_first >= 2025-01-01',transform='Student GJR variance recurrence, annualized horizon RMS',replay='Replay original November variance curves then append certified post-freeze returns',blocker='Core cached risk continuation already available; latest closed-session receipts still required'),
      dict(id='V14_NATIVE',requires=['V13_GRID','V14_GJR','prior official option ATM/term state','dated domestic inputs for monthly'],source='research/nifty_forecast_v14/endpoint.py',state='178 matured-origin monthly Ridge; weekly sign-shrink formula',time='08:55 input snapshot, 09:10 issue',transform='Weekly fixed 70/30 sign shrink; monthly domestic location with GJR scale',replay='Independent forecast-only engine reconstructs all 482 archived native laws',blocker='Current V12 grid and exact domestic feature row not restored by risk availability alone'),
      dict(id='V18',requires=['V14_NATIVE','eligible timed issuer announcements','completed corporate price reactions','earlier mature parent errors'],source='research/nifty_forecast_v18/forecast.py',state='frozen event feature and residual recipe',time='Issuer publication and reaction eligibility <=08:55',transform='Bounded chronological corporate residual correction',replay='Recompute correction on matched parent and original errors',blocker='Current corporate state and fresh exact V14 law'),
      dict(id='V19',requires=['V14_NATIVE','eligible participant OI/volume and positioning history'],source='research/nifty_forecast_v19/forecast.py',state='positioning matrices and earlier residual fits',time='Declared 08:15 report allowance; 08:55 snapshot',transform='Aggregate positioning log-location correction',replay='Actual prior source availability and exact residual-training cut',blocker='Fresh exact V14 plus consecutive positioning history'),
      dict(id='V20',requires=['V18','V19','V14_NATIVE','calendar-aware prior errors and participant lags'],source='research/nifty_forecast_v20/native.py',state='omit latest 21; eight-day embargo; smooth5 settings',time='Same native 09:10 issue; past labels strictly ended',transform='Re-fit fixed residual design with exact omissions or smoothed inputs',replay='Exact shifts and complete law against native-mechanism cases',blocker='Upstream current laws and dated residual state'),
      dict(id='V21',requires=['V20','guarded constituent weights','current stock/sector forecast proxies'],source='research/nifty_forecast_v21/joint.py',state='joint proxy and chronological anchor corrections',time='Proxy inputs <=08:55; no realized future constituent contributions',transform='Weekly asymmetry or monthly aggregate positioning correction',replay='Exact proxy construction and earlier-only error head',blocker='Fresh constituent/proxy state and native anchors'),
      dict(id='V22',requires=['V21','V20','domestic residual inputs','mature foreign tail donors'],source='research/nifty_forecast_v22/india.py',state='140 mature cases; fixed residual and 12% foreign-tail law mixture',time='Foreign/local targets fully mature by 08:55 snapshot',transform='Domestic correction and complete-law tail mixture',replay='Same donors, mapping, coefficients and native parents',blocker='Fresh exact parents plus current domestic/foreign state'),
      dict(id='V23',requires=['V21','V22','eligible domestic return library'],source='research/nifty_forecast_v23/forecast.py',state='Fixed median/IDR mapping; original sign-mass projection',time='Native parent available at 09:10',transform='Shape replacement or reweight original parent atoms',replay='Exact shape law, positive mass and parent conditional shapes',blocker='Fresh exact positioning parent; donor-only availability does not suffice'),
      dict(id='V24_CALIBRATION',requires=['V21','earlier matured probability forecasts','frozen V24 calibrator'],source='research/nifty_forecast_v24/calibration.py',state='Frozen causal logistic/Beta configuration and data cut',time='No evaluation-wide positive frequency; labels ended before snapshot',transform='Coherent sign KL projection with zero support guard',replay='All calibration coefficients and complete laws archived',blocker='Do not promote a new retrospective variant without forward panel qualification'),
    ]

def historical():
    targets={h:pd.read_csv(V14/f'targets-{h}.csv',index_col=0) for h in HORIZONS}
    features={h:pd.read_csv(V14/f'features-{h}.csv',index_col=0) for h in HORIZONS}
    for h,x in features.items():
        x['rotation_risk']=x.finance*x.vrp;x['breadth_expansion']=x.breadth5*x.atm1;x['breadth_iv']=x.breadth21*x.atm
    with np.load(V13/'prior-endpoint-quantiles.npz') as z:
        old={ (int(h),n,d):(a,m,s) for (h,n,d),a,m,s in zip(z['keys'],z['values'],z['means'],z['sd']) }
    process=pd.read_csv(V14/'process-risk-predictions.csv');process=process[process.model.eq('gjr_student')].set_index(['horizon','origin']).prediction
    with np.load(V14/'standalone-endpoint-laws.npz') as z:
        atoms,w,o,keys=z['atoms'],z['weights'],z['offsets'],z['keys']
    refs={(int(h),d,n):(atoms[o[i]:o[i+1]],w[o[i]:o[i+1]]) for i,(h,d,n,tgt) in enumerate(keys)}
    rows=[];book=[];states=[]
    for h in HORIZONS:
        y=targets[h];x=features[h]
        for day,row in y[y.cohort.notna()].iterrows():
            tr=y.index[(y.endpoint<day)&y.endpoint.notna()][-178:]
            a,mu,sd=old[h,'PH_NATIVE_PHASE_MIXTURE' if h==5 else 'NEUTRAL',day]
            law,note=native_v14(h,a,float(mu),float(sd),float(x.at[day,'atm']),float(process.loc[h,day]),x.loc[[day]],x.loc[tr],y.loc[tr])
            wanted='sign_shrinkage' if h==5 else 'domestic_location_gjr_scale'
            original=Law.build(*refs[h,day,wanted])
            np.testing.assert_allclose(law.atoms,original.atoms,rtol=0,atol=4e-12)
            np.testing.assert_allclose(law.weights,original.weights,rtol=0,atol=2e-12)
            rows.append(dict(horizon=h,origin=day,target=row.endpoint,cohort=row.cohort,model=wanted,law=len(book),
                max_atom_difference=float(abs(law.atoms-original.atoms).max()),last_mature=y.loc[tr].endpoint.max(),
                **score(law,float(row.endpoint_return),h)))
            book.append(law)
            states.append(dict(horizon=h,origin=day,training_origins=tr.to_list(),last_mature=y.loc[tr].endpoint.max(),**note))
    write('pipeline/native-v14-replay.csv.gz',pd.DataFrame(rows));store('pipeline/native-v14-laws.npz',book)
    save('pipeline/replayed-fitted-states.json',states)
    save('pipeline/historical-replay.json',dict(verified_at_utc=now(),native_v14_forecasts=len(rows),max_atom_difference=max(r['max_atom_difference'] for r in rows),
        scope='Fresh exact V14 endpoint calculations from archived V12/V13 quantile grids, risk values and dated domestic training inputs. Does not claim current complete upstream-chain readiness.',
        not_invoked='No old research run(), register(), verify() or generation writers'))
    print('Forecast-only V14 engine exactly replayed',len(rows),'native laws.',flush=True)

def validate_snapshot(snapshot,cutoff):
    if snapshot.get('classification') not in ['genuine staged input snapshot','current-data dry-run']:
        raise DependencyFailure('Missing explicit snapshot classification')
    cut=pd.Timestamp(cutoff);cut=cut.tz_convert('UTC')
    bound=cut-pd.Timedelta(minutes=15)
    if not snapshot.get('sources'):raise DependencyFailure('Missing authenticated source receipts')
    for item in snapshot.get('sources',[]):
        if sha(ROOT/item['file'])!=item['sha256']:raise DependencyFailure('Source checksum changed')
        received=pd.Timestamp(item['received_at_utc'])
        if received>bound:raise DependencyFailure('Source arrived after the 08:55 snapshot; cannot enter a 09:10 issue')
        if item.get('observation_start',FIRST)<FIRST:raise DependencyFailure('Pre-2025 observation or fitted-state warm-up')
    missing=[node['id'] for node in dependency_graph() if node['id'] not in snapshot.get('verified_nodes',[])]
    if missing:raise DependencyFailure('Unverified exact dependency nodes: '+', '.join(missing))
    proof={p['id']:p for p in snapshot.get('node_receipts',[])}
    for node in snapshot['verified_nodes']:
        if node not in proof or not proof[node].get('passed'):raise DependencyFailure('Missing passed node replay receipt: '+node)
        value=proof[node]
        if sha(ROOT/value['file'])!=value['sha256']:raise DependencyFailure('Node replay receipt checksum changed')
    return True

def dry_run():
    option=read('forward/native-source-readiness.json',V23)
    raw=option['authenticated_options']
    existing=[r for r in raw if 'file' in r and (V23/r['file']).is_file() and sha(V23/r['file'])==r['sha256']]
    from .forward import credential
    before=OUT/'pipeline/current-data-dry-run.json'
    if before.exists() and not (OUT/'pipeline/pre-restoration-dry-run.json').exists():
        save('pipeline/pre-restoration-dry-run.json',json.loads(before.read_text()))
    current=[]
    for label,path in [('weekly exact V14','pipeline/current-v14-weekly-dry-run.json'),('monthly exact V14','pipeline/current-v14-monthly-dry-run.json')]:
        if (OUT/path).is_file():current.append(dict(model=label,receipt=path,sha256=sha(OUT/path)))
    blocked=['Fresh timestamped corporate event/reaction feature matrix, exact V18/V20 re-fits and weekly V21 joint-proxy correction',
        'Fresh complete positioning/innovation matrix and five-session smoothing, with exact V19/V20/V21 current replays',
        'V22/V23 current parent overlays depend on those unverified current corrections']
    snapshot=dict(classification='current-data dry-run',requested_native_cutoff='2026-11-26T09:10:00+05:30',
        checked_at_utc=now(),existing_verified_option_books=len(existing),source_credential_present=bool(credential()),
        fresh_nse_opening='Captured separately after the forecast cutoff and strictly excluded from its inputs',
        available_nodes=['official option books','verified cached GJR continuation','403x57 exact domestic input reconstruction','482 neutral grid replays','482 exact historical V14 laws','current weekly phase + nearest-IV V14','current monthly domestic178-origin/GJR V14'],
        verified_current_cores=current,missing_exact_dependencies=blocked,status='two exact V14 cores generated as late dry-runs; downstream native overlays remain blocked',new_issues=0)
    save('pipeline/current-data-dry-run.json',snapshot)
    node_status={'V12_PHASE':'verified403x57 inputs and7 archived November phase forecasts; new weekly phase dry-run',
        'V12_NEUTRAL':'verified482 historical512-point grids; two new neutral cores',
        'V13_GRID':'verified selected phase/neutral branches; alternate group-balanced branch not refreshed',
        'V14_GJR':'verified original monthly fit/filter continuation throughNovember25',
        'V14_NATIVE':'verified482 original laws and two exact current V14 core dry-runs'}
    save('pipeline/dependency-graph.json',dict(nodes=[n|dict(current_status=node_status.get(n['id'],'current downstream input/recipe replay not certified')) for n in dependency_graph()],checked_at_utc=now()))
    tests=[]
    try:
        item=OUT/'registration.json'
        validate_snapshot(dict(classification='current-data dry-run',sources=[dict(file=str(item.relative_to(ROOT)),sha256=sha(item),received_at_utc='2026-11-26T02:00:00+00:00')],verified_nodes=[]),'2026-11-26T09:10:00+05:30')
    except DependencyFailure:
        tests.append(dict(test='Missing nodes fail closed',passed=True))
    source=OUT/'forward/source-receipts.json'
    try:
        validate_snapshot(dict(classification='current-data dry-run',sources=[dict(file=str(source.relative_to(ROOT)),sha256=sha(source),received_at_utc='2026-11-26T04:25:00+00:00')],verified_nodes=[]),'2026-11-26T09:10:00+05:30')
    except DependencyFailure as e:
        assert 'after' in str(e);tests.append(dict(test='Post-cutoff source poison rejected',passed=True))
    save('pipeline/failure-state-tests.json',tests)
    frozen=[('exact_v14',5,[]),('v18_corporate_native',5,['V18 current corporate/reaction state']),('omit_latest_21_training_origins',5,['V18/V20 current corporate state']),
        ('anchor_asymmetry',5,['V20 current parent','V21 current stock/sector proxies']),('exact_v14',21,[]),('v19_position_native',21,['V19 current participant/innovation state']),
        ('smooth5',21,['V19 current participant state','exact five-session design mean']),('anchor_aggregate_position',21,['V20 smooth5 parent','V21 three-position-input correction']),
        ('V22 domestic correction',5,['current V21 weekly parent','current domestic residual state']),('V22 foreign-tail mixture',21,['current V21 monthly parent','fully matured foreign-tail state'])]
    configs=[]
    for model,h,missing in frozen:
        configs.append(dict(model=model,horizon=h,clock='native_0910',input_cutoff='08:55 IST',
            current_status='verified core dry-run; actual09:10 cutoff missed' if not missing else 'blocked; no approximate law emitted',
            required_unverified_current_inputs=missing,code_sources=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p)) for p in [SRC/'pipeline.py',SRC/'native_current.py',SRC/'monthly_current.py']]))
    save('pipeline/frozen-native-configuration-manifest.json',dict(frozen_at_utc=now(),configurations=configs,
        v23_monthly_shape_and_sign='Additional forward panel identifiers depend on the exact current V21 positioning law; blocked until it is verified.',
        interpretation='The selected V14 weekly branch uses PH_NATIVE, and monthly uses NEUTRAL. V12 group-balanced expert is a separate audited branch, not a mathematical input to those two selected V14 cores.',
        scope='Completed2025–2026 observations only; all late acquisitions remain dry-run sources.',orders=False))
    print('Current-data dry-run:',len(current),'verified V14 cores; zero issues; downstream corrections fail closed.',flush=True)

def issue(snapshot_path):
    """Transport only: fully generated and verified laws must already be supplied."""
    snapshot=json.loads(Path(snapshot_path).read_text())
    cut=pd.Timestamp(snapshot['cutoff']);current=pd.Timestamp.now(tz='UTC')
    local=cut.tz_convert('Asia/Kolkata')
    if (local.hour,local.minute,local.second)!=(9,10,0):raise DependencyFailure('Native issuance must declare09:10:00 IST')
    validate_snapshot(snapshot,cut.isoformat())
    if snapshot['classification']!='genuine staged input snapshot':raise DependencyFailure('A dry-run cannot be issued')
    if not cut<=current<=cut+pd.Timedelta(seconds=75):raise DependencyFailure('Actual issue time is outside the declared cutoff window')
    from research.nifty_forecast_v12.alignment import calendar
    decision_day=cut.tz_convert('Asia/Kolkata').date().isoformat()
    previous=[d for d in calendar('2025-12-31') if d<decision_day]
    if not previous:raise DependencyFailure('Reference calendar session unavailable')
    reference_day=previous[-1]
    if snapshot.get('reference_session')!=reference_day:raise DependencyFailure('Stale or misdated reference session')
    cash=[v for v in snapshot['sources'] if v.get('role')=='cash_reference' and v.get('last_observed_session')==reference_day]
    if not cash:raise DependencyFailure('Latest completed cash reference receipt required')
    prepared=snapshot.get('prepared_input_file')
    if not prepared or sha(ROOT/prepared)!=snapshot.get('prepared_input_sha256'):raise DependencyFailure('Verified exact preparation snapshot required')
    targets=snapshot['target_sessions']
    if not targets or targets[-1]>LAST:raise DependencyFailure('Target extends beyond authorized 2026 scope')
    if len(set(targets))!=len(targets) or targets!=sorted(targets):raise DependencyFailure('Target sessions must be unique and ordered')
    planned=[decision_day]+calendar(decision_day)
    if targets!=planned[:len(targets)]:raise DependencyFailure('Targets do not match official-session sequence')
    certificate=snapshot.get('official_calendar_file')
    if not certificate or not (ROOT/certificate).is_file() or sha(ROOT/certificate)!=snapshot.get('official_calendar_sha256'):
        raise DependencyFailure('Verified official calendar source file required')
    if not snapshot.get('forecasts'):raise DependencyFailure('No concrete frozen forecast laws supplied')
    for value in snapshot['forecasts']:
        if sha(ROOT/value['law_file'])!=value['law_sha256']:raise DependencyFailure('Prepared law hash changed')
        if value.get('target_sessions')!=targets[:value.get('horizon',0)]:raise DependencyFailure('Forecast horizon/target sequence mismatch')
        if value.get('reference_session')!=reference_day:raise DependencyFailure('Forecast law has stale reference session')
        if value.get('prepared_input_sha256')!=snapshot['prepared_input_sha256']:raise DependencyFailure('Forecast law does not belong to this preparation snapshot')
    payload=snapshot|dict(issued_at_utc=now(),classification='genuine frozen research forecast; no trading')
    output=OUT/f'forward/issues/{cut.strftime("%Y-%m-%d-%H%M")}.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as file:json.dump(payload,file,indent=2)
    return output

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['replay','dry-run','issue']);parser.add_argument('--snapshot')
    args=parser.parse_args()
    if args.mode=='replay':historical()
    elif args.mode=='dry-run':dry_run()
    else:
        if not args.snapshot:raise DependencyFailure('A concrete verified snapshot is required')
        print(issue(args.snapshot))

if __name__=='__main__':
    main()
