"""Coherent joint marginals, Monte Carlo sensitivity and diagnostic permutations."""
from .common import *
from .laws import Law,sign_projection
from .evidence import block_intervals
from .path_calibration import weights_for_sign,GENERATORS,METHODS
from research.nifty_forecast_v23.paths import profile

def main():
    joint=[];sensitivity=[];checks=[]
    for h in HORIZONS:
        index=pd.read_csv(OUT/f'path-index-{h}.csv')
        with np.load(V22/'local-observed-paths.npz') as z:actual=z[f'path_{h}'][index.source_row.to_numpy()].astype(float)
        with np.load(OUT/f'path-support-{h}.npz') as z:
            for generator in GENERATORS:
                support=z[generator].astype(float);weights=z[generator+'_weights']
                assert support.shape==(len(index),1024,h,4) and weights.shape==(len(index),4,1024)
                assert np.isfinite(support).all() and np.isfinite(weights).all() and weights.min()>=0
                np.testing.assert_allclose(weights.sum(axis=2),1.,atol=3e-12,rtol=0)
                assert np.all(support[:,:,:,1]>=support[:,:,:,[0,3]].max(axis=3)-1e-8)
                assert np.all(support[:,:,:,2]<=support[:,:,:,[0,3]].min(axis=3)+1e-8)
                for i,row in enumerate(index.itertuples(index=False)):
                    v=profile(support[i]);observed=profile(actual[i:i+1])
                    for j,method in enumerate(METHODS):
                        w=weights[i,j];desired=float(w@(v['terminal']>0))
                        # Two disjoint halves of the identical saved support;
                        # preserve the intended sign probability in each half.
                        for part,take in [('first512',slice(0,512)),('second512',slice(512,None))]:
                            path=support[i,take];ww,status=weights_for_sign(path,desired);s=profile(path)
                            for field in ['terminal','range','rv','drawdown']:
                                y=float(observed[field][0]);full=Law.build(v[field],w);half=Law.build(s[field],ww)
                                sensitivity.append(dict(horizon=h,day=row.day,generator=generator,method=method,partition=part,metric=field+'_crps',
                                    full_crps=full.crps(y),half_crps=half.crps(y),difference=half.crps(y)-full.crps(y),draws=512,reference_draws=1024))
                    if h==21 and generator=='student_t_gjr_same_anchor':
                        for prefix in [1,3,5,10,15,21]:
                            a=np.expm1(support[i,:,prefix-1,3]);y=float(np.expm1(actual[i,prefix-1,3]))
                            for j,method in enumerate(METHODS):
                                law=Law.build(a,weights[i,j]);p=law.positive()
                                joint.append(dict(day=row.day,horizon=prefix,terminal_calibration_horizon=21,method=method,
                                    cohort=row.cohort,p=p,actual=y,brier=(p-(y>0))**2,crps=law.crps(y),joint=True,
                                    mean=law.moments()[0],support='path-support-21.npz',generator=generator,origin_index=i))
                checks.append(dict(horizon=h,generator=generator,origins=len(index),paths=len(index)*1024,
                    valid_ohlc=True,normalized_weight_vectors=len(index)*4))
    write('coherent-joint-prefix-marginals.csv.gz',pd.DataFrame(joint))
    f=pd.DataFrame(sensitivity);write('monte-carlo-half-support-sensitivity.csv.gz',f)
    write('monte-carlo-sensitivity-summary.csv',f.groupby(['horizon','generator','method','metric'],as_index=False).agg(mean_difference=('difference','mean'),rms_difference=('difference',lambda a:np.sqrt(np.mean(a*a))),max_absolute_difference=('difference',lambda a:abs(a).max())))
    save('path-coherence-verification.json',dict(verified_at_utc=now(),checks=checks,prefix_marginals=len(joint),
        coherence='Identical1024 complete ordered OHLC paths and one positive normalized weight vector induce every prefix, endpoint, RV, range, drawdown and passage probability.',
        monte_carlo='512-vs1024 support sensitivity is conditional on one saved simulation; it is not a replacement for the preserved V23 independent1024/4096 two-seed exercise or data-source uncertainty.'))
    # Explicit block permutation of V23 date-specific adjustments. This uses
    # evaluation-wide probabilities and is DIAGNOSTIC ONLY, separate from the
    # chronological synthetic-world refit/reselection experiment.
    cases=pd.read_csv(OUT/'probability-cases.csv.gz');null=[];summaries=[]
    for h in HORIZONS:
        p=cases[cases.horizon.eq(h)&cases.model.eq('parent')].sort_values('day')
        q=cases[cases.horizon.eq(h)&cases.model.eq('v23_shape')].set_index('day').reindex(p.day)
        delta=q.p.to_numpy()-p.p.to_numpy();y=p.actual.gt(0).to_numpy();base=(p.p.to_numpy()-y)**2
        actual=float(np.mean(base-(q.p.to_numpy()-y)**2));rng=np.random.default_rng(SEED+881+h)
        blocks=[np.arange(i,min(i+21,len(p))) for i in range(0,len(p),21)]
        for j in range(39):
            order=np.concatenate([blocks[k] for k in rng.permutation(len(blocks))]);new=(p.p.to_numpy()+delta[order]).clip(EPS,1-EPS)
            gain=float(np.mean(base-(new-y)**2));summaries.append(dict(horizon=h,replicate=j,observed_gain=actual,permuted_gain=gain,exceeds=gain>=actual))
            null.extend(dict(horizon=h,day=d,replicate=j,p=float(value),source_adjustment_day=str(p.day.iloc[k]),classification='evaluation-wide diagnostic; never an operational candidate') for d,value,k in zip(p.day,new,order))
    write('date-adjustment-block-permutation.csv.gz',pd.DataFrame(null));write('date-adjustment-block-permutation-summary.csv',pd.DataFrame(summaries))
    print('Full joint-prefix, OHLC, Monte Carlo and blocked-adjustment diagnostics checked.',flush=True)

if __name__=='__main__':main()
