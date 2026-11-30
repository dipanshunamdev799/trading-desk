"""99 conditional refit/reselection worlds; upstream protected paths fixed."""
from .common import *
from .models import *
from research.nifty_forecast_v29.fit import transform,linear
from research.nifty_forecast_v29.nulls import causal_projection

def loss(a,w,y):
    ix=np.argsort(a);a=a[ix];w=w[ix];F=np.cumsum(w);return float(w@np.abs(a-y)-np.sum(w*a*(2*F-w-1)))
def primary_scores(base,delta,tilt,ivdelta,asym,rho,randomgamma,actual):
    from .fast_null import scores
    return scores(base,delta,tilt,ivdelta,asym,rho,randomgamma,actual)

def main():
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='collect':return collect()
    start=int(sys.argv[1]) if len(sys.argv)>1 else 0;stop=int(sys.argv[2]) if len(sys.argv)>2 else 99
    z=np.load(OUT/'models/fit-designs.npz');days=z['days'].tolist();m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');n=len(days);cache={};bases={}
    for parent in PARENTS:
        for j,d in enumerate(days):bases[parent,j]=future(np.load(OUT/'parents'/f'{d}.npz')[parent])[:,:,3]
        for clock in PRIMARY_CLOCKS:
            k=parent+'|'+clock;X=z[k+'|features'];IV=z[k+'|implied'];y=z[k+'|targets'];end=z[k+'|maturity'];decision=z[k+'|decision'];valid=z[k+'|valid'];rho=z[k+'|rho'];trains=[]
            for targetcol in range(4):trains.append([np.flatnonzero(valid&np.isfinite(y[:,targetcol])&(end[:,targetcol]<decision[j])&(np.array(days)<d))[-252:] for j,d in enumerate(days)])
            # Retainchronologicalcommonrisk context; shuffleonly residualnew-informationfeatures.
            B=np.c_[m.prior_daily_return.reindex(days),m.trailing_sigma.reindex(days),np.log(np.maximum(np.array([np.mean(np.diff(np.c_[np.zeros(1024),bases[parent,j][:,:5]],axis=1)**2) for j in range(n)]),1e-12))]
            combined=np.c_[X,IV];pred,res,mask=causal_projection(combined,B,trains[0]);cache[parent,clock]=(X,IV,y,end,valid,rho,trains,pred,res,mask)
    for world in range(start,stop):
        dest=OUT/f'nulls/world-{world:03d}.csv'
        if dest.exists():continue
        block=21 if world%2==0 else 42;rng=np.random.default_rng(SEED+9000+world);parts=[np.arange(i,min(i+block,n)) for i in range(0,n,block)];perm=np.concatenate([parts[j] for j in rng.permutation(len(parts))]);rows=[]
        for (parent,clock),(X,IV,y,end,valid,rho,trains,proj,res,mask) in cache.items():
            xx=np.where(mask,proj+res[perm],np.nan);pr=np.zeros((n,4))
            for col in range(4):
                design=xx[:,3:] if col==2 else xx[:,:3]
                for j,tr in enumerate(trains[col]):
                    if len(tr)<40 or not valid[j]:continue
                    A,q,_=transform(design[tr],design[j]);b=linear(A,y[tr,col],125);pr[j,col]=np.clip(.5*q@b,-.35 if col==1 else -.5,.35 if col==1 else .5)
            values={}
            for j,d in enumerate(days):
                if not valid[j]:continue
                i=m.index.get_loc(d);actual={}
                for h in [5,21]:
                    if i+h<len(m) and ((pop.day==d)&(pop.horizon==h)).any():actual[h]=float(np.sqrt(252*np.mean(m.daily_log.iloc[i+1:i+h+1].to_numpy()**2)))
                randomgamma=.25*np.tanh(pr[np.random.default_rng(SEED+i).integers(0,j),0]) if j>=40 else 0.
                scores=primary_scores(bases[parent,j],*pr[j],rho[j],randomgamma,actual)
                for (arm,h),value in scores.items():values.setdefault((arm,h),[]).append(value)
            for (arm,h),v in values.items():rows.append(dict(world=world,block=block,parent=parent,clock=clock,model=arm,horizon=h,n=len(v),rv_crps=float(np.mean(v))))
        write(f'nulls/world-{world:03d}.csv',pd.DataFrame(rows))
        if (world+1)%5==0:print('Future-risk refit/reselection worlds',world+1,'/99',flush=True)
    if start==0 and stop==99:collect()

def collect():
    tables=[read_csv(OUT/f'nulls/world-{i:03d}.csv') for i in range(99)];assert all(len(t)==80 for t in tables)
    allrows=pd.concat(tables,ignore_index=True);write('validation/conditional-refit-nulls.csv',allrows)
    save('validation/null-definition.json',dict(worlds=99,blocks=[21,42],refitted='Allfourregisteredheads/scalers perparent/clock; sharedcommon-date permutationofresidualnewinformation, actualselectionacrossallprimarychoices repeated downstream',fixed='ProtectedGaussian/IVstates, originalcommonrandompaths, observedlabels, maturity/availability, past-onlyrho; no claimfullupstreamre-estimation',scope='PrimaryC5/21at15:00/18:15; otherhorizonsandA/B areexploratory',conditional_rank='Notprobabilityofvalidity; notcumulativeV1–V30correction'))

if __name__=='__main__':main()
