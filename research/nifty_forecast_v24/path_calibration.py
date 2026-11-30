"""Reweight complete saved OHLC paths; preserve the native endpoint information clock."""
from .common import *
from .laws import Law,score,sign_projection,store
from .calibration import logistic_fit,logistic_predict
from research.nifty_forecast_v23.paths import Donors,scale_paths,synth,profile
from research.nifty_forecast_v16.paths import logs_to_path

GENERATORS=['india_independent_days','constant_vol_diffusion','student_t_gjr_same_anchor']
METHODS=['unchanged','intercept','v23_shape','half_v23_shape']
N=1024

def weights_for_sign(path,p):
    base=Law.build(np.expm1(path[:,-1,3]))
    positive=path[:,-1,3]>0;negative=path[:,-1,3]<0;zero=~(positive|negative)
    q=positive.mean();z=zero.mean();pn=1-z-p
    if p<0 or pn<0 or (q==0 and p>0) or (negative.sum()==0 and pn>0):
        return np.full(len(path),1/len(path)),'infeasible support; unchanged fallback'
    w=np.zeros(len(path));w[zero]=1/len(path)
    if positive.any():w[positive]=p/positive.sum()
    if negative.any():w[negative]=pn/negative.sum()
    assert abs(w.sum()-1)<2e-12
    return w,'exact sign-mass projection on complete OHLC sequences'

def first_passage(p,level,side):
    hit=p[:,:,1]>=np.log1p(level) if side=='up' else p[:,:,2]<=np.log1p(-level)
    return np.where(hit.any(axis=1),hit.argmax(axis=1)+1,p.shape[1]+1)

def evaluate(path,w,actual,threshold,h):
    v=profile(path)
    out={}
    for key in ['terminal','rv','range','drawdown','path_high','path_low']:
        law=Law.build(v[key],w);y=actual[key];lo,hi=law.quantiles([.1,.9]);mean=law.moments()[0]
        out.update({key+'_crps':law.crps(y),key+'_mae':abs(mean-y),key+'_mean':mean,
            key+'_coverage80':float(lo<=y<=hi),key+'_width80':hi-lo})
    p=float(w@(v['terminal']>0));out.update(p=p,brier=(p-(actual['terminal']>0))**2)
    for name,key,cut,side in [('expansion','rv',1.25*threshold,1),('contraction','rv',.8*threshold,-1),
        ('range_tail','range',.04 if h==5 else .08,1),('downside_tail','terminal',-.02 if h==5 else -.05,-1),
        ('upside_tail','terminal',.02 if h==5 else .05,1)]:
        p=float(w@(side*(v[key]-cut)>0));y=bool(side*(actual[key]-cut)>0)
        out[name+'_probability']=p;out[name+'_brier']=(p-y)**2
    rat=actual['rv']**2/max(1e-8,out['rv_mean']**2)
    out['variance_qlike']=rat-np.log(rat)-1
    return out

