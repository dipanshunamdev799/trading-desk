"""Read-only V24 custody, complete-law replay and direct shape-null refitting."""
import gzip,ast
from .common import *
from research.nifty_forecast_v24.laws import Law,score

def exact_book(path):
    with np.load(path,allow_pickle=False) as z:return tuple(z[k] for k in ['atoms','weights','offsets'])

def replay(frame,book,kind):
    a,w,o=book;maxima={k:0. for k in ['mass','probability','mean','brier','crps']}
    assert np.isfinite(a).all() and np.isfinite(w).all() and w.min()>=0 and (a>-1).all()
    for r in frame.itertuples(index=False):
        i=int(r.law);lo,hi=o[i:i+2];law=Law(a[lo:hi],w[lo:hi])
        p=law.positive();mu=law.moments()[0]
        values=dict(mass=law.weights.sum()-1,probability=p-r.p,mean=mu-r.mean,brier=(p-(r.actual>0))**2-r.brier,crps=law.crps(r.actual)-r.crps)
        for k,v in values.items():maxima[k]=max(maxima[k],abs(float(v)))
    assert max(maxima.values())<3e-10,(kind,maxima)
    return dict(kind=kind,laws=len(frame),atoms=len(a),maximum_differences=maxima)

def custody():
    m=read('manifest.json',V24);rows=[]
    for base,entries in [(V24,m['files']),(ROOT,m['code'])]:
        for row in entries:
            p=base/row['path'];actual=sha(p);assert actual==row['sha256'],str(p)
            rows.append(dict(path=str(p.relative_to(ROOT)),sha256=actual,bytes=p.stat().st_size,scope='V24 immutable predecessor'))
    rows.append(dict(path=str((V24/'manifest.json').relative_to(ROOT)),sha256=sha(V24/'manifest.json'),bytes=(V24/'manifest.json').stat().st_size,scope='V24 manifest'))
    docs=[]
    for p in sorted(V24.glob('*.md')):
        text=p.read_text(encoding='utf-8');docs.append(dict(file=str(p.relative_to(ROOT)),sha256=sha(p),characters=len(text),headings=[line for line in text.splitlines() if line.startswith('#')]))
    assert sum(Path(r['file']).name.startswith('V24_') for r in docs)==23
    sources=[]
    for p in sorted((ROOT/'research/nifty_forecast_v24').glob('*.py')):
        text=p.read_text(encoding='utf-8');tree=ast.parse(text)
        sources.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),characters=len(text),definitions=[dict(name=n.name,line=n.lineno,kind=type(n).__name__) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.ClassDef))]))
    write('reproduction/v24-custody.csv',pd.DataFrame(rows));save('reproduction/v24-reviewed-report-index.json',docs);save('reproduction/v24-reviewed-source-index.json',sources)
    for n in ['registration.json','verification-receipt.json','shape-sign-null-registration.json','shape-sign-null-ranks.json','shape_mapping_implementation_amendment.json','delay-warmup-amendment.json','complete-calibration-state-verification.json']:
        save('reproduction/v24-'+n,read(n,V24))
    return rows

def null_refits():
    from research.nifty_forecast_v24.data import inputs
    from research.nifty_forecast_v24.falsification import run_world,FAMILY
    frame,parents,_,donors,state,_=inputs(21)
    features=pd.read_csv(V22/'international-feature-panel.csv.gz');local=features[features.code.eq('india')].sort_values('day')
    logs=local.observed_daily_return.to_numpy(float);positions={d:i for i,d in enumerate(local.day)}
    fi=np.array([positions[d] for d in frame.day]);di=np.array([positions[d] for d in donors.day])
    recipe=read('shape-sign-null-recipes.json',V24);old=pd.read_csv(V24/'shape-sign-null-cases.csv.gz')
    with gzip.open(V24/'shape-sign-null-fitted-states.json.gz','rt',encoding='utf-8') as f:states=json.load(f)
    methods=FAMILY+['intercept','slope','past_only_shape_selection'];checks=[]
    for rec in recipe['recipes']:
        rep=rec['replicate'];r=logs[np.array(rec['daily_source_positions'])]
        c=np.r_[0.,np.cumsum(np.nan_to_num(r))];y=np.full(len(r),np.nan);y[:-20]=np.expm1(c[21:]-c[:-21])
        pred,selected,fits=run_world(frame,parents,donors,state,y[fi],y[di],rep)
        previous=old[old.replicate.eq(rep)].pivot(index='day',columns='model',values='p').reindex(index=frame.day,columns=methods).to_numpy()
        delta=float(np.max(abs(pred-previous)));assert delta<3e-12
        fiterror=0.
        assert len(fits)==len(states[rep]['fits'])
        for a,b in zip(fits,states[rep]['fits']):
            assert a['training']==b['training'] and a['origin']==b['origin']
            fiterror=max(fiterror,float(np.max(abs(np.array(a['slope'])-b['slope']))),float(np.max(abs(np.array(a['intercept'])-b['intercept']))))
        assert fiterror<3e-12
        for j,m in enumerate(methods):
            saved=old[old.replicate.eq(rep)&old.model.eq(m)].set_index('day').reindex(frame.day)
            np.testing.assert_allclose(saved.brier,(pred[:,j]-(y[fi]>0))**2,atol=3e-12,rtol=0)
            assert saved.selected_shape.tolist()==[FAMILY[k] for k in selected]
        loss=np.mean((pred-(y[fi,None]>0))**2,axis=0)
        checks.append(dict(replicate=rep,world=rec['world'],origins=len(frame),probabilities=pred.size,max_probability_error=delta,max_coefficient_error=fiterror,best_shape_gain=float(loss[4]-min(loss[:4])),selected_shape_gain=float(loss[4]-loss[6])))
        if rep%10==0:print('Independently re-executed V24 shape/sign null world',rep,flush=True)
    result=pd.DataFrame(checks);write('reproduction/v24-null-refit-replay.csv',result)
    return dict(worlds=len(checks),synthetic_nulls=len(checks)-1,probabilities=int(result.probabilities.sum()),maximum_probability_error=float(result.max_probability_error.max()),maximum_coefficient_error=float(result.max_coefficient_error.max()))

