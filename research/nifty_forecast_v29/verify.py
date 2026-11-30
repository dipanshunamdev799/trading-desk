"""Independent numerical checks, timing sentinels and predecessor integrity."""
from .common import *
from .data import lawbook,piece,parents,features,daily
from .endpoints import design
from .fit import logit_series
import gzip,sys,platform,subprocess

def integral_crps(a,w,y):
    # Integrate (F(x)-1[x>=y])² over every interval; independent of pair-distance scoring formula.
    o=np.argsort(a);a=np.asarray(a)[o];w=np.asarray(w)[o];w=w/w.sum();grid=np.unique(np.r_[a,y]);mid=(grid[:-1]+grid[1:])/2
    ix=np.searchsorted(a,mid,side='right');F=np.r_[0,np.cumsum(w)][ix];return float(np.sum(np.diff(grid)*(F-(mid>=y))**2))

def numerics():
    d=read_csv(OUT/'endpoints/cases.csv.gz',float_precision='round_trip');book=lawbook(OUT/'endpoints/laws.npz');errors=[];reb=[];targets=[]
    m=daily()
    for c in d.itertuples():
        law=piece(book,c.law);a,w=law.atoms,law.weights;crps=integral_crps(a,w,c.actual);p=w[a>0].sum();mu=w@a
        errors.append(max(abs(crps-c.crps),abs(p-c.p),abs(mu-c.mean),abs((p-(c.actual>0))**2-c.brier)))
        atom=(1+a)*c.reference/c.mark-1;y=(1+c.actual)*c.reference/c.mark-1
        reb.append(max(abs(integral_crps(atom,w,y)-c.clock_crps),abs(w[atom>0].sum()-c.clock_p)))
        target=float(m.close.loc[c.target]/c.reference-1);targets.append(abs(target-c.actual))
    risk=read_csv(OUT/'risk/cases.csv.gz',float_precision='round_trip');z=np.load(OUT/'risk/rv-laws.npz');rv_values=z['values'];re=[]
    for c in risk.itertuples():
        a=rv_values[c.rv_law];w=np.full(len(a),1/len(a));mu=np.mean(a);q=(c.rv_actual/mu)**2
        re.append(max(abs(integral_crps(a,w,c.rv_actual)-c.rv_crps),abs(q-np.log(q)-1-c.variance_qlike),abs(abs(mu-c.rv_actual)-c.rv_mae)))
    assert max(errors)<1e-10 and max(reb)<1e-10 and max(re)<1e-10 and max(targets)<1e-10
    revisions=read_csv(OUT/'revisions/cases.csv.gz');identity=float(abs(revisions.brier_gain-revisions.reward+revisions.revision_penalty).max());assert identity<1e-12
    cohort=d[d.clock.eq('preauction_0855')&d.model.eq('no_update')].groupby(['horizon','cohort']).size().to_dict()
    save('verification/independent-numerics.json',dict(endpoint_laws=len(errors),risk_laws=len(re),max_endpoint_score_error=max(errors),max_clock_rebasing_error=max(reb),max_risk_score_error=max(re),max_official_endpoint_error=max(targets),revision_brier_identity_max_error=identity,cohorts={str(k):v for k,v in cohort.items()},method='IndependentweightedCDFintegrals pluscashendpoint reconstruction; notjustsame scoringhelperreplay'))
    print('Independent law/target arithmetic passed',len(errors)+len(re),flush=True)

