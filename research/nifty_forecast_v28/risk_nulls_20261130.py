"""Representative conditional transient-state null, preserving Gaussian risk and common shocks."""
import copy,joblib
import numpy as np,pandas as pd
from .study_20261130 import *
from .risk_20261130 import original,center_mu,normal_filter,NORMAL_ABS
from research.nifty_forecast_v27.lab import case_frame


def empirical_crps(atoms,actual):
    a=np.sort(atoms,axis=-1);n=a.shape[-1]
    return np.mean(abs(a-actual),axis=-1)-np.sum(a*(2*np.arange(n)+1-n),axis=-1)/(n*n)


def main():
    if (OUT/'validation/risk-state-nulls.csv').exists():raise RuntimeError('Preserve completed risk null')
    st=pd.read_csv(OUT/'risk/origin-states.csv').set_index('day')
    m=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states']
    fits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text());r=m.daily_log.to_numpy()
    cfs={h:case_frame(h).set_index('day') for h in (5,21)}
    returns=[]
    for day in st.index:
        i=m.index.get_loc(day);f=fits[day[:7]];p=f['parameters'];ss=copy.deepcopy(states[i])
        v=float(normal_filter(r[int(f['training'][0]):i]*100,p,p['initial'])[-1])/1e4
        ss['process']['egarch']=dict(mu=center_mu(p,NORMAL_ABS),beta=p['beta'],alpha=p['alpha'],leverage=p['leverage'],next_variance=v)
        path,_=original.simulate(ss,m,i,'V28_Gaussian',random=original.common_random(i,1024))
        returns.append(np.diff(np.c_[np.zeros(len(path)),path[:,:,3].astype(float)],axis=1))
    a=np.asarray(returns);days=st.index.to_numpy();records=[]
    for seed in range(39):
        blocks=[np.arange(i,min(i+5,len(st))) for i in range(0,len(st),5)]
        rng=np.random.default_rng(SEED+7000+seed);perm=np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
        dh=st.hf_delta.to_numpy()[perm];dg=st.gift_delta.to_numpy()[perm]
        for name,delta,rho in [('TRANS_HF_rho05',dh,.5),('TRANS_HF_rho08',dh,.8),('TRANS_GIFT_rho05',dg,.5)]:
            factors=np.exp(delta[:,None]*np.power(rho,np.arange(21))[None,:])
            sq=a*a*factors[:,None,:]
            for h in (5,21):
                idx=np.flatnonzero(np.isin(days,cfs[h].index));meta=cfs[h].reindex(days[idx]);actual=meta.actual_cc.to_numpy()
                rv=np.sqrt(252*np.mean(sq[idx,:,:h],axis=2));point=rv.mean(axis=1)
                crps=empirical_crps(rv,actual[:,None]);q=(actual/point)**2
                p=np.mean(rv>=1.25*meta.anchor.to_numpy()[:,None],axis=1);event=actual>=1.25*meta.anchor.to_numpy()
                records.append(dict(seed=seed,horizon=h,model=name,rv_crps=float(np.mean(crps)),rv_mae=float(np.mean(abs(point-actual))),variance_qlike=float(np.mean(q-np.log(q)-1)),expand25_brier=float(np.mean((p-event)**2))))
        if (seed+1)%10==0:print('Conditional transient-state null',seed+1,'/39',flush=True)
    write('validation/risk-state-nulls.csv',pd.DataFrame(records))
    save('validation/risk-state-null-definition.json',dict(worlds=39,block_sessions=5,
        preserved='Every origin Gaussian persistent path, common normal innovations, excursion donors, actual outcomes, common-market/slow risk state and marginal transient-state pairs',
        disrupted='Date-specific HF/GIFT log variance correction ratio to the same persistent state; joint5sessionblock permutation',
        reselection='Best of fixed HF rho.5, HF rho.8, GIFT rho.5 repeated in every world, selected by monthly/weekly RV CRPS separately',
        refit_scope='New fixed-decay mapping has no fitted parameters; upstream Gaussian/HAR fits are held fixed. This is a conditional mechanism null, not a full upstream re-estimation or cumulative search correction.',
        excluded='The past-AR decay arm is a separate sensitivity, not covered by the fixed-decay reselection rank',orders=0))


if __name__=='__main__':main()
