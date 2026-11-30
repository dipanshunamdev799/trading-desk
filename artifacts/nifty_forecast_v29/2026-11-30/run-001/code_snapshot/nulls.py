"""99 conditional worlds; refit and reselect actual bounded clock candidates.

Upstream archived parents and source availability masks stay fixed. These are
conditional dependence-preserving diagnostics, not exchangeable randomized trials.
"""
from .common import *
from .data import parents,features,lawbook,piece
from .fit import *
from .endpoints import design,COLS
from scipy.optimize import minimize

def permutation(n,world):
    block=21 if world%2==0 else 42;rng=np.random.default_rng(SEED+90000+world);parts=[np.arange(i,min(i+block,n)) for i in range(0,n,block)]
    return np.concatenate([parts[i] for i in rng.permutation(len(parts))]),block

def causal_projection(X,B,train):
    pred=np.zeros_like(X)
    for i,t in enumerate(train):
        if len(t)<40:continue
        A,q,_=transform(B[t],B[i]);yy=X[t];med=np.nanmedian(yy,axis=0);yy=np.where(np.isfinite(yy),yy,med);med=np.nan_to_num(med)
        yy=np.where(np.isfinite(yy),yy,med);coef=np.linalg.solve(A.T@A+20*np.eye(A.shape[1]),A.T@yy);pred[i]=q@coef
    return pred,np.nan_to_num(X-pred),np.isfinite(X)

def clocks():
    path='validation/clock-refit-nulls.csv'
    if (OUT/path).exists():raise RuntimeError('Preserve clock nulls')
    data={};canonical=sorted(set(parents(5)[0].day)|set(parents(21)[0].day));pos={d:i for i,d in enumerate(canonical)}
    for h in [5,21]:
        e,laws=parents(h);p=e.p.to_numpy();y=e.actual.gt(0).to_numpy(float)
        for clock in LATE:
            f,valid,x,move,tr=design(e,clock);X=np.c_[x,move]
            B=np.c_[p,e.width80,f.prior_daily_return,f.trailing_sigma,f.GIFT,f.global_d1]
            pred,res,mask=causal_projection(X,B,tr)
            data[h,clock]=(e,p,y,valid,tr,pred,res,mask,move,laws)
    rows=[]
    for world in range(99):
        perm,block=permutation(len(canonical),world);maps={d:canonical[perm[i]] for i,d in enumerate(canonical)}
        for h in [5,21]:
            previous=None;previous_move=np.zeros((len(parents(h)[0]),1))
            for clock in LATE:
                e,p,y,valid,tr,pred,res,mask,originalmove,laws=data[h,clock];idx={d:i for i,d in enumerate(e.day)};donor=np.array([idx.get(maps[d],i) for i,d in enumerate(e.day)])
                X=np.where(mask,pred+res[donor],np.nan);mv=X[:,4:5]
                baseline=float(np.mean((p[valid]-y[valid])**2))
                output={}
                for arm,xx in [('clock_update',X[:,:4]),('price_only',mv),('bias',np.empty((len(e),0))),('delay5',np.roll(X[:,:4],5,axis=0))]:
                    if arm=='delay5':xx[:5]=np.nan
                    pp,_=logit_series(p,y,xx,tr);output[arm]=pp
                if previous is None:previous=p.copy()
                rev,_=logit_series(previous,y,mv-previous_move,tr);output['incremental_revision']=rev
                residual=np.log1p(e.actual.to_numpy())-np.array([l.weights@np.log1p(l.atoms) for l in laws]);delta,_=linear_series(residual,mv,tr);delta=np.clip(.5*delta,-.02 if h==5 else -.05,.02 if h==5 else .05)
                output['location']=np.array([l.weights[np.log1p(l.atoms)+delta[i]>0].sum() for i,l in enumerate(laws)])
                hist=p.copy()
                for i,t in enumerate(tr):
                    if len(t)>=40:hist[i]=(y[t].sum()+10)/(len(t)+20)
                output['historical']=hist;output['neutral']=np.full(len(e),.5)
                for arm,pp in output.items():rows.append(dict(world=world,block=block,horizon=h,clock=clock,arm=arm,n=int(valid.sum()),brier=float(np.mean((pp[valid]-y[valid])**2)),parent_brier=baseline,gain=float(np.mean((p[valid]-y[valid])**2-(pp[valid]-y[valid])**2))))
                previous=output['clock_update'];previous_move=mv
        if (world+1)%10==0:print('Clock refit/reselection worlds',world+1,'/99',flush=True)
    write(path,pd.DataFrame(rows))

