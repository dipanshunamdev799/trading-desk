"""Archive and independently check every causal calibrator parameter state."""
import gzip
from scipy.special import logit
from .common import *
from .data import inputs,FEATURES
from .calibration import logistic_fit,logistic_predict,block_weights

def serial(model):
    return {k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in model.items()}

def main():
    saved=pd.read_csv(OUT/'probability-cases.csv.gz');uncertainty=pd.read_csv(OUT/'parameter-mixture-uncertainty.csv.gz')
    records=[];maximum=0.;count=0
    for h in HORIZONS:
        f,parents,shapes,donors,state,risk=inputs(h)
        p=np.array([a.positive() for a in parents]);sp=np.array([a.positive() for a in shapes]);y=f.actual.gt(0).to_numpy()
        xx=state[FEATURES].to_numpy(float);shift=logit(sp.clip(EPS,1-EPS))-logit(p.clip(EPS,1-EPS))
        reference=saved[saved.horizon.eq(h)].pivot(index='day',columns='model',values='p')
        u=uncertainty[uncertainty.horizon.eq(h)].set_index('day')
        known=f.mature_ns.to_numpy(np.int64)
        for i,r in enumerate(f.itertuples(index=False)):
            cut=pd.Timestamp(r.day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
            tr=np.flatnonzero((known<cut)&(f.issue_ns.to_numpy()<cut))[-126:]
            if len(tr)<30:continue
            fits={
                'calibration_intercept':(logistic_fit(p[tr],y[tr],'intercept'),None),
                'calibration_slope':(logistic_fit(p[tr],y[tr],'slope'),None),
                'conditional_calibration':(logistic_fit(p[tr],y[tr],'slope',xx[tr]),xx[i]),
                'shape_feature_calibration':(logistic_fit(p[tr],y[tr],'intercept',shift[tr,None]),np.array([shift[i]]))}
            for name,(model,query) in fits.items():
                value=logistic_predict(model,p[i],query)
                error=abs(value-reference.at[r.day,name]);maximum=max(maximum,error)
                assert error<2e-12
                records.append(dict(horizon=h,day=r.day,model=name,training_case_indices=tr.tolist(),query=None if query is None else query.tolist(),parameters=serial(model),replayed_probability=value))
            rng=np.random.default_rng(SEED+531*h+i)
            rng.integers(len(tr))  # Same preceding random-correction draw.
            boots=[];weights=block_weights(len(tr),h,rng)
            for j,w in enumerate(weights):
                m=logistic_fit(p[tr],y[tr],'slope',w=w);v=logistic_predict(m,p[i]);boots.append(v)
                records.append(dict(horizon=h,day=r.day,model='parameter_averaged_probability',draw=j,
                    training_case_indices=tr.tolist(),training_counts=w.astype(int).tolist(),parameters=serial(m),replayed_probability=v))
            target=np.array(json.loads(u.at[r.day,'bootstrap_probabilities']))
            np.testing.assert_allclose(boots,target,atol=2e-12,rtol=0)
            count+=len(boots)
            # Save every active threshold intercept, including observed event count.
            for style in ['fixed','scaled']:
                table=pd.read_csv(OUT/'threshold-cases.csv.gz') if i==0 else None
                bounds=np.tile(np.array([-.10,-.05,-.03,0,.03,.05,.10] if h==21 else [-.03,-.02,-.01,0,.01,.02,.03]),(len(f),1))
                if style=='scaled':bounds=np.array([-1.5,-1,-.5,0,.5,1,1.5])[None,:]*np.maximum(.002,risk.pred_vol.to_numpy()*np.sqrt(h/252))[:,None]
                for j in range(7):
                    events=f.actual.to_numpy()[tr]>bounds[tr,j]
                    if min(events.sum(),len(events)-events.sum())<10:continue
                    probabilities=np.array([1-parents[k].cdf(bounds[k,j]) for k in tr])
                    m=logistic_fit(probabilities,events,'intercept')
                    records.append(dict(horizon=h,day=r.day,model='threshold_'+style,threshold_number=j,current_threshold=float(bounds[i,j]),
                        training_case_indices=tr.tolist(),training_positives=int(events.sum()),parameters=serial(m)))
    with gzip.open(OUT/'complete-calibration-fitted-states.json.gz','wt',encoding='utf-8') as out:json.dump(records,out)
    save('complete-calibration-state-verification.json',dict(verified_at_utc=now(),states=len(records),bootstrap_refits=count,maximum_probability_difference=maximum,
        feature_names=FEATURES,read_only_predecessors=True,threshold_ordering='Raw event calibrators followed by declared equal-weight decreasing PAVA; interpolation and zero support rules in experiment.py.'))
    print('Archived',len(records),'exact calibrated states, including',count,'block refits.',flush=True)

if __name__=='__main__':main()
