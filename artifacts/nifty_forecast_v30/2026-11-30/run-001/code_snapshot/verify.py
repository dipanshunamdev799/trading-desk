from .common import *
from .models import *
from .evaluate import supports
from research.nifty_forecast_v29.verify import integral_crps
from research.nifty_forecast_v23.laws import Law

def numerics():
    d=read_csv(OUT/'scores/future-C.csv.gz',float_precision='round_trip');z=np.load(OUT/'laws/rv.npz');values=z['values'];weights=z['weights'];ix=read_csv(OUT/'laws/rv-index.csv.gz');m=read_csv(OUT/'database/daily.csv',index_col=0);errs=[];actualerr=[]
    for c in d.itertuples():
        a=values[c.rv_law];w=weights[int(ix.weight_id.iloc[c.rv_law])];cr=integral_crps(a,w,c.rv_actual);mu=w@a;q=(c.rv_actual/mu)**2;errs.append(max(abs(cr-c.rv_crps),abs(abs(mu-c.rv_actual)-c.rv_mae),abs(q-np.log(q)-1-c.qlike)));i=m.index.get_loc(c.day);actual=float(np.sqrt(252*np.mean(m.daily_log.iloc[i+1:i+c.horizon+1].to_numpy()**2)));actualerr.append(abs(actual-c.rv_actual))
    assert max(errs)<1e-10 and max(actualerr)<1e-10
    a=read_csv(OUT/'scores/fixed-A-remaining-B.csv.gz');prior=read_csv(V28/'risk/path-cases.csv.gz');errors=[]
    for h in [5,21]:
        for parent in PARENTS:
            old=prior[prior.horizon.eq(h)&prior.model.eq(parent)].set_index('day');new=a[a.problem.eq('A')&a.model.eq('unchanged')&a.clock.eq('1815')&a.horizon.eq(h)&a.parent.eq(parent)].set_index('day');pair=new.join(old[['rv_crps','variance_qlike']],rsuffix='_old');errors.extend(abs(pair.rv_crps-pair.rv_crps_old));errors.extend(abs(pair.qlike-pair.variance_qlike))
    assert max(errors)<1e-9
    save('verification/independent-numerics.json',dict(future_RV_laws=len(d),max_independent_CDF_CRPS_MAE_QLIKE_error=max(errs),max_future_target_error=max(actualerr),max_original_protected_A_replay_error=max(errors),C_target='i+1..i+h; no currentdayreturninthelabel',independent_method='WeightedCDFintegral, directfuturecashreturn reconstruction, frozenV28casecomparison'))
    print('Independentfuturelaw/target/protectedreplay checks',len(d),flush=True)

def guards():
    fits=json.loads((OUT/'models/fitted-states.json').read_text());m=read_csv(OUT/'database/daily.csv',index_col=0);states=read_csv(OUT/'models/parameters.csv');X=np.load(OUT/'models/fit-designs.npz');maxpoison=0.;samples=[]
    for s in fits:
        assert min(s['training_days'])>='2025-01-01' and max(s['training_days'])<s['day'];assert s['last_mature_ns']<stamp(s['day'],'15:00' if s['clock']=='1500' else '18:15')
    for parent in PARENTS:
        for clock in PRIMARY_CLOCKS:
            key=parent+'|'+clock;days=X['days'];xx=X[key+'|features'];y=X[key+'|targets'];end=X[key+'|maturity'];valid=X[key+'|valid'];decision=X[key+'|decision']
            for i in [100,180,240]:
                tr=np.flatnonzero(valid&np.isfinite(y[:,0])&(end[:,0]<decision[i])&(days<days[i]))[-252:];A,q,_=transform(xx[tr],xx[i]);b=linear(A,y[tr,0]);before=q@b;afterx=xx.copy();aftery=y[:,0].copy();afterx[i+1:]=1e8;aftery[end[:,0]>=decision[i]]=1e8;AA,qq,_=transform(afterx[tr],afterx[i]);bb=linear(AA,aftery[tr]);err=abs(before-qq@bb);assert err==0;maxpoison=max(maxpoison,err);samples.append(dict(parent=parent,clock=clock,day=str(days[i]),change=err))
    t=np.arange(240.).reshape(80,3);a,q,_=transform(t,t[-1]);aa,qq,_=transform(np.c_[t,t[:,0]],np.r_[t[-1],t[-1,0]]);assert np.array_equal(a,aa) and np.array_equal(q,qq)
    check=read_csv(OUT/'verification/sign-and-mean-constraints.csv');assert check.sign_mass_error.max()<1e-10;shape=check[check.model.str.contains('shape')];assert shape.mean_error.max()<1e-8
    coh=[];conv=[]
    for num,p in enumerate(sorted((OUT/'paths-H1').glob('*.npz'))):
        z=np.load(p)
        for key in z.files:
            path=z[key];r=increments(path)[:,:,3];assert np.all(path[:,:,1]>=np.maximum(path[:,:,0],path[:,:,3])-1e-10) and np.all(path[:,:,2]<=np.minimum(path[:,:,0],path[:,:,3])+1e-10);err=abs(np.mean(np.sum(r**2,axis=1))-sum(np.mean(r[:,a:b]**2)*(b-a) for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]));assert err<1e-12;coh.append(err)
    for p in sorted((OUT/'convergence').glob('*.npz')):
        z=np.load(p);i=m.index.get_loc(p.stem)
        for parent in PARENTS:
            base=future(z[parent]);r=increments(base)[:,:,3]
            for h in [5,21]:
                if i+h>=len(m):continue
                actual=float(np.sqrt(252*np.mean(m.daily_log.iloc[i+1:i+h+1].to_numpy()**2)))
                for n in [512,1024,2048]:
                    a=np.sqrt(252*np.mean(r[:n,:h]**2,axis=1));law=Law.build(a);conv.append(dict(day=p.stem,parent=parent,horizon=h,draws=n,rv_mean=a.mean(),rv_crps=law.crps(actual)))
    write('verification/scenario-convergence.csv',pd.DataFrame(conv));save('verification/timing-coherence-invariance.json',dict(fitted_states=len(fits),maturity_all_pass=True,future_poison=samples,max_future_poison=maxpoison,exact_duplicate_feature=True,max_primary_sign_probability_change=check.sign_mass_error.max(),max_shape_arithmetic_mean_change=shape.mean_error.max(),max_variance_additivity_error=max(coh),H1_fullpath_panels=len(coh),all_OHLC_bounds=True,convergence_scope='Predeclared every50thorigin,512/1024/2048nested draws; finiteMonteCarlonoise notanadditionalmarketsample'))
    print('Maturity/poison/sign/mean/fullpathguards passed',flush=True)

if __name__=='__main__':
    import sys
    dict(numerics=numerics,guards=guards)[sys.argv[1]]()
