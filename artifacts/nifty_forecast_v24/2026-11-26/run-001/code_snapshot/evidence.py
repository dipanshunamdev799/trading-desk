"""Matched scores, calibration forensics and dependence-aware uncertainty.

Every statistic here describes repeatedly exposed history. Bootstrap intervals
are conditional sensitivity summaries, not a new independent validation sample.
"""
from scipy.special import expit,logit
from scipy.optimize import minimize
from scipy.stats import spearmanr
from .common import *
from .calibration import auc
from .laws import load,piece
from .experiment import descriptive

LOSSES=['brier','crps','log_loss','mae','interval80','tail_down_brier','tail_up_brier','quantile_low_loss','quantile_high_loss','magnitude_mae']

def scopes(g):
    yield 'combined',g
    for k in ['early','later']:yield k,g[g.cohort.eq(k)]
    if 'active' in g:yield 'active',g[g.active.fillna(False).astype(bool)]

def disjoint(g):
    ids=[];last=''
    for r in g.sort_values('day').itertuples():
        if r.day>last:ids.append(r.Index);last=r.target
    return g.loc[ids]

def diagnostics(g):
    p=g.p.to_numpy();y=g.actual.gt(0).to_numpy();pred=p>=.5
    bacc=np.mean([(pred[y==v]==v).mean() for v in [False,True] if (y==v).any()])
    # Explicit full-sample diagnostic, never used to form any forecast.
    x=np.c_[np.ones(len(p)),logit(np.clip(p,EPS,1-EPS))]
    def fn(b):
        q=expit(x@b);loss=np.mean(np.logaddexp(0,x@b)-y*(x@b))+.0001*np.sum(b*b)
        grad=x.T@(q-y)/len(y)+.0002*b
        return loss,grad
    fit=minimize(fn,np.array([0.,1.]),jac=True,method='BFGS')
    return dict(n=len(g),disjoint_n=len(disjoint(g)),accuracy=float(np.mean(pred==y)),balanced_accuracy=float(bacc),
        auc=auc(p,y),positive_rate=float(y.mean()),probability=float(p.mean()),probability_bias=float(p.mean()-y.mean()),
        probability_sd=float(p.std()),diagnostic_intercept=float(fit.x[0]),diagnostic_slope=float(fit.x[1]),
        **{k:float(g[k].mean()) for k in LOSSES if k in g},rmse=float(np.sqrt(g.squared_error.mean())),
        mean_return=float(g['mean'].mean()),median_return=float(g['median'].mean()),coverage80=float(g.cover80.mean()),
        width80=float(g.width80.mean()),pit_mean=float(g.pit.mean()),lower_miss=float(g.miss_low80.mean()),upper_miss=float(g.miss_high80.mean()))

def block_intervals(matrix,block,seed):
    """Circular shared block resampling and centered standardized max interval."""
    a=np.asarray(matrix,float);n,m=a.shape;rng=np.random.default_rng(seed)
    ix=(rng.integers(n,size=(999,int(np.ceil(n/block)),1))+np.arange(block)[None,None,:])%n
    ix=ix.reshape(999,-1)[:,:n]
    center=np.nanmean(a,axis=0)
    boots=np.nanmean(a[ix],axis=1)
    se=boots.std(axis=0,ddof=1);safe=np.maximum(se,1e-14)
    critical=float(np.quantile(np.max(np.abs((boots-center)/safe),axis=1),.95))
    return pd.DataFrame(dict(gain=center,paired_lower=np.quantile(boots,.025,axis=0),paired_upper=np.quantile(boots,.975,axis=0),
        simultaneous_lower=center-critical*se,simultaneous_upper=center+critical*se,bootstrap_se=se,
        family_size=m,critical=critical,block=block,replicates=999,n=n))

def reliability(g,bins):
    p=g.p.to_numpy();y=g.actual.gt(0).to_numpy(float);base=float(y.mean())
    ids=np.minimum((p*bins).astype(int),bins-1)
    rel=res=within=0.;rows=[]
    for b in np.unique(ids):
        keep=ids==b;a=p[keep];v=y[keep];share=len(a)/len(p)
        rel+=share*(a.mean()-v.mean())**2;res+=share*(v.mean()-base)**2
        within+=share*(np.var(a)-2*np.mean((a-a.mean())*(v-v.mean())))
        rows.append(dict(bin=int(b),n=len(a),predicted=float(a.mean()),observed=float(v.mean())))
    uncertainty=base*(1-base);bs=float(np.mean((p-y)**2))
    assert abs(bs-(rel-res+uncertainty+within))<1e-12
    return dict(bins=bins,brier=bs,reliability=rel,resolution=res,uncertainty=uncertainty,within_bin_remainder=within),rows

