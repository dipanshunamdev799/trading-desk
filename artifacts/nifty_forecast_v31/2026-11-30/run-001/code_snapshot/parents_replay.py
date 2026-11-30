from .common import *
from .maths import *
from research.nifty_forecast_v30.database import simulator,random22
from research.nifty_forecast_v27.forensics import center_mu,normal_filter,NORMAL_ABS
import copy,joblib
from functools import lru_cache

@lru_cache(maxsize=1)
def inputs():
    return simulator()[0],joblib.load(V26/'database/preparation.joblib')['frame'],joblib.load(V25/'models/preparation.joblib')['states'],json.loads((V26/'transitions/gaussian-monthly-fits.json').read_text())

def refreshed(day,n=1024):
    sim,frame,states,fits=inputs();i=frame.index.get_loc(day);G=fits[day[:7]]['parameters'];start=fits[day[:7]]['training'][0]
    v=float(normal_filter(100*frame.daily_log.to_numpy()[int(start):i+1],G,G['initial'])[-1])/1e4;ss=copy.deepcopy(states[i]);ss['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),alpha=G['alpha'],beta=G['beta'],leverage=G['leverage'],next_variance=v)
    rp=random22(i,n);shift={k:np.concatenate([rp[k][:,1:],rp[k][:,-1:]],axis=1) if isinstance(rp[k],np.ndarray) else rp[k] for k in rp};p,_=sim(ss,frame,i,'V30_Gaussian',n=n,random=shift);return p[:,:21].astype(float)

def main():
    assert (OUT/'registration.json').exists();assert not (OUT/'replay/complete.json').exists()
    pop=read_csv(V30/'database/original-populations.csv');m=read_csv(V30/'database/daily.csv',index_col=0);f=read_csv(V30/'database/clock-snapshots.csv.gz');params=read_csv(V30/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock']);old=read_csv(V30/'scores/future-C.csv.gz');freshreceipts=read_csv(V30/'models/completed-filter-receipts.csv').set_index('day');freshscores=read_csv(V30/'scores/completed-filter-control.csv').set_index(['day','horizon']);rows=[];checks=[];scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon')
    for j,day in enumerate(sorted(pop.day.unique())):
      z=np.load(V30/'parents'/f'{day}.npz');bank={k:future(z[k]) for k in ['Gaussian_EGARCH','raw_IV']};bank['refreshed_Gaussian']=refreshed(day);digest=hashlib.sha256(bank['refreshed_Gaussian'].tobytes()).hexdigest();assert digest==freshreceipts.loc[day,'path_sha256'];checks.append(dict(day=day,exact_refreshed_hash=True,sha256=digest));np.savez_compressed(target('parents/'+day+'.npz'),**bank)
      if j%50==0:
       b=np.load(V30/'convergence'/f'{day}.npz');big={k:future(b[k]) for k in b.files};big['refreshed_Gaussian']=refreshed(day,2048);assert np.array_equal(big['refreshed_Gaussian'][:1024],bank['refreshed_Gaussian']);np.savez_compressed(target('convergence/'+day+'.npz'),**big)
      for parent in ['Gaussian_EGARCH','raw_IV']:
       base=bank[parent];s0=state(base,np.full(len(base),1/len(base)))
       for clock in CLOCKS:
        q=params.loc[(day,parent,clock)]
        if not q.available:continue
        path,w,_=build(base,'asymmetry',q.delta,q.tilt,q.ivdelta,q.asym,q.rho);s1=state(path,w);free=scaled(base,0.,asym=.15*np.tanh(q.asym));su=state(free,np.full(len(base),1/len(base)))
        rec=dict(day=day,parent=parent,clock=clock,asym=q.asym,weight_min=w.min(),weight_max=w.max(),n_changed_weights=int(np.sum(abs(w-1/len(base))>1e-15)),law_sha256=hashlib.sha256(path.tobytes()+w.tobytes()).hexdigest())
        for name,value in s0.items():rec['parent_'+name]=value;rec['V30_'+name]=s1[name];rec['change_'+name]=s1[name]-value;rec['unconstrained_'+name]=su[name]
        rows.append(rec)
        for h in PRIMARY:
         if not ((pop.day==day)&(pop.horizon==h)).any():continue
         a=supports(path,h);y=supports(actualC(m,m.index.get_loc(day),h),h);ref=old[old.day.eq(day)&old.parent.eq(parent)&old.clock.eq(clock)&old.horizon.eq(h)&old.model.eq('asymmetry')].iloc[0]
         for name in ['rv','upvar','downvar','endpoint']:
          score=crps(a[name],w,y[name][0]);checks.append(dict(day=day,parent=parent,clock=clock,horizon=h,metric=name,score=score,reference=ref[name+'_crps'],absolute_error=abs(score-ref[name+'_crps'])))
      for h in PRIMARY:
       if not ((pop.day==day)&(pop.horizon==h)).any():continue
       p=bank['refreshed_Gaussian'];a=supports(p,h);y=supports(actualC(m,m.index.get_loc(day),h),h);score=crps(a['rv'],np.full(len(p),1/len(p)),y['rv'][0]);ref=freshscores.loc[(day,h)].rv_crps;assert abs(score-ref)<1e-12
      if (j+1)%50==0:print('ExactV30 asymmetry/refreshed replay',j+1,flush=True)
    t=pd.DataFrame(checks);assert t.absolute_error.max()<1e-12;write('replay/score-checks.csv',t);write('replay/asymmetry-properties.csv',pd.DataFrame(rows));write('database/original-populations.csv',pop);write('database/daily.csv',m.reset_index());write('database/clock-snapshots.csv.gz',f)
    save('replay/complete.json',dict(completed_utc=now(),max_score_error=t.absolute_error.max(),exact_refreshed_hashes=int(t.exact_refreshed_hash.fillna(False).sum()),before_new_fitting=True,original_laws='SourceV30scenario bank + exactsavedasymmetryparameter + identicalsigncellweightrecipe; fullpropertiesrows retainallmoment/quantile/tailchanges'))
    print('V30 replay complete',flush=True)

if __name__=='__main__':main()