def extra_references():
    """Export old neutral at its actual earlier clock, never silently retimed."""
    cases=pd.read_csv(V23/'matched-expert-cases.csv.gz')
    chosen=cases[cases.expert.eq('V17/neutral')&cases.clock.eq('preauction_0855')].sort_values(['horizon','day']).copy()
    a,w,o=exact_book(V23/'matched-expert-laws.npz');laws=[];rows=[]
    for r in chosen.to_dict('records'):
        lo,hi=o[int(r['law']):int(r['law'])+2];law=Law(a[lo:hi],w[lo:hi])
        assert abs(law.crps(r['actual'])-r['crps'])<3e-10
        r.update(model='V17_neutral_0855',source_law=r['law'],source_law_file=str((V23/'matched-expert-laws.npz').relative_to(ROOT)),law=len(laws),source_clock='preauction_0855',kind='earlier_clock_neutral')
        rows.append(r);laws.append(law)
    write('reproduction/neutral-earlier-clock-cases.csv.gz',pd.DataFrame(rows))
    np.savez_compressed(OUT/'reproduction/neutral-earlier-clock-laws.npz',atoms=np.concatenate([d.atoms for d in laws]),weights=np.concatenate([d.weights for d in laws]),offsets=np.r_[0,np.cumsum([len(d.atoms) for d in laws])])
    save('reproduction/neutral-clock-policy.json',dict(original_clock='08:55 IST',original_id='V17/neutral',cases=len(rows),weekly=265,monthly=217,
        policy='Preserve the08:55 source clock. Any09:10 comparison must explicitly say earlier distribution carried forward unchanged; no fresh native information is implied.',
        different_object='V24 neutral_sign only imposes50% sign on parent conditional magnitudes; it is not the same symmetric historical neutral distribution.'))
    path=pd.read_csv(OUT/'reproduction/path-endpoint-reference-cases.csv.gz')
    original=pd.read_csv(V24/'path-calibration-cases.csv.gz')
    original=original[original.horizon.eq(21)&original.generator.eq('student_t_gjr_same_anchor')&original.method.eq('v23_shape')].set_index('day')
    reference=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');reference=reference[reference.horizon.eq(21)&reference.model.eq('V21_position')].set_index('day')
    for col in ['issue_ns','source_path_clock_ns','last_mature_ns','n_draws']:
        path[col]=path.day.map(original[col])
    path['reference']=path.day.map(reference.reference)
    path['source_support']=str((V24/'path-support-21.npz').relative_to(ROOT))
    path['actual_source']='Original saved float32 actual path converted to float64; arithmetic close-target rounding difference is explicit.'
    write('reproduction/path-endpoint-reference-cases.csv.gz',path)

