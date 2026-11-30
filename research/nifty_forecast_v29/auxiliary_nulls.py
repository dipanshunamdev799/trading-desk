"""Primary5/21 lifetime and opening-continuation conditional refit worlds."""
from .common import *
from .data import daily,features,parents
from .fit import *
from .lifetimes import BASE,SIGNALS
from .nulls import permutation,causal_projection

def lifetime():
    if (OUT/'validation/lifetime-refit-nulls.csv').exists():raise RuntimeError('Preserve lifetime nulls')
    m=daily();n=len(m);r=m.daily_log.to_numpy();cache=[];rows=[];observed=read_csv(OUT/'lifetimes/cases.csv.gz')
    for clock in ['preauction_0855','1020']:
        f=features(clock).reindex(m.index);f['gift_z']=f.GIFT/f.trailing_sigma;valid=f.available.fillna(False).to_numpy(bool)
        names=[k for k in SIGNALS if clock!='preauction_0855' or k not in ['gap','trend','reversal','prefix_risk']];cols=[SIGNALS[k][0] for k in names];raw=f[cols].to_numpy();B=f[BASE].to_numpy()
        for h in [5,21]:
            pop=parents(h)[0].set_index('day')
            for kind,a in [('cumulative',0),('excluding_first',1)]:
                y=np.full(n,np.nan);v=np.full(n,np.nan)
                for i in range(1,n-h+1):y[i]=r[i+a:i+h].sum();v[i]=252*np.mean(r[i+a:i+h]**2)
                eligible=np.array([d in pop.index for d in m.index])&valid&np.isfinite(y);train=[]
                for i in range(n):
                    tr=np.arange(max(42,i-h-251),max(42,i-h+1));train.append(tr[np.isfinite(y[tr])&valid[tr]])
                pred,res,mask=causal_projection(raw,B,train)
                cache.append((clock,h,kind,names,B,raw,pred,res,mask,train,eligible,y,v))
    for world in range(99):
        perm,block=permutation(n,world)
        for clock,h,kind,names,B,raw,pred,res,mask,train,valid,y,v in cache:
            null=np.where(mask,pred+res[perm],np.nan);base=observed[observed.clock.eq(clock)&observed.horizon.eq(h)&observed.kind.eq(kind)&observed.signal.eq('baseline')]
            for j,name in enumerate(names):
                X=np.c_[B,null[:,j]];bs=[];qs=[];rs=[]
                for i in np.flatnonzero(valid):
                    tr=train[i]
                    if len(tr)<40:continue
                    A,q,_=transform(X[tr],X[i]);truth=(y[tr]>0).astype(float);freq=(truth.sum()+10)/(len(tr)+20);off=logit(freq);bc=logistic(A,truth,np.full(len(tr),off));p=expit(off+q@bc);bs.append((p-(y[i]>0))**2)
                    bv=linear(A,np.log(np.maximum(v[tr],1e-10)));err=np.log(np.maximum(v[tr],1e-10))-A@bv;pv=np.exp(np.clip(q@bv+.5*np.var(err),-20,5));ratio=v[i]/pv;qs.append(ratio-np.log(ratio)-1)
                rows.append(dict(world=world,block=block,clock=clock,horizon=h,kind=kind,signal=name,brier=float(np.mean(bs)),qlike=float(np.mean(qs)),brier_gain=float(base.brier.mean()-np.mean(bs)),qlike_gain=float(base.qlike.mean()-np.mean(qs))))
        if (world+1)%5==0:print('Lifetime primary refit worlds',world+1,'/99',flush=True)
    write('validation/lifetime-refit-nulls.csv',pd.DataFrame(rows))

def opening():
    if (OUT/'validation/opening-refit-nulls.csv').exists():raise RuntimeError('Preserve opening nulls')
    m=daily();n=len(m);s=read_csv(OUT/'database/opening-segments.csv').set_index('day');original=read_csv(OUT/'opening/continuation-cases.csv.gz');pop=set(parents(5)[0].day);rows=[];cache=[]
    for clock in LATE:
        f=features(clock).reindex(m.index);B=f[BASE].to_numpy();valid=f.available.fillna(False).to_numpy(bool)
        for target in ['remaining_regular','next_overnight','next_full_session']:
            y=np.log(m.close.to_numpy()/f.mark.to_numpy()) if target=='remaining_regular' else (s.overnight_next.to_numpy() if target=='next_overnight' else np.r_[m.daily_log.to_numpy()[1:],np.nan]);shift=0 if target=='remaining_regular' else 1
            for name in ['gap','first5','first15','first30','first60']:
                x=s[name].to_numpy();ok=valid&np.isfinite(x)
                if name!='gap':ok &= s[name+'_available_ns'].to_numpy()<=f.decision_ns.to_numpy()
                train=[]
                for i in range(n):
                    tr=np.arange(max(42,i-shift-252),max(42,i-shift));train.append(tr[ok[tr]&np.isfinite(y[tr])])
                pred,res,mask=causal_projection(x[:,None],B,train);evals=np.array([d in pop for d in m.index])&ok&np.isfinite(y);base=original[original.clock.eq(clock)&original.target_kind.eq(target)&original.signal.eq(name)].parent_mse.mean()
                if evals.sum():cache.append((clock,target,name,B,pred,res,mask,train,evals,y,base))
    for world in range(99):
        perm,block=permutation(n,world)
        for clock,target,name,B,pred,res,mask,train,evals,y,base in cache:
            x=np.where(mask,pred+res[perm],np.nan);X=np.c_[B,x];err=[]
            for i in np.flatnonzero(evals):
                tr=train[i]
                if len(tr)<40:continue
                A,q,_=transform(X[tr],X[i]);b=linear(A,y[tr]);err.append((q@b-y[i])**2)
            rows.append(dict(world=world,block=block,clock=clock,target_kind=target,signal=name,mse=float(np.mean(err)),parent_mse=base,gain=float(base-np.mean(err))))
        if (world+1)%10==0:print('Opening refit worlds',world+1,'/99',flush=True)
    write('validation/opening-refit-nulls.csv',pd.DataFrame(rows))

if __name__=='__main__':
    import sys
    dict(lifetime=lifetime,opening=opening)[sys.argv[1]]()
