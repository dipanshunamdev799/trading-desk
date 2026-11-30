"""Controlled transient/persistent full OHLC laws and horizon-specific risk lifetimes."""
import copy,joblib
import numpy as np,pandas as pd
from .study_20261130 import *
from .endpoint_20261130 import transform
from research.nifty_forecast_v27.lab import case_frame,score_rv
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS
from research.nifty_forecast_v25 import generate as original
from research.nifty_forecast_v24.laws import Law,score
from research.nifty_forecast_v27.common import block_intervals

original.SPECS['V28_Gaussian']=('zero','egarch','normal','hold')


def scaled_path(path,delta,rho):
    """Two-component multiplicative variance: persistent latent path times exp(delta*rho^k).
    Monotone scaling of all OHLC increments keeps candle support and excursion construction fixed.
    The slow recursion evolves without feeding the transient correction back into it.
    """
    prev=np.c_[np.zeros(len(path)),path[:,:-1,3]]
    increments=path.astype(float)-prev[:,:,None]
    scale=np.exp(.5*delta*np.power(rho,np.arange(path.shape[1])))
    inc=increments*scale[None,:,None]
    cum=np.c_[np.zeros(len(path)),np.cumsum(inc[:,:-1,3],axis=1)]
    return cum[:,:,None]+inc


def path_scores(path,actual,h,anchor,cut):
    p=path[:,:h].astype(float);a=actual[:,:h].astype(float)
    rv=np.sqrt(252*np.mean(np.diff(np.c_[np.zeros(len(p)),p[:,:,3]],axis=1)**2,axis=1))
    av=float(np.sqrt(252*np.mean(np.diff(np.c_[np.zeros(len(a)),a[:,:,3]],axis=1)**2)))
    risk=original.risk_score(p,a,h,anchor)
    end=score(Law.build(np.expm1(p[:,-1,3])),float(np.expm1(a[0,-1,3])),h)
    return (dict(endpoint_brier=end['brier'],endpoint_crps=end['crps'],endpoint_log_loss=end['log_loss'],endpoint_mean=end['mean'],endpoint_median=end['median'],**risk)|score_rv(rv,None,av,anchor,cut)),rv


