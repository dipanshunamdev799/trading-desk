"""Registered band/semivariance/shape-target nulls, in addition to RV qualification.
No new forecasting model. Selection across tail sides and endpoint scores is
explicitly repeated rather than inferring a discovery from one favorable cell.
"""
from .common import *
from .models import *
from .fast_null import loss
from research.nifty_forecast_v29.nulls import causal_projection

def main(start=0,stop=99):
    z=np.load(OUT/'models/fit-designs.npz');days=z['days'];n=len(days);m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');base={};cache={}
    for parent in PARENTS:
        for j,day in enumerate(days):base[parent,j]=future(np.load(OUT/'parents'/f'{day}.npz')[parent])
        B=np.c_[m.prior_daily_return.reindex(days),m.trailing_sigma.reindex(days),np.log(np.maximum(np.array([np.mean(increments(base[parent,j])[:,:5,3]**2) for j in range(n)]),1e-12))]
        for clock in PRIMARY_CLOCKS:
            k=parent+'|'+clock;X=z[k+'|features'];IV=z[k+'|implied'];y=z[k+'|targets'];end=z[k+'|maturity'];decision=z[k+'|decision'];valid=z[k+'|valid'];train=[]
            for col in range(4):train.append([np.flatnonzero(valid&np.isfinite(y[:,col])&(end[:,col]<decision[j])&(days<d))[-252:] for j,d in enumerate(days)])
            pr,res,mask=causal_projection(np.c_[X,IV],B,train[0]);cache[parent,clock]=(y,valid,train,pr,res,mask)
    for world in range(start,stop):
        if (OUT/f'nulls-targets/world-{world:03d}.csv').exists():continue
        rng=np.random.default_rng(SEED+9000+world);bl=21 if world%2==0 else 42;parts=[np.arange(i,min(i+bl,n)) for i in range(0,n,bl)];perm=np.concatenate([parts[j] for j in rng.permutation(len(parts))]);rows=[]
        for (parent,clock),(y,valid,train,proj,res,mask) in cache.items():
            X=np.where(mask,proj+res[perm],np.nan)[:,:3];pred=np.zeros((n,4))
            for col in [0,1,3]:
                for j,tr in enumerate(train[col]):
                    if len(tr)<40 or not valid[j]:continue
                    A,q,_=transform(X[tr],X[j]);b=linear(A,y[tr,col],125);pred[j,col]=np.clip(.5*q@b,-.35 if col==1 else -.5,.35 if col==1 else .5)
            values={}
            for j,day in enumerate(days):
                if not valid[j]:continue
                i=m.index.get_loc(day);paths={}
                for arm in ['parent','asymmetry','term_tilt','conditional_shape','fixed_shape','random_shape']:
                    randomgamma=.25*np.tanh(pred[np.random.default_rng(SEED+i).integers(0,j),0]) if j>=40 else 0.
                    p,w,_=build(base[parent,j],arm,pred[j,0],pred[j,1],0.,pred[j,3],.5,randomgamma);paths[arm]=(p,w,increments(p)[:,:,3])
                for h in [5,21]:
                    if i+h>=len(m) or not ((pop.day==day)&(pop.horizon==h)).any():continue
                    rr=m.daily_log.iloc[i+1:i+h+1].to_numpy();actualend=float(np.expm1(rr.sum()))
                    for arm in ['parent','asymmetry']:
                        p,w,r=paths[arm]
                        for side in ['down','up']:
                            a=252*np.mean((np.minimum(r[:,:h],0) if side=='down' else np.maximum(r[:,:h],0))**2,axis=1);actual=252*np.mean((np.minimum(rr,0) if side=='down' else np.maximum(rr,0))**2);values.setdefault((h,arm,side+'_semivar_crps'),[]).append(loss(a,w,actual))
                    for arm in ['parent','term_tilt']:
                        p,w,r=paths[arm];val=0.
                        for a,b in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,21)]:
                            if b>h:continue
                            var=float(w@np.mean(r[:,a:b]**2,axis=1));true=float(np.mean(rr[a:b]**2));q=true/max(var,1e-12);val+=(b-a)/h*(q-np.log(max(q,1e-12))-1)
                        values.setdefault((h,arm,'band_qlike'),[]).append(val)
                    for arm in ['parent','conditional_shape','fixed_shape','random_shape']:
                        p,w,r=paths[arm];values.setdefault((h,arm,'endpoint_crps'),[]).append(loss(np.expm1(p[:,h-1,3]),w,actualend))
            for (h,arm,metric),v in values.items():rows.append(dict(world=world,parent=parent,clock=clock,horizon=h,model=arm,metric=metric,n=len(v),loss=float(np.mean(v))))
        write(f'nulls-targets/world-{world:03d}.csv',pd.DataFrame(rows))
        if (world+1)%10==0:print('Band/tail/shape target null worlds',world+1,flush=True)

if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='collect':write('validation/target-specific-nulls.csv',pd.concat([read_csv(OUT/f'nulls-targets/world-{i:03d}.csv') for i in range(99)],ignore_index=True))
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 0,int(sys.argv[2]) if len(sys.argv)>2 else 99)
