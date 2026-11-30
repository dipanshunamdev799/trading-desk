"""Explicit GIFT-only daily baseline and seven-history incremental controls, secondary."""
from .models import *
from .evaluate import block
def main():
    save('secondary/GIFT-only-registration.json',dict(utc=now(),status='Additional strong/simple benchmark and strict-observed GIFT7support sensitivity; no newcandidate selection',targets=TARGETS,clock='0855',comparisons='Latest eligible GIFT only versus eachhistoryhead on identical currently+historically observed support. Also directGIFTcentered fulldaily residual law.',limits='Exposed secondary; original candidate registration and99world family unchanged.'))
    x,y=data('0855');g=x.gift_latest.to_numpy();rows=[];laws=[];index=[]
    for key in ['gap','daily']:
      for i in np.flatnonzero(x.day.gt(DEV_END)&np.isfinite(g)):
        ii=indices(x,y,i,key);ii=ii[np.isfinite(g[ii])]
        if len(ii)<MIN_TRAIN:continue
        res=y[key].to_numpy()[ii]-g[ii];a=np.expm1(g[i]+np.quantile(res-np.median(res),Q));sc=score(a,np.expm1(y[key].iloc[i]),i);k=len(laws);laws.append(a);index.append(dict(law=k,day=x.day.iloc[i],target=key,training=ii));rows.append(dict(law=k,day=x.day.iloc[i],clock='0855',target=key,model='direct_latest_GIFT',n_train=len(ii),**sc))
    write('secondary/GIFT-only-daily-scores.csv.gz',pd.DataFrame(rows));np.savez_compressed(target('secondary/GIFT-only-daily-laws.npz'),atoms=np.stack(laws));save('secondary/GIFT-only-training.json',index);rows=[]
    for group in [k for k in GROUPS if k.startswith('gift7_')]:
      col=GROUPS[group][0];observed=np.isfinite(g)&x[col].notna().to_numpy()
      for key in TARGETS:
        for i in np.flatnonzero(x.day.gt(DEV_END)&observed):
          ii=indices(x,y,i,key);ii=ii[observed[ii]]
          if len(ii)<MIN_TRAIN:continue
          actual=y[key].iloc[i];risk=key.startswith('log');X=x[['gift_latest',col]].to_numpy(float)
          for model,cols in [('latest_only',[0]),('latest_plus_7',[0,1])]:
            mu,res,state=fit(X[ii][:,cols],y[key].to_numpy()[ii],X[i,cols]);law=atoms(mu,res,key);sc=score(law,np.exp(actual) if risk else np.expm1(actual),i);rows.append(dict(day=x.day.iloc[i],target=key,scheme=group,model=model,n_train=len(ii),primary_loss=(np.log(law.mean())-actual)**2 if risk else sc['brier'],**sc))
    t=pd.DataFrame(rows);write('secondary/GIFT7-strict-observed.csv.gz',t);out=[]
    for (key,scheme),q in t.groupby(['target','scheme']):
      b=q[q.model.eq('latest_only')];a=q[q.model.eq('latest_plus_7')];v=b.merge(a,on='day',suffixes=('_b','_a'));d=v.primary_loss_b-v.primary_loss_a;r=dict(target=key,scheme=scheme,n=len(v),baseline=v.primary_loss_b.mean(),candidate=v.primary_loss_a.mean(),gain=d.mean(),CRPS_gain=(v.crps_b-v.crps_a).mean())
      for k in [21,42]:r[f'lower{k}'],r[f'upper{k}']=block(d,k)
      out.append(r)
    write('evaluation/GIFT7-strict-increment.csv',pd.DataFrame(out));print('GIFT-only daily and strict7session benchmarks completed',flush=True)
def strong_controls():
    a=read(OUT/'secondary/GIFT7-strict-observed.csv.gz');a=a[a.model.eq('latest_plus_7')];base=read(OUT/'models/core-scores.csv.gz');base=base[base.clock.eq('0855')&base.day.gt(DEV_END)&base.model.isin(['control','price','HAR','raw_IV_mapped','Gaussian_EGARCH','Student_EGARCH'])];rows=[]
    for (key,scheme),s in a.groupby(['target','scheme']):
      for name,b in base[base.target.eq(key)].groupby('model'):
        q=s.merge(b,on='day',suffixes=('_a','_b'));d=q.primary_loss_b-q.primary_loss_a;r=dict(target=key,scheme=scheme,parent=name,n=len(q),candidate=q.primary_loss_a.mean(),parent_loss=q.primary_loss_b.mean(),gain=d.mean(),CRPS_gain=(q.crps_b-q.crps_a).mean())
        for k in [21,42]:r[f'lower{k}'],r[f'upper{k}']=block(d,k)
        rows.append(r)
    write('evaluation/GIFT7-strict-strong-parents.csv',pd.DataFrame(rows));print('Strict GIFT7 matched strong-parent checks complete',flush=True)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:strong_controls()
    else:main();strong_controls()