def main():
    register()
    if (OUT/'path-calibration-cases.csv.gz').exists():raise RuntimeError('Saved path study preserved')
    feature=pd.read_csv(V22/'international-feature-panel.csv.gz')
    raw=np.load(V22/'local-observed-paths.npz')
    anchors=pd.read_csv(V22/'india-protected-point-risk-cases.csv.gz')
    cal=pd.read_csv(OUT/'probability-cases.csv.gz')
    rows=[];receipts=[];multi=[];quantization=0.
    for h in HORIZONS:
        donor=Donors(h,feature,raw)
        target=donor.x[donor.x.cohort.notna()].sort_values('day')
        anchor=anchors[anchors.horizon.eq(h)&anchors.model.eq('offshore_plus_domestic' if h==5 else 'GJR')].set_index('day')
        c=cal[cal.horizon.eq(h)].pivot(index='day',columns='model',values='p')
        threshold=pd.read_csv(ROOT/f'artifacts/nifty_forecast_v14/2026-11-25/run-001/targets-{h}.csv',index_col=0)
        support={name:[] for name in GENERATORS};weight_books={name:[] for name in GENERATORS}
        index=[]
        for k,t in enumerate(target.itertuples(index=False)):
            i=int(t.row);day=t.day;cut=int(t.issue_ns)
            eligible=np.flatnonzero(donor.good&(donor.mature<cut)&(donor.issue>=cut-365*86400000000000)&(donor.market=='india'))
            assert len(eligible)>=30
            a=anchor.loc[day];risk=float(a.pred_vol)
            trailing=float(threshold.loc[a.origin,'trailing_at_origin'])
            rng=np.random.default_rng(SEED+883*h+i)
            daily=donor.p[eligible,0,:].astype(float)/donor.sigma[eligible,None]
            independent=daily[rng.integers(len(daily),size=(N,h))]
            shock=rng.normal(size=(N,h));gap=rng.normal(size=(N,h));bridge=rng.normal(size=(N,h,16))
            candidates={'india_independent_days':scale_paths(logs_to_path(independent),risk),
                'constant_vol_diffusion':synth(h,risk,shock,gap,bridge),
                'student_t_gjr_same_anchor':synth(h,risk,shock,gap,bridge,True)}
            actual_path=donor.p[i:i+1].astype(float)
            actual={key:float(value[0]) for key,value in profile(actual_path).items()}
            native_issue=pd.Timestamp(day+' 09:10',tz='Asia/Kolkata').tz_convert('UTC').value
            for name,path in candidates.items():
                saved=path.astype(np.float32)
                quantization=max(quantization,float(abs(path-saved).max()))
                path=saved.astype(float)
                assert np.all(path[:,:,1]>=np.maximum(path[:,:,0],path[:,:,3])-1e-8)
                assert np.all(path[:,:,2]<=np.minimum(path[:,:,0],path[:,:,3])+1e-8)
                rawp=float(np.mean(path[:,-1,3]>0))
                desired=[rawp,float(c.loc[day,'calibration_intercept']),float(c.loc[day,'v23_shape']),.5*rawp+.5*float(c.loc[day,'v23_shape'])]
                weights=[]
                for method,p in zip(METHODS,desired):
                    w,status=weights_for_sign(path,p)
                    stats=evaluate(path,w,actual,trailing,h)
                    level=.015 if h==5 else .04
                    for side in ['up','down']:
                        first=first_passage(path,level,side)
                        observed=int(first_passage(actual_path,level,side)[0])
                        event=first<=h;prob=float(w@event)
                        cumulative=np.array([float(w@(first<=j)) for j in range(1,h+1)])
                        stats[side+'_touch_brier']=(prob-(observed<=h))**2
                        stats[side+'_first_passage_crps']=Law.build(first,w).crps(observed)
                        stats[side+'_passage_by_session_brier']=float(np.mean((cumulative-(np.arange(1,h+1)>=observed))**2))
                    rows.append(dict(horizon=h,day=day,target=t.target_day,cohort=t.cohort,clock='native_0910',
                        generator=name,method=method,n_draws=N,anchor=risk,actual_return=actual['terminal'],actual_rv=actual['rv'],
                        desired_probability=p,weight_status=status,issue_ns=native_issue,source_path_clock_ns=cut,
                        last_mature_ns=int(donor.mature[eligible].max()),**stats))
                    weights.append(w)
                support[name].append(saved);weight_books[name].append(np.stack(weights))
            index.append(dict(day=day,origin=a.origin,target=t.target_day,cohort=t.cohort,source_row=i,issue_ns=native_issue,
                anchor=risk,actual_return=actual['terminal'],actual_rv=actual['rv']))
            receipts.append(dict(horizon=h,day=day,seed=SEED+883*h+i,donor_rows=eligible.tolist(),last_mature_ns=int(donor.mature[eligible].max()),
                donor_cutoff_ns=cut,endpoint_cutoff_ns=native_issue,source='V22 local observed paths; 365 calendar days; no pre-2025 rows',bridge_steps=16,draws=N))
            if (k+1)%100==0:print('Weighted full path laws:',h,k+1,'origins',flush=True)
        np.savez_compressed(OUT/f'path-support-{h}.npz',generators=np.array(GENERATORS),methods=np.array(METHODS),
            days=target.day.to_numpy(dtype='U10'),**{name:np.stack(support[name]) for name in GENERATORS},
            **{name+'_weights':np.stack(weight_books[name]) for name in GENERATORS})
        write(f'path-index-{h}.csv',pd.DataFrame(index))
        print('Saved complete OHLC supports and weights for',h,'sessions.',flush=True)
    write('path-calibration-cases.csv.gz',pd.DataFrame(rows))
    save('path-generation-receipts.json',dict(captured_at=now(),recipes=receipts,maximum_float32_quantization_error=quantization,
        scoring='All new scores use the saved float32 paths converted to float64; no hidden unrounded support.',
        clock='Unchanged 08:55 path inputs carried forward to 09:10 for all new matched comparisons. Native probability corrections are not portrayed as available at 08:55.',
        ordering='First-passage records resolve crossing by session. Intrabar high/low ordering is not inferred.'))
    multihorizon()