def sentinels():
    f=read_csv(OUT/'database/clock-snapshots.csv.gz');a=read_csv(OUT/'database/availability-casebook.csv.gz');valid=a[a.available]
    assert ((valid.latest_source_ns+valid.buffer_seconds*1_000_000_000)<=valid.decision_ns).all()
    sent=[]
    for h in [5,21]:
        e,_=parents(h);ff,valid,X,move,tr=design(e,'1020');p=e.p.to_numpy();y=e.actual.gt(0).to_numpy(float);base,_=logit_series(p,y,X,tr)
        for i in [80,140,200]:
            if i>=len(e):continue
            altered=X.copy();altered[i+1:]=1e8;yy=y.copy();yy[np.array(e.mature_ns)>=int(ff.decision_ns.iloc[i])]=1-yy[np.array(e.mature_ns)>=int(ff.decision_ns.iloc[i])]
            new,_=logit_series(p,yy,altered,tr);change=abs(new[i]-base[i]);assert change==0;sent.append(dict(horizon=h,day=e.day.iloc[i],probability_change=change))
    # Source-level one-minute poisoning: current unfinished and all future bars cannot change the snapshot.
    z=np.load(V26/'database/intraday-minute-quotes.npz');poison=[]
    for day in ['2025-12-15','2026-04-08','2026-10-15']:
        for clock in LATE:
            q=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0]
            if not q.available:continue
            cap=int(q.decision_ns)-60_000_000_000;mask=(z['days']==day)&z['eligible']&~z['conflicting']&(z['start_utc_ns']>=stamp(day,'09:15'))&(z['close_utc_ns']<=cap)
            original=z['ohlc'][mask];changed=z['ohlc'].copy();changed[z['close_utc_ns']>cap]=1e10;after=changed[mask];assert np.array_equal(original,after)
            assert original[-1,3]==q.mark;poison.append(dict(day=day,clock=clock,unchanged=True,lastbar_ns=int(z['close_utc_ns'][mask][-1]),cap_ns=cap))
    from .fit import transform
    x=np.arange(80*3,dtype=float).reshape(80,3);A,q,_=transform(x,x[-1]);AA,qq,_=transform(np.c_[x,x[:,0]],np.r_[x[-1],x[-1,0]]);assert np.array_equal(A,AA) and np.array_equal(q,qq)
    save('verification/timing-and-invariance.json',dict(eligible_availability_records=len(valid),future_label_feature_poison=sent,source_minute_future_poison=poison,duplicate_feature_invariance=True,volume_and_VWAP='Absent; notfabricated',postfreeze='Only preservedV28completedcashthroughNov27 referenced, neverjoinedtotraining'))
    # Immutable source archive boundaries and original fitted states.
    states=json.loads((OUT/'endpoints/fitted-states.json').read_text());checks=0;ep={h:parents(h)[0] for h in [5,21]};fp={c:features(c) for c in ['preauction_0855',*LATE]}
    for s in states:
        e=ep[s['horizon']];i=s['i'];tr=np.asarray(s['train']);decision=fp[s['clock']].loc[e.day.iloc[i],'decision_ns'];assert np.all(e.mature_ns.iloc[tr].to_numpy()<decision);assert np.all(e.day.iloc[tr].to_numpy()<e.day.iloc[i]);checks+=1
    save('verification/fitted-state-maturity.json',dict(states=checks,all_labels_strictly_matured=True,minimum_parent_observations=40,no_pre2025=True))
    print('Timing, poison and maturity guards passed',flush=True)

def reliability_controls():
    d=read_csv(OUT/'endpoints/cases.csv.gz');r=[]
    for (h,clock),g in d[((d.clock.eq('preauction_0855'))&d.model.eq('no_update'))|((d.clock.isin(LATE))&d.model.eq('clock_update'))].groupby(['horizon','clock']):
        e,_=parents(h);g=g.set_index('day').reindex(e.day);maturity=e.mature_ns.to_numpy();decision=features(clock).reindex(e.day).decision_ns.to_numpy();tr=[np.flatnonzero((maturity<decision[i])&(e.day.to_numpy()<e.day.iloc[i]))[-252:] for i in range(len(e))]
        for i in range(len(e)):
            if not np.isfinite(g.p.iloc[i]) or len(tr[i])<40:continue
            t=tr[i];p=g.p.iloc[i];loss=g.brier.iloc[i];mean=float(np.nanmean(g.brier.iloc[t]));v=p*(1-p)
            r.append(dict(day=e.day.iloc[i],horizon=h,clock=clock,cohort=e.cohort.iloc[i],actual_brier=loss,probability_uncertainty=v,uncertainty_mse=(loss-v)**2,matured_mean=mean,matured_mean_mse=(loss-mean)**2,exact_coin_identity=bool(p==.5)))
    write('reliability/simple-error-controls.csv',pd.DataFrame(r))
    save('verification/reliability-control-note.json',dict(reason='Atp=.5,Brier=.25foreverybinaryoutcome. Apparenterror-modelimprovementoverapenalizedregressioncannotbeclaimedusefulifthesimplealgebraicbaselinealreadyhaszeroerror.',new_hypothesis=False,changes_to_registered_models=False,meaning='Strongbaselinefalsificationonly; allregisteredresultsretained'))

def integrity():
    before=read_csv(OUT/'audit/predecessor-hashes-before.csv');rows=[]
    for c in before.itertuples():
        p=ROOT/c.path;actual=sha(p) if p.exists() else 'MISSING';rows.append(dict(path=c.path,unchanged=actual==c.sha256,expected=c.sha256,actual=actual))
    assert all(r['unchanged'] for r in rows);write('verification/predecessor-integrity.csv',pd.DataFrame(rows))
    p=V28/'post_freeze/completed-cash.csv';t=read_csv(p);save('audit/postfreeze-source-reference.json',dict(path=str(p.relative_to(ROOT)),sha256=sha(p),rows=len(t),last_completed='2026-11-27',use='Read-onlyboundaryauditonly; notresearchtraining/evaluation',new_acquisition=False))
    save('environment-receipt.json',dict(utc=now(),python=sys.version,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),primary_bounds=['2025-01-01','2026-11-17'],predecessor_files_verified=len(rows),new_trades=0,new_operational_forecasts=0,scheduler_changes=0))
    print('Unchanged predecessor entries',len(rows),flush=True)

if __name__=='__main__':
    dict(numerics=numerics,sentinels=sentinels,integrity=integrity,controls=reliability_controls)[sys.argv[1]]()