def endpoint():
    new=pd.read_csv(OUT/'probability-cases.csv.gz');bench=pd.read_csv(OUT/'benchmark-cases.csv.gz')
    bench['active']=True;bench['fit_n']=np.nan
    all_=pd.concat([new,bench],ignore_index=True)
    summaries=[];decomp=[];reliable=[];cis=[];stability=[];rank=[];attribution=[]
    local=pd.read_csv(V22/'international-feature-panel.csv.gz');local=local[local.code.eq('india')].sort_values('day')
    pos={d:i for i,d in enumerate(local.day)}
    for (h,model),g in all_.groupby(['horizon','model'],sort=False):
        g=g.sort_values('day')
        for scope,t in scopes(g):
            if not len(t):continue
            summaries.append(dict(horizon=h,model=model,scope=scope,clock='native_0910',coverage=len(t)/len(g),**diagnostics(t)))
            if scope=='combined':
                s=disjoint(t)
                summaries.append(dict(horizon=h,model=model,scope='original_disjoint',clock='native_0910',coverage=len(s)/len(g),**diagnostics(s)))
            for bins in [5,10]:
                d,rows=reliability(t,bins)
                decomp.append(dict(horizon=h,model=model,scope=scope,**d))
                reliable.extend(dict(horizon=h,model=model,scope=scope,bins=bins,**r) for r in rows)
    for h in HORIZONS:
        g=all_[all_.horizon.eq(h)];n=new[new.horizon.eq(h)]
        days=sorted(n.day.unique());names=list(n.model.unique())
        refs=['parent','calibration_intercept','v23_shape','v23_sign_mass','V23/residual_worst_environment']
        for metric in LOSSES:
            mat=g.pivot(index='day',columns='model',values=metric).reindex(days)
            for ref in refs:
                candidates=[k for k in names if k!=ref]
                d=mat[ref].to_numpy()[:,None]-mat[candidates].to_numpy()
                for block in [21,42]:
                    result=block_intervals(d,block,SEED+h+block)
                    result['model']=candidates;result['reference']=ref;result['metric']=metric;result['horizon']=h;result['scope']='combined'
                    cis.append(result)
                if metric not in ['brier','crps']:continue
                for j,model in enumerate(candidates):
                    delta=d[:,j];months=np.array(days,dtype='U10').astype('U7')
                    for month in sorted(set(months)):
                        keep=months!=month
                        stability.append(dict(horizon=h,model=model,reference=ref,metric=metric,test='exclude_evaluation_month',omitted=month,n=int(keep.sum()),gain=float(delta[keep].mean())))
                    for phase in range(h):
                        keep=np.array([pos[d]%h==phase for d in days])
                        stability.append(dict(horizon=h,model=model,reference=ref,metric=metric,test='fixed_observed_session_phase',omitted=str(phase),n=int(keep.sum()),gain=float(delta[keep].mean())))
                    for length in sorted(set([h,21,42])):
                        contributions=np.convolve(delta,np.ones(length),mode='valid');start=int(np.argmax(contributions))
                        keep=np.ones(len(delta),bool);keep[start:start+length]=False
                        stability.append(dict(horizon=h,model=model,reference=ref,metric=metric,test='remove_most_favorable_contiguous_block',omitted=days[start]+':'+days[start+length-1],n=int(keep.sum()),gain=float(delta[keep].mean())))
        primary=n.pivot(index='day',columns='model',values='p').reindex(days)
        parent=n[n.model.eq('parent')].set_index('day').reindex(days)
        y=parent.actual.gt(0).to_numpy(float);p=primary.parent.to_numpy()
        for name in names:
            v=primary[name].to_numpy();d=v-p;e=p-y;average=-2*e.mean()*d.mean()-d.mean()**2
            specific=-2*np.mean((e-e.mean())*(d-d.mean()))-np.var(d)
            attribution.append(dict(horizon=h,model=name,n=len(p),gain=float(np.mean((p-y)**2-(v-y)**2)),average_probability_gain=float(average),date_specific_gain=float(specific),correction_sd=float(d.std()),rank_correlation_with_parent=float(spearmanr(p,v).statistic) if v.std()>1e-10 else None))
        for scope,t in scopes(n):
            if scope=='active':continue
            s=t.groupby('model')[LOSSES].mean()
            for metric in ['brier','crps','log_loss','mae']:
                rank.extend(dict(horizon=h,scope=scope,metric=metric,model=k,rank=int(r),loss=float(s.at[k,metric])) for k,r in s[metric].rank(method='min').items())
    write('complete-model-comparison.csv',pd.DataFrame(summaries))
    write('paired-family-intervals.csv.gz',pd.concat(cis,ignore_index=True))
    write('evaluation-stability.csv.gz',pd.DataFrame(stability))
    write('brier-reliability-resolution.csv',pd.DataFrame(decomp));write('reliability-bins.csv.gz',pd.DataFrame(reliable))
    write('probability-correction-attribution.csv',pd.DataFrame(attribution));write('new-model-ranks.csv',pd.DataFrame(rank))
    print('Matched endpoint comparisons, full family intervals and calibration decomposition saved.',flush=True)

def tail_mean(law,alpha,lower=True):
    a,w=law.atoms,law.weights
    if not lower:a,w=a[::-1],w[::-1]
    before=np.r_[0,np.cumsum(w)[:-1]];used=np.clip(alpha-before,0,w)
    return float(used@a/alpha)