def multihorizon():
    import gzip
    horizons=[1,3,5,10,15,21]
    index=pd.read_csv(OUT/'path-index-21.csv')
    features=pd.read_csv(V22/'international-feature-panel.csv.gz')
    local=features[features.code.eq('india')].sort_values('day')
    days=local.day.to_numpy();position={d:i for i,d in enumerate(days)}
    with np.load(V22/'local-observed-paths.npz') as z:
        actual=z['path_21'][index.source_row.to_numpy()].astype(float)
    with np.load(OUT/'path-support-21.npz') as z:
        simulated=z['student_t_gjr_same_anchor'].astype(float)
    p=np.array([np.mean(simulated[:, :,h-1,3]>0,axis=1) for h in horizons]).T
    y=np.column_stack([np.expm1(actual[:,h-1,3]) for h in horizons])
    ends=np.array([[days[position[d]+h-1] for h in horizons] for d in index.day])
    rows=[];weights=[];fit=[];lawbook=[];complete_states=[]
    for i,row in enumerate(index.itertuples(index=False)):
        available=(ends<row.day)&(np.arange(len(index))[:,None]<i)
        r,c=np.where(available)
        if len(r):
            keep=r>=max(0,i-126);r,c=r[keep],c[keep]
        shared=horizon_model=None
        if len(np.unique(r))>=30:
            mass=1/np.bincount(r,minlength=len(index))[r]
            shared=logistic_fit(p[r,c],y[r,c]>0,'intercept',w=mass)
            horizon_model=logistic_fit(p[r,c],y[r,c]>0,'intercept',x=np.log(np.asarray(horizons)[c])[:,None],w=mass)
            complete_states.append(dict(day=row.day,model='shared_intercept',training_origin_indices=r.tolist(),training_horizon_indices=c.tolist(),training_mass=mass.tolist(),parameters=shared))
            complete_states.append(dict(day=row.day,model='regularized_horizon',training_origin_indices=r.tolist(),training_horizon_indices=c.tolist(),training_mass=mass.tolist(),parameters=horizon_model))
        for j,h in enumerate(horizons):
            tr=np.flatnonzero(available[:,j])[-126:]
            independent=logistic_fit(p[tr,j],y[tr,j]>0,'intercept') if len(tr)>=30 else None
            if independent is not None:complete_states.append(dict(day=row.day,horizon=h,model='independent_horizon',training_origin_indices=tr.tolist(),parameters=independent))
            predictions={'unchanged':p[i,j],
                'independent_horizon':logistic_predict(independent,p[i,j]) if independent else p[i,j],
                'shared_intercept':logistic_predict(shared,p[i,j]) if shared else p[i,j],
                'regularized_horizon':logistic_predict(horizon_model,p[i,j],np.array([np.log(h)])) if horizon_model else p[i,j]}
            base=Law.build(np.expm1(simulated[i,:,h-1,3]))
            for name,prob in predictions.items():
                law,status=sign_projection(base,float(prob))
                rows.append(dict(day=row.day,horizon=h,target=ends[i,j],cohort=row.cohort,model=name,clock='native_0910',
                    source_panel='217 original monthly origins; secondary marginal comparison',fit_n=len(tr),joint_claim=False,law=len(lawbook),**score(law,y[i,j],h)))
                lawbook.append(law)
            fit.append(dict(day=row.day,horizon=h,distinct_training_dates=len(np.unique(r)),independent_labels=len(tr),
                latest_mature=str(max(ends[tr,j])) if len(tr) else None,same_date_mass='Each training date has unit weight shared over its mature horizons'))
    write('multihorizon-calibration-cases.csv.gz',pd.DataFrame(rows))
    write('multihorizon-fit-receipts.csv',pd.DataFrame(fit))
    store('multihorizon-laws.npz',lawbook)
    with gzip.open(OUT/'multihorizon-complete-fitted-states.json.gz','wt',encoding='utf-8') as output:
        json.dump(complete_states,output,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v))
    print('Completed six-horizon independent and shared calibration on the same 217-origin path panel.',flush=True)

if __name__=='__main__':
    main()