def main():
    hashes=custody();checks=[];tables={};books={}
    for cases,law in [('probability-cases.csv.gz','probability-laws.npz'),('benchmark-cases.csv.gz','benchmark-laws.npz'),('multihorizon-calibration-cases.csv.gz','multihorizon-laws.npz'),('falsification-all-cases.csv.gz','falsification-laws.npz')]:
        f=pd.read_csv(V24/cases);b=exact_book(V24/law);checks.append(replay(f,b,cases));tables[cases]=f;books[cases]=b
    selected=[];lawlist=[]
    specs=[(5,'benchmark-cases.csv.gz','V22/exact_v14','V14_direct'),(5,'benchmark-cases.csv.gz','V22/v18_corporate_native','V18_corporate'),(5,'benchmark-cases.csv.gz','V23/residual_worst_environment','V23_direction'),(5,'benchmark-cases.csv.gz','V23/component_location_only','V23_distribution'),(5,'probability-cases.csv.gz','shape_state_position_mean_variance','V24_distribution'),
        (21,'benchmark-cases.csv.gz','V22/exact_v14','V14_direct'),(21,'benchmark-cases.csv.gz','V22/anchor_aggregate_position','V21_position'),(21,'benchmark-cases.csv.gz','V22/parent_mixture_foreign_tail','V22_foreign_tail'),(21,'benchmark-cases.csv.gz','V23/component_historical_shape_only','V23_shape'),(21,'benchmark-cases.csv.gz','V23/parent_with_domestic_sign_mass','V23_sign'),(21,'probability-cases.csv.gz','shape_rolling_median_idr','V24_rolling')]
    for h,name,model,label in specs:
        f=tables[name];b=books[name];a,w,o=b
        for r in f[f.horizon.eq(h)&f.model.eq(model)].sort_values('day').to_dict('records'):
            j=int(r['law']);lo,hi=o[j:j+2];law=Law(a[lo:hi],w[lo:hi]);r.update(source_model=model,source_case_file=str((V24/name).relative_to(ROOT)),source_law_file=str((V24/('probability-laws.npz' if name.startswith('probability') else 'benchmark-laws.npz')).relative_to(ROOT)),source_law=j,comparison_id=label,law=len(lawlist),model=label,kind='direct_endpoint')
            selected.append(r);lawlist.append(law)
    f=pd.DataFrame(selected);write('reproduction/benchmark-cases.csv.gz',f)
    def store(name,laws):
        np.savez_compressed(OUT/name,atoms=np.concatenate([a.atoms for a in laws]),weights=np.concatenate([a.weights for a in laws]),offsets=np.r_[0,np.cumsum([len(a.atoms) for a in laws])])
    store('reproduction/benchmark-laws.npz',lawlist)
    write('reproduction/benchmark-leaderboard.csv',f.groupby(['horizon','model','source_model','clock'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'),p=('p','mean')))
    negative=tables['probability-cases.csv.gz'];negative=negative[negative.model.isin(['parent','calibration_intercept','calibration_slope','conditional_calibration','shape_feature_calibration','constant_past_shape_correction','random_past_shape_correction','persistent_random_correction','delayed_shape_correction','parameter_averaged_probability','uncertainty_frequency_shrink'])]
    write('reproduction/v24-negative-controls.csv',negative.groupby(['horizon','model','cohort'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean')))
    path_cases=pd.read_csv(V24/'path-calibration-cases.csv.gz');chosen=path_cases[path_cases.horizon.eq(21)&path_cases.generator.eq('student_t_gjr_same_anchor')&path_cases.method.eq('v23_shape')].sort_values('day')
    plist=[];prows=[]
    with np.load(V24/'path-support-21.npz',allow_pickle=False) as z:
        support=z['student_t_gjr_same_anchor'];weights=z['student_t_gjr_same_anchor_weights'];days=z['days'];methods=z['methods'].tolist();which=methods.index('v23_shape')
        for r in chosen.to_dict('records'):
            i=int(np.flatnonzero(days==r['day'])[0]);law=Law.build(np.expm1(support[i,:,-1,3].astype(float)),weights[i,which])
            assert abs(law.crps(r['actual_return'])-r['terminal_crps'])<3e-12
            prows.append(dict(horizon=21,day=r['day'],target=r['target'],clock=r['clock'],cohort=r['cohort'],model='V24_path_student_gjr_sign',kind='path_endpoint_separate',law=len(plist),**score(law,r['actual_return'],21)))
            plist.append(law)
    write('reproduction/path-endpoint-reference-cases.csv.gz',pd.DataFrame(prows));store('reproduction/path-endpoint-reference-laws.npz',plist)
    nr=null_refits()
    save('reproduction/receipt.json',dict(recorded_at_utc=now(),custody_records=len(hashes),v24_reports=23,v24_source_files=len(list((ROOT/'research/nifty_forecast_v24').glob('*.py'))),law_replays=checks,
        selected_direct_benchmarks=len(f),separate_path_endpoint_laws=len(plist),separate_path_endpoint_crps=float(chosen.terminal_crps.mean()),null_refits=nr,predecessor_writers_invoked=False))
    extra_references()
    from .prior_forensics import main as audit
    audit()
    print('V25 prior law replay, null refits and historical-mechanism audit completed.',flush=True)

if __name__=='__main__':main()
