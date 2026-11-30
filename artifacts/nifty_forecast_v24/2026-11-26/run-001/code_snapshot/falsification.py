"""Registered bounded shape/sign refits, reselection and training deletions.

The synthetic nulls are retrospective counterfactual datasets, never issuable
forecasts. Full-history search multiplicity and nonstationarity are not solved.
"""
import gzip
from .common import *
from .data import inputs
from .laws import Law,shape_map,sign_projection,store
from .calibration import logistic_fit,logistic_predict

FAMILY=['expanding','rolling126','symmetric','volatility_state']

def shapes(history,vol,current):
    base=Law.build(history);z=np.log1p(history)
    cut=np.nanmedian(vol);ok=np.isfinite(vol)&((vol>cut)==(current>cut))
    from .laws import mix
    conditional=mix([base,Law.build(history[ok])],[.65,.35]) if ok.sum()>=30 else base
    return [base,Law.build(history[-126:]),Law.build(np.expm1(np.r_[z-np.median(z),np.median(z)-z])),conditional]

def run_world(frame,parents,donors,state,returns,donor_returns,seed):
    n=len(frame);p=np.array([a.positive() for a in parents]);pred=np.empty((n,7));selected=[];fit=[]
    all_mature=donors.mature_ns.to_numpy(np.int64)
    for i,r in enumerate(frame.itertuples(index=False)):
        cut=pd.Timestamp(r.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
        tr=np.flatnonzero((frame.mature_ns.to_numpy()<cut)&(np.arange(n)<i))[-126:]
        eligible=np.flatnonzero((all_mature<cut)&np.isfinite(donor_returns))
        hist=donor_returns[eligible]
        library=shapes(hist,donors.trailing_vol.to_numpy()[eligible],float(state.trailing_vol.iloc[i]))
        # Refit all four shapes on this world's fully matured donor outcomes.
        q=np.array([shape_map(a,parents[i]).positive() for a in library])
        intercept=slope=p[i]
        if len(tr)>=30:
            m=logistic_fit(p[tr],returns[tr]>0,'intercept');intercept=logistic_predict(m,p[i])
            m1=logistic_fit(p[tr],returns[tr]>0,'slope');slope=logistic_predict(m1,p[i])
            fit.append(dict(origin=r.day,training=tr.tolist(),intercept=m['beta'].tolist(),slope=m1['beta'].tolist()))
            # Selection sees only this world's earlier, already produced and
            # fully matured shape probabilities, never current/future loss.
            losses=np.mean((pred[tr,:4]-(returns[tr,None]>0))**2,axis=0)
            pick=int(np.argmin(losses))
        else:pick=0
        pred[i]=np.r_[q,intercept,slope,q[pick]]
        selected.append(pick)
        for value in pred[i]:
            projected,status=sign_projection(parents[i],float(value))
            assert abs(projected.positive()-value)<1e-10 and status.startswith('exact')
    return pred,selected,fit

def main():
    if (OUT/'shape-sign-null-cases.csv.gz').exists():raise RuntimeError('Preserve completed falsification run')
    save('shape-sign-null-registration.json',dict(registered_at_utc=now(),hypothesis='H10',horizon=21,replicates=39,
        family=FAMILY,representations='Each selected shape probability is imposed by exact sign I-projection on the fixed original parent atoms; shape and reweighted representations have identical Brier and are not counted as independent trials.',
        selection='At each origin select among four shape laws by mean Brier on at most126 earlier fully matured forecasts; minimum30; otherwise expanding shape.',
        null='Permute contiguous21-session blocks of the observed 2025+ domestic one-day log-return series, without replacement; recompute every overlapping21-session label and donor return. Keep original dates, maturation schedule and parent laws fixed. Refit four shapes and two causal calibrators, then repeat past-only selection in each synthetic world.',
        statistics=['maximum full-panel shape Brier gain versus causal intercept','past-only selected shape/sign Brier gain versus causal intercept'],
        limitations='Bounded counterfactual stationary-block reference, not exact randomization under market nonstationarity. Inherited parent fits are held fixed. Does not redo V1-V23 feature/model search, does not cover the full24 mapping variants, and cannot establish independent significance.',
        seed=SEED+1040,training_episode_deletions=['2026-01','2026-03','2026-06','2026-09']))
    frame,parents,oldshapes,donors,state,risk=inputs(21)
    features=pd.read_csv(V22/'international-feature-panel.csv.gz')
    local=features[features.code.eq('india')].sort_values('day')
    # observed_daily_return is verified below against every complete target.
    daily=local.observed_daily_return.to_numpy(float)
    position={d:i for i,d in enumerate(local.day)}
    def aggregate(v):
        c=np.r_[0.,np.cumsum(np.nan_to_num(v))];out=np.full(len(v),np.nan)
        out[:len(v)-20]=np.expm1(c[21:]-c[:-21])
        return out
    # This V22 field stores daily LOG returns (verified against all targets).
    logs=daily
    observed=aggregate(logs)
    dpos=np.array([position[d] for d in donors.day]);fpos=np.array([position[d] for d in frame.day])
    np.testing.assert_allclose(observed[dpos],donors.ret.to_numpy(),atol=2e-8,rtol=0)
    np.testing.assert_allclose(observed[fpos],frame.actual.to_numpy(),atol=2e-8,rtol=0)
    rows=[];summary=[];states=[];recipes=[];rng=np.random.default_rng(SEED+1040)
    methods=FAMILY+['intercept','slope','past_only_shape_selection']
    for replicate in range(40):
        if replicate==0:
            values=observed;order=np.arange(len(logs));world='observed'
        else:
            blocks=[np.arange(j,min(j+21,len(logs))) for j in range(0,len(logs),21)]
            order=np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
            values=aggregate(logs[order]);world='blocked_daily_return_null'
        y=values[fpos];dr=values[dpos]
        pred,selected,fits=run_world(frame,parents,donors,state,y,dr,replicate)
        losses=np.mean((pred-(y[:,None]>0))**2,axis=0)
        gains=losses[4]-losses
        summary.append(dict(replicate=replicate,world=world,best_shape_gain=float(max(gains[:4])),selected_shape_gain=float(gains[6]),
            intercept_brier=float(losses[4]),best_shape=FAMILY[int(np.argmax(gains[:4]))],selected_brier=float(losses[6])))
        for j,m in enumerate(methods):
            for i,r in enumerate(frame.itertuples(index=False)):
                rows.append(dict(replicate=replicate,world=world,day=r.day,cohort=r.cohort,model=m,actual=float(y[i]),p=float(pred[i,j]),
                    brier=float((pred[i,j]-(y[i]>0))**2),parent_law=int(frame.law.iloc[i]),selected_shape=FAMILY[selected[i]]))
        recipes.append(dict(replicate=replicate,world=world,daily_source_positions=order.tolist()))
        states.append(dict(replicate=replicate,world=world,fits=fits))
        if replicate%10==0:print('Shape/sign refit-and-reselection worlds',replicate,'/39 nulls',flush=True)
    f=pd.DataFrame(summary);observed_row=f.iloc[0];null=f.iloc[1:]
    rank={k:dict(observed=float(observed_row[k]),null_mean=float(null[k].mean()),exceedances=int((null[k]>=observed_row[k]).sum()),
        bounded_rank_fraction=float((1+(null[k]>=observed_row[k]).sum())/40),minimum_fraction=.025) for k in ['best_shape_gain','selected_shape_gain']}
    write('shape-sign-null-cases.csv.gz',pd.DataFrame(rows));write('shape-sign-null-summary.csv',f)
    save('shape-sign-null-recipes.json',dict(source=str((V22/'international-feature-panel.csv.gz').relative_to(ROOT)),sha256=sha(V22/'international-feature-panel.csv.gz'),
        parent_archive='benchmark-laws.npz',parent_sha256=sha(OUT/'benchmark-laws.npz'),law_recipe='Read the recorded parent_law; split positive/negative weights and rescale to exact saved p, preserving zeros. These recipes reconstruct every null predictive law without duplicating identical supports.',recipes=recipes))
    with gzip.open(OUT/'shape-sign-null-fitted-states.json.gz','wt',encoding='utf-8') as out:json.dump(states,out)
    save('shape-sign-null-ranks.json',dict(recorded_at_utc=now(),rank=rank,classification='Bounded falsification reference only; not a cumulative search-adjusted p-value'))
    # Two additional strictly causal challenge mechanisms, no new primary family.
    deletion=[];lawbook=[];cases=[];p=np.array([v.positive() for v in parents]);sp=np.array([v.positive() for v in oldshapes])
    for i,r in enumerate(frame.itertuples(index=False)):
        cut=pd.Timestamp(r.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
        tr0=np.flatnonzero((frame.mature_ns.to_numpy()<cut)&(np.arange(len(frame))<i))[-126:]
        elig0=np.flatnonzero(donors.mature_ns.to_numpy()<cut)
        for omitted in ['2026-01','2026-03','2026-06','2026-09']:
            tr=tr0[~frame.day.iloc[tr0].str.startswith(omitted).to_numpy()]
            elig=elig0[~donors.day.iloc[elig0].str.startswith(omitted).to_numpy()]
            fit=logistic_fit(p[tr],frame.actual.iloc[tr].gt(0),'intercept') if len(tr)>=30 else None
            q=logistic_predict(fit,p[i]) if fit is not None else p[i]
            variants={'intercept':sign_projection(parents[i],q)[0],
                'rolling_shape':shape_map(Law.build(donors.ret.iloc[elig[-126:]].to_numpy()),parents[i])}
            for name,law in variants.items():
                from .laws import score
                deletion.append(dict(horizon=21,day=r.day,cohort=r.cohort,omitted_training_episode=omitted,model=name,training_n=len(tr),donor_n=len(elig),law=len(lawbook),**score(law,r.actual,21)))
                lawbook.append(law)
        # Entire donor library delayed21 sessions, distinct from five-date p delay.
        delayed=elig0[:-21] if len(elig0)>51 else elig0
        law=shape_map(Law.build(donors.ret.iloc[delayed].to_numpy()),parents[i])
        from .laws import score
        cases.append(dict(horizon=21,day=r.day,cohort=r.cohort,model='library_delayed21_matured_donors',law=len(lawbook),**score(law,r.actual,21)));lawbook.append(law)
        if len(tr0)>=30:
            # Refit order uses only completed past corrections. Persistent block
            # sampling avoids injecting independent white noise as a placebo.
            generator=np.random.default_rng(SEED+i+943)
            start=int(generator.integers(max(1,len(tr0)-21+1)));block=tr0[start:start+21]
            q=float(np.clip(p[i]+np.mean((sp-p)[block]),EPS,1-EPS))
        else:q=p[i]
        law=sign_projection(parents[i],q)[0]
        cases.append(dict(horizon=21,day=r.day,cohort=r.cohort,model='past_blocked_shape_adjustment',law=len(lawbook),**score(law,r.actual,21)));lawbook.append(law)
    write('training-episode-exclusion-cases.csv.gz',pd.DataFrame(deletion));write('additional-falsification-cases.csv.gz',pd.DataFrame(cases));store('falsification-laws.npz',lawbook)
    print('39 direct shape/sign refit nulls, actual training deletions and delayed libraries saved.',flush=True)

if __name__=='__main__':main()
