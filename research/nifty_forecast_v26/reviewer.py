"""Independent arithmetic, geometry, timing and complete-law checks for V26."""
import copy,gzip,joblib,sqlite3
from .common import *
from .database import make_dataset,endogenous,eligible,GROUPS
from .geometry import describe
from .models import predict,ARMS

def integral_crps(x,w,y):
    order=np.argsort(x,kind='stable');x=x[order];w=w[order]
    grid=np.sort(np.r_[x,y]);cdf=np.r_[0.,np.cumsum(w)][np.searchsorted(x,grid[:-1],side='right')]
    return float(np.diff(grid)@np.square(cdf-(grid[:-1]>=y)))

def observed_labels(prep):
    rows=[];counts={};frame=prep['frame']
    for h,d in prep['datasets'].items():
        ii=np.flatnonzero(np.isfinite(d['paths']).all(axis=(1,2)));g=describe(d['paths'][ii]);counts[h]=len(ii)
        for j,i in enumerate(ii):rows.append(dict(day=d['days'][i],horizon=h,target=d['days'][i+h-1],issue_ns=int(d['issue'][i]),mature_ns=int(d['mature'][i+h-1]),origin_anchor=d['anchor'][i],forecast_training_eligible=bool(d['valid'][i]),**{k:v[j] for k,v in g.items()}))
    table=pd.DataFrame(rows);write('database/all-observed-geometry-labels.csv.gz',table)
    with sqlite3.connect(OUT/'database/path-geometry.sqlite') as con:table.to_sql('all_observed_geometry_labels',con,if_exists='replace',index=False)
    save('database/all-observed-geometry-contract.json',dict(recorded_at_utc=now(),windows=counts,source='Frozen database/preparation.joblib finite official OHLCwindows',source_sha256=sha(OUT/'database/preparation.joblib'),scope='All461weekly/445monthly finite paths havegeometrylabels,includingearly2025 windows with no prior21-sessionanchor. Unavailableanchor remainsmissing; no modeltrainingeligibility orfrozenpreparedinput ischanged.',preparation_training_labels={h:int(d['valid'].sum()) for h,d in prep['datasets'].items()},timing='Fullwindowgeometry remains anoutcome untilits lastsession18:00. No earliercloseorpre2025observation inserted.'))
    assert counts=={5:461,21:445}
    return dict(counts=counts,rows=len(table))

def manual_geometry(path):
    """Single-path loop, separate from production vectorized formulas."""
    closes=[0.]+path[:,3].tolist();daily=np.array([closes[j+1]-closes[j] for j in range(len(path))]);ss=float(sum(v*v for v in daily));absolute=float(sum(abs(v) for v in daily));h=len(daily)
    high=max(float(v) for v in path[:,1]);low=min(float(v) for v in path[:,2]);peak=0.;trough=0.;maxdd=0.;maxrecover=0.;longest=0;run=0;last=0.;changes=0
    for value,r in zip(closes[1:],daily):
        peak=max(peak,value);trough=min(trough,value);maxdd=max(maxdd,peak-value);maxrecover=max(maxrecover,value-trough)
        sign=float(np.sign(r));run=run+1 if sign and sign==last else (1 if sign else 0);longest=max(longest,run)
        if sign*last<0:changes+=1
        last=sign
    return dict(terminal=np.expm1(closes[-1]),rv=np.sqrt(252*ss/h),efficiency=abs(closes[-1])/absolute if absolute else 0.,signed_efficiency=closes[-1]/absolute if absolute else 0.,normalized_range=(high-low)/max(np.sqrt(ss),1e-12),normalized_drawdown=maxdd/max(np.sqrt(ss),1e-12),range=np.exp(high)-np.exp(low),drawdown=1-np.exp(-maxdd),recovery=np.expm1(maxrecover),variance_hhi=sum((r*r/max(ss,1e-24))**2 for r in daily),largest_variance_share=max((r*r/max(ss,1e-24)) for r in daily),longest_run_fraction=longest/h,direction_changes=changes,positive_fraction=sum(r>0 for r in daily)/h,negative_fraction=sum(r<0 for r in daily)/h)