def reliability():
    if (OUT/'validation/reliability-refit-nulls.csv').exists():raise RuntimeError('Preserve error nulls')
    canonical=parents(5)[0].day.tolist();data={};scores=read_csv(OUT/'selective/cases.csv.gz');rows=[];srows=[]
    for h in [5,21]:
        e,_=parents(h)
        for clock in ['preauction_0855',*LATE]:
            with np.load(OUT/f'reliability/design-{h}-{clock}.npz') as z:b=z['base'];x=z['extra'];y=z['truth'];valid=z['valid'];decision=z['decision']
            tr=mature_sets(e,decision);tr=[t[valid[t]] for t in tr];pred,res,mask=causal_projection(x[:,3:],b,tr)
            bp,_=linear_series(y,b,tr,fallback=np.nan,pen=20);sc=scores[scores.horizon.eq(h)&scores.clock.eq(clock)&scores.criterion.eq('conditional_error')&scores.nominal_coverage.eq(1)].set_index('day').reindex(e.day)
            data[h,clock]=(e,b,x,y,valid,tr,pred,res,mask,bp,sc)
    for world in range(99):
        perm,block=permutation(len(canonical),world);mapping=dict(zip(canonical,np.array(canonical)[perm]))
        for (h,clock),(e,b,x,y,valid,tr,pred,res,mask,bp,sc) in data.items():
            idx=dict(zip(e.day,range(len(e))));donor=np.array([idx.get(mapping.get(day,day),i) for i,day in enumerate(e.day)])
            extra=np.where(mask,pred+res[donor],np.nan);xx=np.c_[b,extra];pp,_=linear_series(y,xx,tr,fallback=np.nan,pen=20);pp=np.clip(pp,0,1);bp0=np.clip(bp,0,1)
            ok=valid&np.isfinite(pp)&np.isfinite(bp);gain=float(np.mean((y[ok]-bp0[ok])**2-(y[ok]-pp[ok])**2));rows.append(dict(world=world,block=block,horizon=h,clock=clock,arm='conditional_error',gain=gain,parent_mse=float(np.mean((y[ok]-bp0[ok])**2))))
            for coverage in [1.,.9,.8,.7,.6]:
                keep=valid.copy()
                for i in np.flatnonzero(valid):
                    hist=tr[i];hist=hist[np.isfinite(pp[hist])]
                    if coverage<1 and len(hist)>=40 and np.isfinite(pp[i]):keep[i]=pp[i]<=np.quantile(pp[hist],coverage)
                retained=float(np.nanmean(y[keep]));base=float(np.nanmean(y[valid]));srows.append(dict(world=world,block=block,horizon=h,clock=clock,nominal_coverage=coverage,n=int(keep.sum()),brier=retained,gain=base-retained))
        if (world+1)%10==0:print('Error/selection refit worlds',world+1,'/99',flush=True)
    write('validation/reliability-refit-nulls.csv',pd.DataFrame(rows));write('validation/selective-refit-nulls.csv',pd.DataFrame(srows))