def main():
    if (OUT/'risk/path-cases.csv.gz').exists():raise RuntimeError('Preserve completed path run')
    frame=joblib.load(V26/'database/preparation.joblib')['frame'];states=joblib.load(V25/'models/preparation.joblib')['states']
    gfits=json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text())
    old=pd.read_csv(V27/'paths/origin-states.csv').set_index('day')
    cfs={h:case_frame(h).set_index('day') for h in (5,21)}
    days=sorted(set(cfs[5].index)|set(cfs[21].index));r=frame.daily_log.to_numpy()
    hf=pd.read_csv(V27/'database/daily-realized-measures.csv',index_col=0)
    from research.nifty_forecast_v27.paths import har_state
    from research.nifty_forecast_v27.lab import data as old_data
    from research.nifty_forecast_v27.har import lg
    hf_exact=old_data();gift_feature=lg(hf_exact.expected_gap.to_numpy()**2+1e-7)
    delta_hf=np.log((old.HAR_vol/old.G_vol)**2).clip(-1.5,1.5)
    delta_gift=np.log((old.GIFT_vol/old.G_vol)**2).clip(-1.5,1.5)
    recipes={(q['day'],q['model']):q['path_sha256'] for q in json.loads((V26/'transitions/path-recipes.json').read_text())}
    oldpaths=pd.read_csv(V27/'paths/cases.csv.gz');oldrefs=oldpaths.drop_duplicates(['day','model']).set_index(['day','model']).path_sha256.to_dict()
    rows=[];hashes=[];lawkeys=[];laws=[];daily_risk=[];states_receipts=[];paths_sentinel=[]
    for num,day in enumerate(days):
        i=frame.index.get_loc(day);s=states[i];f=gfits[day[:7]];G=f['parameters']
        gv=float(normal_filter(100*r[int(f['training'][0]):i],G,G['initial'])[-1])/1e4
        ss=copy.deepcopy(s);ss['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),beta=G['beta'],alpha=G['alpha'],leverage=G['leverage'],next_variance=gv)
        panel=original.common_random(i,1024)
        base,rec=original.simulate(ss,frame,i,'V28_Gaussian',random=panel)
        assert rec['path_sha256']==recipes[(day,'Gaussian_EGARCH')]
        hv=har_state(hf_exact,i);giftv=har_state(hf_exact,i,gift_feature[:,None]) if np.isfinite(gift_feature[i]) else np.nan
        giftv=hv if not np.isfinite(giftv) else giftv
        dh=float(np.clip(np.log(hv/gv),-1.5,1.5));dg=float(np.clip(np.log(giftv/gv),-1.5,1.5));delayed=float(delta_hf.shift(5).get(day,0.));delayed=0. if not np.isfinite(delayed) else delayed
        history=delta_hf[delta_hf.index<day].to_numpy();random_delta=float(np.random.default_rng(SEED+i).choice(history)) if len(history)>=5 else 0.
        lr=np.log(hf.rv_5m_ss.iloc[:i].clip(lower=1e-8)).to_numpy()
        a=lr[1:];b=lr[:-1];rho=float(np.clip(np.cov(a,b)[0,1]/max(np.var(b),1e-8),0,.85)) if len(lr)>60 else .5
        arms={'Gaussian_EGARCH':base,'TRANS_HF_rho05':scaled_path(base,dh,.5),'TRANS_HF_rho08':scaled_path(base,dh,.8),
              'TRANS_HF_past_AR':scaled_path(base,dh,rho),'TRANS_GIFT_rho05':scaled_path(base,dg,.5),
              'FIXED_first_session_HF':scaled_path(base,dh,0.),'DELAYED_HF5_rho05':scaled_path(base,delayed,.5),
              'RANDOM_past_HF_rho05':scaled_path(base,random_delta,.5),'CONSTANT_multiplier_HF':scaled_path(base,dh,1.)}
        for name,spec in [('Student6_EGARCH','zero_egarch_student'),('Student6_GJR','zero_gjr_student'),('ordinary_GARCH','zero_garch_student'),('raw_IV','zero_iv_student')]:
            arms[name],rr=original.simulate(s,frame,i,spec,random=panel)
            if name in ['Student6_EGARCH','Student6_GJR']:assert rr['path_sha256']==recipes[(day,name)]
        for name,state in [('V27_persistent_HFHAR',hv),('V27_persistent_GIFT',giftv)]:
            st=copy.deepcopy(ss);st['process']['egarch']['next_variance']=state
            arms[name],rr=original.simulate(st,frame,i,'V28_Gaussian',random=panel)
            oldname='P06_GaussEGARCH_HFHAR_state' if 'HFHAR' in name else 'P07_GaussEGARCH_HFHAR_GIFT_state'
            assert rr['path_sha256']==oldrefs[(day,oldname)],(day,oldname)
        st=copy.deepcopy(ss);st['process']['egarch'].update(beta=1-1e-12,alpha=0.,leverage=0.)
        arms['constant_persistent_state'],_=original.simulate(st,frame,i,'V28_Gaussian',random=panel)
        st=copy.deepcopy(ss);st['process']['egarch']['leverage']=0.
        arms['NO_LEVERAGE_exposed_ablation'],_=original.simulate(st,frame,i,'V28_Gaussian',random=panel)
        actual=original.actual_path(frame,i,21)
        states_receipts.append(dict(day=day,i=i,hf_delta=dh,gift_delta=dg,rho_past_AR=rho,delayed_delta=delayed,random_past_delta=random_delta,gaussian_state=gv))
        for name,path in arms.items():
            # All log-OHLC paths obey high>=open/close and low<=open/close.
            assert np.all(path[:,:,1]>=np.maximum(path[:,:,0],path[:,:,3])-1e-6)
            assert np.all(path[:,:,2]<=np.minimum(path[:,:,0],path[:,:,3])+1e-6)
            digest=__import__('hashlib').sha256(np.ascontiguousarray(path).tobytes()).hexdigest()
            hashes.append(dict(day=day,model=name,path_sha256=digest))
            for h in (5,21):
                if day not in cfs[h].index:continue
                c=cfs[h].loc[day];sc,rv=path_scores(path,actual,h,c.anchor,c.cut)
                rows.append(dict(day=day,horizon=h,cohort=c.cohort,model=name,**sc));laws.append(rv);lawkeys.append(f'{name}|{day}|{h}')
            if name in ['Gaussian_EGARCH','TRANS_HF_rho05','TRANS_HF_rho08','TRANS_GIFT_rho05','V27_persistent_HFHAR']:
                returns=np.diff(np.c_[np.zeros(len(path)),path[:,:,3]],axis=1)
                for h in [1,2,3,5,10,15,21]:
                    if i+h>len(frame):continue
                    forecast=252*np.mean(returns[:,:h]**2);truth=252*np.mean(r[i:i+h]**2);q=truth/max(forecast,1e-10)
                    daily_risk.append(dict(day=day,horizon=h,model=name,kind='cumulative',forecast_variance=forecast,actual_variance=truth,qlike=q-np.log(q)-1))
                    if h>1:
                        forecast=252*np.mean(returns[:,1:h]**2);truth=252*np.mean(r[i+1:i+h]**2);q=truth/max(forecast,1e-10)
                        daily_risk.append(dict(day=day,horizon=h,model=name,kind='excluding_first_session',forecast_variance=forecast,actual_variance=truth,qlike=q-np.log(q)-1))
        if num%60==0:
            # A zero transient correction is the exact base path, not a separately sampled law.
            paths_sentinel.append(dict(day=day,zero_delta_max_error=float(np.max(abs(scaled_path(base,0.,.5)-base)))))
        if (num+1)%40==0:print('Component full-path origins',num+1,'/',len(days),flush=True)
    write('risk/path-cases.csv.gz',pd.DataFrame(rows));write('risk/path-hashes.csv',pd.DataFrame(hashes));write('risk/origin-states.csv',pd.DataFrame(states_receipts))
    write('risk/path-information-lifetimes.csv.gz',pd.DataFrame(daily_risk))
    np.savez_compressed(target('risk/rv-laws.npz'),keys=np.array(lawkeys),values=np.asarray(laws))
    save('risk/receipt.json',dict(recorded_at_utc=now(),origins=len(days),arms=list(arms),draws=1024,laws=len(laws),v26_v27_exact_path_hash_checks=5*len(days),zero_correction_sentinels=paths_sentinel,
      definition='log variance = Gaussian persistent latent process + delta*rho^k; current known initial correction only, no future macro or HF observations. Apply same monotone factor to every daily OHLC increment.',
      centering='Gaussian original fit/filter Eabs=sqrt(2/pi), compensated unchanged simulator centre.75; Student6 Eabs=.75.',
      transient_bounds='delta log variance clipped[-1.5,1.5]; fixed rho.5/.8, past-only AR clipped[0,.85]; no evaluation-tuned decay',
      outcomes='Endpoint/RV/range/drawdown/barriers from same1024support/equalweights; first-passage session-level only.',
      limitations='A conditional multiplicative component experiment, not a newly estimated structural component-GARCH likelihood. No future economic prices observed or presumed known.'))


def lifetimes():
    from .database_20261130 import innovation
    if (OUT/'risk/lifetime-feature-cases.csv.gz').exists():raise RuntimeError('Preserve completed lifetimes')
    m=pd.read_csv(V25/'database/daily-observations.csv',index_col=0);F=pd.read_csv(OUT/'database/features.csv',index_col=0);hf=pd.read_csv(V27/'database/daily-realized-measures.csv',index_col=0)
    states=pd.read_csv(V27/'paths/origin-states.csv',index_col=0)
    F['GIFT_state']=np.log(states.GIFT_vol**2).reindex(F.index)
    F['first_hour_prior']=np.log(hf.blk_first60.shift().clip(lower=1e-8))
    F['EGARCH_state']=np.log(states.G_vol**2).reindex(F.index)
    F['concentration']=m.index_futures_detail_hhi_z
    cols=['GIFT_state','first_hour_prior','prior_hf','iv','rate_innov','inr_innov','oil_innov','vix_d1','concentration','EGARCH_state']
    base=['log_daily_sigma','domestic_d1','global_d1']
    rows=[]
    for h in [1,2,3,5,10,15,21]:
        for skip in ([0] if h==1 else [0,1]):
            y=np.full(len(F),np.nan)
            for i in range(len(F)-h+1):y[i]=np.log(max(252*np.mean(m.daily_log.iloc[i+skip:i+h].to_numpy()**2),1e-8))
            for name in ['parent',*cols]:
                matrix=F[base+([] if name=='parent' else [name])].to_numpy()
                for i in range(100,len(F)-h+1):
                    if F.index[i]<'2025-10-15':continue
                    tr=np.arange(max(42,i-h-251),i-h+1);tr=tr[np.isfinite(y[tr])]
                    if len(tr)<40:continue
                    z,q,_=transform(matrix[tr],matrix[i]);A=np.c_[np.ones(len(tr)),z]
                    b=np.linalg.solve(A.T@A+np.diag([1.]+[125.]*(A.shape[1]-1)),A.T@y[tr]);e=y[tr]-A@b
                    pred=float(np.exp(np.r_[1.,q]@b+.5*np.var(e)));truth=float(np.exp(y[i]));ratio=truth/pred
                    rows.append(dict(day=F.index[i],horizon=h,kind='cumulative' if skip==0 else 'excluding_first_session',model=name,n_train=len(tr),forecast_variance=pred,actual_variance=truth,qlike=ratio-np.log(ratio)-1))
        print('Lifetime regressions horizon',h,flush=True)
    write('risk/lifetime-feature-cases.csv.gz',pd.DataFrame(rows))


if __name__=='__main__':
    import sys
    lifetimes() if len(sys.argv)>1 and sys.argv[1]=='lifetimes' else main()