def geometry_checks(prep):
    maxima={};invariance=[]
    homogeneous=['efficiency','signed_efficiency','normalized_range','normalized_drawdown','excursion_imbalance','positive_fraction','negative_fraction','longest_run_fraction','direction_change_fraction','variance_hhi','largest_variance_share','top2_variance_share','downside_variance_share','overnight_variance_share','above_origin_fraction','below_origin_fraction','high_time_fraction','low_time_fraction','recovery_duration_fraction','firstweek_variation_share']
    paths_checked=0
    for h,d in prep['datasets'].items():
        ii=np.flatnonzero(np.isfinite(d['paths']).all(axis=(1,2)))
        for i in ii:
            manual=manual_geometry(d['paths'][i]);actual=describe(d['paths'][i:i+1]);paths_checked+=1
            for name,value in manual.items():maxima[name]=max(maxima.get(name,0.),abs(float(actual[name][0])-value))
        subset=d['paths'][ii[::max(1,len(ii)//31)]];baseline=describe(subset)
        for factor in [.25,.7,2.,4.]:
            scaled=describe(subset*factor)
            for name in homogeneous:
                diff=float(np.max(abs(scaled[name]-baseline[name])));assert diff<2e-10,(h,factor,name,diff)
            invariance.append(dict(horizon=h,paths=len(subset),factor=factor,properties=len(homogeneous),passed=True))
        zero=describe(np.zeros((1,h,4)));assert zero['efficiency'][0]==0 and zero['variance_hhi'][0]==0 and zero['zero_variation'][0]
        assert zero['max_upside_excursion'][0]==0 and zero['max_downside_excursion'][0]==0
    assert max(maxima.values())<2e-12,maxima
    return dict(all_observed_paths_manually_checked=paths_checked,maximum_disagreements=maxima,positive_log_scale_invariance=invariance,zero_denominator_boundary='passed')

def path_causality(prep):
    tests=[];frame=prep['frame'];refs=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz')
    for h,d in prep['datasets'].items():
        table=refs[(refs.horizon==h)&refs.model.eq('V23_direction' if h==5 else 'V23_sign')].sort_values('day')
        for day in table.day.iloc[[0,len(table)//2,len(table)-1]]:
            i=frame.index.get_loc(day);baseline,_=predict(d,i,512)
            poisoned_frame=frame.copy()
            raw=['open','high','low','close','daily_log','overnight_log','regular_log','previous_close','intraday_rv_1','intraday_rv_5']
            for col in raw:
                if col in poisoned_frame:poisoned_frame.iloc[i:,poisoned_frame.columns.get_loc(col)]=.731
            changed=make_dataset(endogenous(poisoned_frame),h)
            future=copy.deepcopy(d);future['x'][i+1:]=999;future['paths'][i-h+1:]=999
            for values in future['geometry'].values():values[i-h+1:]=999
            duplicate=copy.deepcopy(d);duplicate['x']=np.c_[d['x'],d['x'][:,0]]
            for label,value in [('raw_current_future_outcomes',changed),('unmatured_geometry_future_states',future),('exact_duplicate_in_all_joint_features',duplicate)]:
                saved=GROUPS['joint']
                try:
                    if label.startswith('exact_duplicate'):GROUPS['joint']=saved+[duplicate['x'].shape[1]-1]
                    panel,meta=predict(value,i,512)
                finally:GROUPS['joint']=saved
                for name in ARMS:
                    assert np.array_equal(panel[name],baseline[name]),(h,day,label,name)
                    tests.append(dict(horizon=h,day=day,model=name,test=label,path_sha256=hashlib.sha256(panel[name].tobytes()).hexdigest(),passed=True))
    return tests

def maturity(prep):
    count=0
    for h,d in prep['datasets'].items():
        for i in np.flatnonzero(d['valid']):
            tr=eligible(d,i)
            if not len(tr):continue
            assert np.max(tr+h-1)<i and (d['mature'][tr+h-1]<d['snapshot'][i]).all()
            count+=1
        f=prep['frame'];r=f.daily_log.to_numpy()
        for i in np.flatnonzero(d['valid']):
            np.testing.assert_allclose(d['anchor'][i],np.sqrt(252*np.mean(r[i-h:i]**2)),rtol=0,atol=1e-13)
            np.testing.assert_allclose(d['x'][i,2],r[i-5:i].sum(),rtol=0,atol=1e-13)
            np.testing.assert_allclose(d['x'][i,3],r[i-21:i].sum(),rtol=0,atol=1e-13)
    return dict(chronological_origin_pools=count,training_eligibility='alltargetends strictlybeforeorigin;18:00maturity before08:55snapshot',prior_rms_and_momentum='independentlychecked from ownpastdaily tape')

def books(require_primary=True):
    pairs=[('primary/cases.csv.gz','primary/laws.npz'),('stack/cases.csv.gz','stack/laws.npz'),('scheduled/endpoint-cases.csv.gz','scheduled/endpoint-laws.npz'),('uncertainty/cases.csv.gz','uncertainty/endpoint-laws.npz'),('uncertainty/numerical-cases.csv.gz','uncertainty/numerical-endpoint-laws.npz'),('ablations/cases.csv.gz','ablations/endpoint-laws.npz')]
    results=[]
    for cases,book in pairs:
        if not (OUT/cases).exists():
            if require_primary and cases.startswith(('primary/','stack/','scheduled/')):raise FileNotFoundError(cases)
            continue
        f=pd.read_csv(OUT/cases)
        with np.load(OUT/book) as z:a,w,o=[z[k] for k in ['atoms','weights','offsets']]
        assert len(o)==len(f)+1 and o[0]==0 and o[-1]==len(a)==len(w)
        assert np.isfinite(a).all() and np.isfinite(w).all() and (w>=0).all()
        errors=dict(mass=0.,p=0.,mean=0.,brier=0.,crps=0.)
        for row in f.itertuples():
            low,high=o[int(row.law):int(row.law)+2];x=a[low:high];v=w[low:high];y=float(row.actual);p=float(v[x>0].sum())
            assert (np.diff(x)>=0).all()
            delta=dict(mass=v.sum()-1,p=p-row.p,mean=float(x@v)-row.mean,brier=(p-(y>0))**2-row.brier,crps=integral_crps(x,v,y)-row.crps)
            for k,val in delta.items():errors[k]=max(errors[k],abs(float(val)))
        assert max(errors.values())<5e-12,(cases,errors)
        results.append(dict(cases=cases,laws=len(f),atoms=len(a),independent_cdf_errors=errors))
        print('Independentlawreview:',cases,len(f),flush=True)
    return results

def joint_replays(prep):
    from .falsification import path_metrics
    from research.nifty_forecast_v25.generate import simulate
    q=pd.read_csv(OUT/'primary/cases.csv.gz');risk=pd.read_csv(OUT/'primary/path-cases.csv.gz').set_index(['day','horizon','model'])
    parents=pd.read_csv(OUT/'reproduction/endpoint-cases.csv.gz');parents=parents[((parents.horizon==5)&parents.model.eq('V23_direction'))|((parents.horizon==21)&parents.model.eq('V23_sign'))].set_index(['day','horizon'])
    old=joblib.load(V25/'models/preparation.joblib')['states'];frame=prep['frame'];errors={};replays=[]
    for h,d in prep['datasets'].items():
        dates=sorted(q.loc[q.horizon.eq(h),'day'].unique())
        for day in [dates[0],dates[len(dates)//2],dates[-1]]:
            i=frame.index.get_loc(day);paths,meta=predict(d,i,1024);zero,_=simulate(old[i],frame,i,'zero_gjr_student',1024);paths['zero_gjr_control']=zero[:,:h]
            w={k:np.full(len(v),1/len(v)) for k,v in paths.items()};p=float(parents.loc[(day,h),'p'])
            paths['direct_sign_joint']=paths['geometry_tilt'];z=paths['direct_sign_joint'][:,-1,3];base=w['geometry_tilt'];positive=z>0;negative=z<0;zero=z==0;zp=float(base[zero].sum());pos=float(base[positive].sum());neg=float(base[negative].sum())
            ww=base.copy()
            if p<=1-zp+1e-12 and (p<=0 or pos>0) and (1-zp-p<=0 or neg>0):ww[positive]*=p/max(pos,1e-30);ww[negative]*=(1-zp-p)/max(neg,1e-30)
            w['direct_sign_joint']=ww
            paths['conservative_path_mixture']=np.concatenate([paths['zero_gjr_control'],paths['geometry_tilt']]);w['conservative_path_mixture']=np.r_[np.full(1024,.75/1024),np.full(1024,.25/1024)]
            actual=manual_geometry(d['paths'][i])
            for name,path in paths.items():
                values=path_metrics(path);row=risk.loc[day,h,name];weights=w[name]
                for k in ['range','rv','drawdown','normalized_range','efficiency','variance_hhi']:
                    x=values[k];truth=actual[k];calc=integral_crps(x,weights,truth);errors[k+'_crps']=max(errors.get(k+'_crps',0.),abs(calc-row[k+'_crps']))
                    errors[k+'_mean']=max(errors.get(k+'_mean',0.),abs(float(x@weights)-row[k+'_mean']))
                prob=float(weights@(values['rv']>1.25*d['anchor'][i]));truth=actual['rv']>1.25*d['anchor'][i]
                errors['expansion_brier']=max(errors.get('expansion_brier',0.),abs((prob-truth)**2-row['expand25_brier']))
                assert np.isfinite(path).all() and (path[:,:,1]>=np.maximum(path[:,:,0],path[:,:,3])).all() and (path[:,:,2]<=np.minimum(path[:,:,0],path[:,:,3])).all()
                if name in meta['recipes']:assert hashlib.sha256(path.tobytes()).hexdigest()==meta['recipes'][name]['path_sha256']
                replays.append(dict(day=day,horizon=h,model=name,full_support_sha256=hashlib.sha256(path.tobytes()).hexdigest(),passed=True))
    assert max(errors.values())<2e-12,errors
    return dict(complete_joint_supports=len(replays),weighted_scalar_risk_maximum_errors=errors,replays=replays)

def null_book_checks():
    if not (OUT/'falsification/receipt.json').exists():raise FileNotFoundError('Completed H10 receipt required')
    error={};laws=0;projections=0;selectors=0
    for rep in range(40):
        cases=pd.read_csv(OUT/f'falsification/worlds/cases-{rep:02}.csv.gz',float_precision='round_trip');frame=pd.read_csv(OUT/f'falsification/worlds/frame-{rep:02}.csv.gz',float_precision='round_trip').set_index('day')
        with np.load(OUT/f'falsification/worlds/laws-{rep:02}.npz') as z:
            models=z['models'].tolist();days=z['days'].tolist();actual={k:[] for k in ['terminal','range','normalized_range','efficiency','rv','drawdown','variance_hhi']}
            for day in days:
                i=frame.index.get_loc(day);path=np.log(frame[['open','high','low','close']].iloc[i:i+21].to_numpy()/frame.previous_close.iloc[i]);g=manual_geometry(path)
                for k in actual:actual[k].append(g[k])
            for field,y in actual.items():
                x=np.sort(z[field],axis=-1);n=x.shape[-1];y=np.asarray(y)[None,:,None];left=x[:,:,:-1];right=x[:,:,1:];width=right-left;below=np.clip(y-left,0,width);above=width-below;cdf=np.arange(1,n)/n
                value=np.sum(below*cdf**2+above*(1-cdf)**2,axis=-1)+np.maximum(x[:,:,0]-y[:,:,0],0)+np.maximum(y[:,:,0]-x[:,:,-1],0)
                metric='crps' if field=='terminal' else field+'_crps';archived=cases[cases.model.isin(models)].pivot(index='day',columns='model',values=metric).reindex(index=days,columns=models).to_numpy().T
                error[metric]=max(error.get(metric,0.),float(np.max(abs(value-archived))));projections+=value.size
            p=(z['terminal']>0).mean(axis=-1);yes=np.asarray(actual['terminal'])>0;bs=np.square(p-yes[None,:])
            archived=cases[cases.model.isin(models)].pivot(index='day',columns='model',values='brier').reindex(index=days,columns=models).to_numpy().T
            error['brier']=max(error.get('brier',0.),float(np.max(abs(bs-archived))));laws+=p.size
            for row in cases[cases.model.eq('causal_range_selector')].itertuples():
                chosen=cases[cases.day.eq(row.day)&cases.model.eq(row.selected_model)].iloc[0]
                for metric in ['brier','crps','range_crps','normalized_range_crps','efficiency_crps']:assert abs(getattr(row,metric)-chosen[metric])<1e-14
                if np.isfinite(row.last_selection_mature_ns):assert row.last_selection_mature_ns<pd.Timestamp(row.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
                selectors+=1
    assert max(error.values())<2e-11,error
    return dict(worlds=40,distinct_complete_path_laws=laws,scalar_crps_projections=projections,causal_selector_laws_checked=selectors,maximum_disagreements=error,method='Independent step-CDF integral,vectorizedall512atomlaws,actualgeometryreconstructedfromsavedworldOHLCwithround-tripfloatparsing.')

def main(stable_only=False):
    prep=joblib.load(OUT/'database/preparation.joblib');source_files=['common.py','geometry.py','database.py','models.py','reviewer.py']
    hashes={(SRC/p).relative_to(ROOT).as_posix():sha(SRC/p) for p in source_files}
    result=dict(recorded_at_utc=now(),status='stable_geometry_review' if stable_only else 'complete_statistical_lane_review',observed_labels=observed_labels(prep),geometry=geometry_checks(prep),maturity=maturity(prep),full_path_future_copy_tests=path_causality(prep))
    result['books']=books(not stable_only)
    if not stable_only:
        result['complete_joint_replays']=joint_replays(prep)
        result['all_null_law_checks']=null_book_checks()
    result['complete_laws_reviewed']=sum(r['laws'] for r in result['books']);result['atoms_reviewed']=sum(r['atoms'] for r in result['books']);result['source_hashes']=hashes
    for path,digest in hashes.items():assert sha(ROOT/path)==digest,path
    for p in ['falsification/receipt.json','scheduled/verification.json']:
        if (OUT/p).exists():result[p]=read(p)
    save('validation/independent-core-review.json' if stable_only else 'validation/independent-review.json',result)
    print('Independentgeometry/copy/maturity/complete-lawreviewpassed.',flush=True)

if __name__=='__main__':
    import sys
    main('--stable-only' in sys.argv)