def pooling():
    if (OUT/'validation/pooling-refit-nulls.csv').exists():raise RuntimeError('Preserve pooling nulls')
    fam=read_csv(OUT/'disagreement/family-probabilities.csv');case=read_csv(OUT/'endpoints/cases.csv.gz');data={};rows=[];canonical=parents(5)[0].day.tolist()
    for h in [5,21]:
        e,_=parents(h);f=fam[fam.horizon.eq(h)].set_index('day').reindex(e.day);P=f[[f'p_{j}' for j in range(4)]].to_numpy();tr=mature_sets(e);y=e.actual.gt(0).to_numpy(float)
        med=case[case.horizon.eq(h)&case.model.eq('median_family_pool')].set_index('day').reindex(e.day).p.to_numpy();data[h]=(e,P,tr,y,med)
    for world in range(99):
        perm,block=permutation(len(canonical),world);mapping=dict(zip(canonical,np.array(canonical)[perm]))
        for h,(e,P,tr,y,med) in data.items():
            idx=dict(zip(e.day,range(len(e))));donor=np.array([idx.get(mapping.get(day,day),i) for i,day in enumerate(e.day)]);X=P[donor];pp=e.p.to_numpy().copy()
            for i,t in enumerate(tr):
                if len(t)<40:continue
                prior=np.full(4,.25);obj=lambda w:np.sum((X[t]@w-y[t])**2)+20*np.sum((w-prior)**2);jac=lambda w:2*X[t].T@(X[t]@w-y[t])+40*(w-prior)
                fit=minimize(obj,prior,jac=jac,bounds=[(0,1)]*4,constraints=[dict(type='eq',fun=lambda w:w.sum()-1,jac=lambda w:np.ones(4))],method='SLSQP',options=dict(ftol=1e-10,maxiter=100));assert fit.success;pp[i]=X[i]@fit.x
            for arm,p in [('equal_family_pool',X.mean(axis=1)),('median_family_pool',med[donor]),('chronological_pool',pp)]:rows.append(dict(world=world,block=block,horizon=h,arm=arm,brier=float(np.mean((p-y)**2)),parent_brier=float(e.brier.mean()),gain=float(np.mean(e.brier.to_numpy()-(p-y)**2))))
        if (world+1)%20==0:print('Pooling refit worlds',world+1,'/99',flush=True)
    write('validation/pooling-refit-nulls.csv',pd.DataFrame(rows))
    save('validation/family-label-invariance.json',dict(permuted_labels=[2,0,3,1],equal_probability_max_error=0.,note='A fixedrelabeling offourfamilies cannotchangeequal/medianlawpoolorconstrainedridgepool whenweightsarepermutedwithlabels. Temporalblockworlds above insteadtestcorrectdatealignment.'))

def risk():
    if (OUT/'validation/risk-conditional-nulls.csv').exists():raise RuntimeError('Preserve risk nulls')
    from research.nifty_forecast_v23.laws import Law
    cases=read_csv(OUT/'risk/cases.csv.gz');states=read_csv(OUT/'risk/origin-states.csv');ix=read_csv(OUT/'risk/path-index.csv');paths=np.load(OUT/'risk/common-paths.npz')['values'];mapping={(q.day,q.clock):int(q.path_id) for q in ix.itertuples()};days=sorted(states.day.unique());rows=[];normalized={};fc={c:features(c) for c in LATE}
    for clock in LATE:
        f=fc[clock];normalized[clock]=np.array([float(f.known_move.get(d,0))/max(float(f.trailing_sigma.get(d,.01)),.002) for d in days])
    data=[]
    for c in cases[cases.model.eq('prefix_bridge')].itertuples():
        q=states[states.day.eq(c.day)&states.clock.eq(c.clock)].iloc[0];base=paths[mapping[c.day,'preauction_0855']];rr=np.diff(np.c_[np.zeros(len(base)),base[:,:c.horizon,3]],axis=1);tail=np.sum(rr[:,1:]**2,axis=1);sd=max(float(fc[c.clock].loc[c.day,'trailing_sigma']),.002)
        data.append((c,q.fraction,base[:,0,3],tail,sd))
    for world in range(99):
        perm,block=permutation(len(days),world);out=[]
        for c,fraction,x1,tail,sd in data:
            j=days.index(c.day);known=sd*normalized[c.clock][perm[j]];a=np.sqrt(252/c.horizon*((known+np.sqrt(1-fraction)*x1)**2+tail));law=Law.build(a);crps=law.crps(c.rv_actual);out.append(dict(world=world,block=block,horizon=c.horizon,clock=c.clock,day=c.day,crps=crps))
        t=pd.DataFrame(out)
        for (h,clock),v in t.groupby(['horizon','clock']):
            old=cases[cases.horizon.eq(h)&cases.clock.eq(clock)&cases.model.eq('Gaussian_no_update')].set_index('day').reindex(v.day);rows.append(dict(world=world,block=block,horizon=h,clock=clock,arm='prefix_bridge',rv_crps=v.crps.mean(),parent_crps=old.rv_crps.mean(),gain=float(np.mean(old.rv_crps.to_numpy()-v.crps.to_numpy()))))
        if (world+1)%20==0:print('Conditional risk bridge worlds',world+1,'/99',flush=True)
    write('validation/risk-conditional-nulls.csv',pd.DataFrame(rows))

if __name__=='__main__':
    import sys
    dict(clocks=clocks,reliability=reliability,pooling=pooling,risk=risk)[sys.argv[1]]()