def geometry():
    rows=[];associations=[]
    for name,archive in [('probability-cases.csv.gz','probability-laws.npz'),('benchmark-cases.csv.gz','benchmark-laws.npz')]:
        f=pd.read_csv(OUT/name);book=load(archive)
        for r in f.itertuples(index=False):
            law=piece(book,int(r.law));d=descriptive(law)
            row=dict(horizon=r.horizon,model=r.model,day=r.day,cohort=r.cohort,p=law.positive(),actual=r.actual,arithmetic_mean=law.moments()[0],arithmetic_variance=law.moments()[1],
                expected_shortfall10=tail_mean(law,.1),expected_upper10=tail_mean(law,.1,False),**d)
            row['semivariance_ratio']=d['downside_semivariance']/max(d['upside_semivariance'],1e-14)
            row['sign_magnitude_mean_check']=d['positive_mass']*d['conditional_positive']+d['negative_mass']*d['conditional_negative']
            assert abs(row['sign_magnitude_mean_check']-row['arithmetic_mean'])<2e-10
            rows.append(row)
    frame=pd.DataFrame(rows);write('complete-law-shape-forensics.csv.gz',frame)
    for (h,m),g in frame.groupby(['horizon','model']):
        for scope,t in scopes(g):
            for field in ['mean_log','median_log','arithmetic_mean','arithmetic_variance','skewness_log','interdecile_log','conditional_positive','conditional_negative','expected_shortfall10','semivariance_ratio']:
                v=t[field].to_numpy();ok=np.isfinite(v)
                associations.append(dict(horizon=h,model=m,scope=scope,field=field,mean=float(np.nanmean(v)),
                    rank_with_probability=float(spearmanr(v[ok],t.p.to_numpy()[ok]).statistic) if v[ok].std()>1e-10 and t.p.std()>1e-10 else None,
                    rank_with_outcome=float(spearmanr(v[ok],t.actual.gt(0).to_numpy()[ok]).statistic) if v[ok].std()>1e-10 else None))
    write('law-geometry-associations.csv.gz',pd.DataFrame(associations))
    print('Full-law tails and sign/magnitude identities checked.',flush=True)

def paths_and_horizons():
    f=pd.read_csv(OUT/'path-calibration-cases.csv.gz');f['model']=f.generator+'/'+f.method
    losses=['brier','terminal_crps','rv_mae','rv_crps','variance_qlike','range_crps','drawdown_crps','path_high_crps','path_low_crps',
        'expansion_brier','contraction_brier','range_tail_brier','downside_tail_brier','upside_tail_brier','up_touch_brier','down_touch_brier',
        'up_first_passage_crps','down_first_passage_crps','up_passage_by_session_brier','down_passage_by_session_brier']
    cover=[k for k in f if k.endswith(('coverage80','width80'))]
    summaries=[];bounds=[]
    for (h,m),g in f.groupby(['horizon','model']):
        for scope,t in scopes(g):summaries.append(dict(horizon=h,model=m,scope=scope,n=len(t),clock='native_0910',**{k:float(t[k].mean()) for k in losses+cover}))
    for h,g in f.groupby('horizon'):
        for metric in losses:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index()
            for gen in f.generator.unique():
                ref=gen+'/unchanged';names=[n for n in mat if n!=ref]
                for b in [21,42]:
                    z=block_intervals(mat[ref].to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+313+h+b)
                    z['model']=names;z['reference']=ref;z['horizon']=h;z['metric']=metric;bounds.append(z)
    write('path-model-comparison.csv',pd.DataFrame(summaries));write('path-paired-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    m=pd.read_csv(OUT/'multihorizon-calibration-cases.csv.gz');summary=[];ci=[]
    for (h,n),g in m.groupby(['horizon','model']):
        for scope,t in scopes(g):summary.append(dict(horizon=h,model=n,scope=scope,secondary=True,**diagnostics(t)))
    for h,g in m.groupby('horizon'):
        for metric in ['brier','crps','log_loss']:
            a=g.pivot(index='day',columns='model',values=metric).sort_index();names=[n for n in a if n!='unchanged']
            for b in [21,42]:
                q=block_intervals(a.unchanged.to_numpy()[:,None]-a[names].to_numpy(),b,SEED+314+h+b)
                q['model']=names;q['horizon']=h;q['metric']=metric;ci.append(q)
    write('multihorizon-model-comparison.csv',pd.DataFrame(summary));write('multihorizon-paired-intervals.csv',pd.concat(ci,ignore_index=True))
    t=pd.read_csv(OUT/'threshold-cases.csv.gz');t['threshold_number']=t.groupby(['horizon','day','style']).cumcount()
    write('threshold-score-summary.csv',t.groupby(['horizon','style','threshold_number'],as_index=False).agg(n=('day','size'),parent_brier=('parent_brier','mean'),brier=('brier','mean'),mean_threshold=('threshold','mean'),mean_probability=('calibrated_probability','mean'),observed=('event','mean')))
    print('Full-path and six-horizon comparisons completed with shared block intervals.',flush=True)

def main():
    endpoint();geometry();paths_and_horizons()

if __name__=='__main__':main()
