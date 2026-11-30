"""Risk allocation with a common parent total budget; no duplicated cumulative windows."""
from .engine import *

def inputs(d):
    z=np.load(OUT/'laws/HAR-atoms.npz');bands=np.load(OUT/'database/bands.npz')['qv'];idx=read(V34/'database/path-index.csv');lp=np.load(V34/'database/future-close-paths.npz')['logs'];cash=lp[idx.offset.to_numpy(int)+d.duration.to_numpy(int)];don=z['donors'];safe=np.maximum(don,0);dcash=cash[safe]*z['scale'][:,None];qv=bands[safe]*z['scale'][:,None,None]**2;har=qv.mean(axis=1);total=har.sum(axis=1);har=har/np.maximum(total[:,None],1e-16);H=d.duration.to_numpy();mins=d[[f'band_minutes{k}' for k in range(6)]].to_numpy();active=mins>0;rho=np.clip(np.mean(dcash**2,axis=1)/np.maximum(H*total,1e-16),0,1);floor=rho[:,None]*mins/H[:,None];actual=bands/np.maximum(bands.sum(axis=1)[:,None],1e-16);return bands,har,total,floor,active

def project(a,floor,active):
    if a.ndim==2:a=a[:,None,:]
    x=np.maximum(a-floor[:,None,:],0)*active[:,None,:];s=x.sum(axis=2,keepdims=True);fallback=active/active.sum(axis=1)[:,None];x=np.divide(x,np.maximum(s,1e-16));x=np.where(s>1e-16,x,fallback[:,None,:]);return floor[:,None,:]+(1-floor.sum(axis=1))[:,None,None]*x

def run(worlds,development=False):
    d=load();W=len(worlds);bands,har,total,floor,active=inputs(d);rawshare=bands/np.maximum(bands.sum(axis=1)[:,None],1e-16);P=mapping(d,worlds);Y=har[:,None,:]+(rawshare[P]-har[P]);Y=np.maximum(Y,0)*active[:,None,:];Y=Y/np.maximum(Y.sum(axis=2,keepdims=True),1e-16);Y[:,np.asarray(worlds)==0,:]=rawshare[:,None,:];pred={k:np.full_like(Y,np.nan) for k in ['HAR','flat','seasonal','recent5','volstate','conditional']};pred['HAR'][:]=har[:,None,:];mins=d[[f'band_minutes{k}' for k in range(6)]].to_numpy();pred['flat'][:]=mins[:,None,:]/d.duration.to_numpy()[:,None,None];states=[];keys=cells(d);dates=d.i.to_numpy();valid=d.parent_valid.to_numpy()&d.horizon.eq(0).to_numpy()&np.isfinite(total)&(total>0);actual=len(worlds)==1 and worlds[0]==0;stage='development' if development else ('actual' if actual else f'worlds-{worlds[0]:03}-{worlds[-1]+1:03}')
    for month,ii,jj in folds(d,development):
      ii=ii[valid[ii]];jj=jj[valid[jj]]
      if len(np.unique(dates[ii]))<40 or not len(jj):continue
      for key in keys.iloc[jj].unique():
        ks=jj[keys.iloc[jj].eq(key).to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()]
        for name,hs in [('seasonal',hist),('recent5',hist[-5:])]:pred[name][ks]=np.mean(Y[hs],axis=0)[None,:,:]
      for name,cs in [('volstate',VOL),('conditional',VOL+COMP+CONTEXT)]:
        X=d[cs].to_numpy(float);mu,res,st=fit_many(X[ii],(Y[ii]-har[ii,None,:]).reshape(len(ii),-1),dates[ii],X[jj]);pr=project(mu.reshape(len(jj),W,6)+har[jj,None,:],floor[jj],active[jj]);pred[name][jj]=pr;states.append(dict(month=month,model=name,worlds=worlds,columns=cs,training_case_ids=ii,**st))
      print('Timing',stage,month,flush=True)
    keep=np.arange(len(d)) if actual or development else np.flatnonzero(primary(d)&d.horizon.eq(0));np.savez_compressed(target('models/timing-'+stage+'.npz'),case_ids=keep,worlds=np.array(worlds),actual_shares=Y[keep],total_budget=total[keep],feasibility_floor=floor[keep],**{name:a[keep] for name,a in pred.items()});save('models/timing-'+stage+'-fits.json',states)
    if development:
      mask=primary(d).to_numpy()&d.day.le(DEV_END).to_numpy()&d.horizon.eq(0).to_numpy()&np.isfinite(pred['conditional'][:,0,:]).all(axis=1);values={}
      for k,a in pred.items():
        if k=='conditional':continue
        loss=((a[mask,0]-Y[mask,0])**2).sum(axis=1);values[k]=pd.Series(loss,index=d.day[mask]).groupby(level=0).mean().mean()
      best=min(values,key=values.get);save('timing-registration.json',dict(utc=now(),before_confirmation_timing_scoring=True,threshold=max(.001,.02*values[best]),development_losses=values,best_parent=best,bands=[0,5,15,30,60,120,'end'],endpoint_constraint='Cash endpoint preserved separately from officialclose reconciliation. Desired allocation projected to constant-drift plus per-band zero-sum residual family; original unprojected HARallocation remains a strong control.',budget='Same original V34HARpath expected remaining cashQV for every allocation; no risk-total credit.'))
    return d,pred,Y
if __name__=='__main__':
    import sys
    if sys.argv[1]=='development':run([0],True)
    elif sys.argv[1]=='actual':assert (OUT/'timing-registration.json').exists();run([0])
    else:run(list(range(int(sys.argv[1]),int(sys.argv[2]))))
