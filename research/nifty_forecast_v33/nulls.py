"""Vectorized worlds: actual chronological screen, nomination, penalty and bounded candidate reselection.

The inputs and raw market transforms are conditional, not an upstream acquisition refit.
Target-dependent GIFT error/reliability features ARE reconstructed within every world.
World0 is exact actual-output verification; worlds1..99 use21/42-date blocks.
"""
from .models import *
from sklearn.tree import DecisionTreeRegressor

def permutation(n,w,days,regular):
    if not w:return np.arange(n)
    rng=np.random.default_rng(SEED+101*w);out=np.arange(n);block=21 if w%2 else 42
    strata=[np.flatnonzero(period&(np.arange(n)>0)&(regular==r)) for period in [days<=DEV_END,days>DEV_END] for r in [False,True]]
    for jj in strata:
      if not len(jj):continue
      chunks=[jj[k:k+block] for k in range(0,len(jj),block)];rng.shuffle(chunks);out[jj]=np.concatenate(chunks)
    return out

def feature_worlds(x,yn):
    W=len(yn);arr={c:np.broadcast_to(x[c].to_numpy(float),(W,len(x))).copy() for c in set(PRICE+GIFT+PREFIX+[q for v in GROUPS.values() for q in v]) if c in x}
    g=x.gift_latest.to_numpy();err=yn[:,:,0]-g[None,:]
    E=pd.DataFrame(err.T);arr['gift_past_bias']=E.shift().rolling(42,min_periods=10).median().to_numpy().T;arr['gift_past_divergence']=E.shift().to_numpy().T
    R=1/E.abs().shift().rolling(42,min_periods=10).mean().clip(lower=.0005)
    numerator=(R.mul(g,axis=0)).shift().rolling(7,min_periods=7).sum();denominator=R.shift().rolling(7,min_periods=7).sum();arr['gift7_reliability']=(numerator/denominator).to_numpy().T
    return arr

def deduplicate(z,good):
    rz=np.round(z,10)
    for w in range(len(z)):
      seen=set()
      for j in range(z.shape[2]):
        if not good[w,j]:continue
        k=rz[w,:,j].tobytes()
        if k in seen:good[w,j]=False
        else:seen.add(k)
    return good

def bdesign(a,test):
    # Inactive constant/missing columns are exactly zero, equivalent to scalar active-column deletion.
    finite=np.isfinite(a);count=finite.sum(axis=1);med=np.nanmedian(a,axis=1);med=np.nan_to_num(med);filled=np.where(finite,a,med[:,None,:]);center=filled.mean(axis=1);sd=filled.std(axis=1)
    good=(count>=max(8,int(a.shape[1]*.15)))&(sd>=1e-12);sd=np.where(good,sd,1);z=np.where(good[:,None,:],(filled-center[:,None,:])/sd[:,None,:],0)
    good=deduplicate(z,good);z=np.where(good[:,None,:],z,0)
    tz=np.where(good,(np.where(np.isfinite(test),test,med)-center)/sd,0)
    return np.concatenate([np.ones((len(a),a.shape[1],1)),np.clip(z,-5,5)],axis=2),np.c_[np.ones(len(a)),np.clip(tz,-5,5)]

def bridge(a,y,test,penalty):
    X,T=bdesign(a,test);D=X.shape[2];XX=np.einsum('wnd,wne->wde',X,X,optimize=True);rhs=np.einsum('wnd,wn->wd',X,y,optimize=True);reg=np.diag([0.]+[penalty]*(D-1))
    b=np.linalg.solve(XX+reg[None,:,:],rhs[:,:,None])[:,:,0];mu=np.einsum('wnd,wd->wn',X,b,optimize=True);v=np.sum(T*b,axis=1);return v,mu,X,T

def bfit_reference(a,y,test,tree=False):
    cut=max(32,int(a.shape[1]*.8));stop=cut-1;val=[];W=len(a)
    if a.shape[1]-cut>=8:
      for pp in PENALTIES:
        # Validation matrices must use training-only scale; bdesign accepts a flattened test via repeated rows.
        tr=a[:,:stop,:];st=[];pred=[]
        finite=np.isfinite(tr);med=np.nanmedian(tr,axis=1);med=np.nan_to_num(med);filled=np.where(finite,tr,med[:,None,:]);center=filled.mean(axis=1);sd=filled.std(axis=1);good=(finite.sum(axis=1)>=max(8,int(stop*.15)))&(sd>=1e-12);sd=np.where(good,sd,1)
        z=np.where(good[:,None,:],(filled-center[:,None,:])/sd[:,None,:],0)
        good=deduplicate(z,good);z=np.where(good[:,None,:],z,0)
        X=np.concatenate([np.ones((W,stop,1)),np.clip(z,-5,5)],axis=2);zv=np.where(good[:,None,:],(np.where(np.isfinite(a[:,cut:,:]),a[:,cut:,:],med[:,None,:])-center[:,None,:])/sd[:,None,:],0);V=np.concatenate([np.ones((W,a.shape[1]-cut,1)),np.clip(zv,-5,5)],axis=2)
        XX=np.einsum('wnd,wne->wde',X,X,optimize=True);rhs=np.einsum('wnd,wn->wd',X,y[:,:stop],optimize=True);reg=np.diag([0.]+[pp]*(X.shape[2]-1));b=np.linalg.solve(XX+reg[None,:,:],rhs[:,:,None])[:,:,0];pr=np.einsum('wnd,wd->wn',V,b,optimize=True);val.append(np.mean((y[:,cut:]-pr)**2,axis=1))
      choose=np.asarray(val).argmin(axis=0);vl=np.asarray(val).min(axis=0)
    else:choose=np.ones(W,int);vl=None
    results=[bridge(a,y,test,pp) for pp in PENALTIES];v=np.stack([z[0] for z in results])[choose,np.arange(W)];mu=np.stack([z[1] for z in results])[choose,np.arange(W)];X,T=results[0][2:]
    if tree:
      for w in range(W):
        active=np.std(X[w,:,1:],axis=0)>1e-12
        if active.any():
          z=X[w,:,1:][:,active];tr=DecisionTreeRegressor(max_depth=2,min_samples_leaf=max(20,a.shape[1]//6),random_state=SEED);tr.fit(z,y[w]);v[w]=.5*v[w]+.5*tr.predict(T[w,1:][active][None,:])[0];mu[w]=.5*mu[w]+.5*tr.predict(z)
    res=y-mu
    if vl is not None:res*=np.clip(np.sqrt(vl/np.maximum(np.mean(res*res,axis=1),1e-12)),1,2)[:,None]
    aq=v[:,None]+np.quantile(res,Q,axis=1).T
    return aq

def bnormalize(a):
    finite=np.isfinite(a);med=np.nan_to_num(np.nanmedian(a,axis=1));filled=np.where(finite,a,med[:,None,:]);center=filled.mean(axis=1);sd=filled.std(axis=1);good=(finite.sum(axis=1)>=max(8,int(a.shape[1]*.15)))&(sd>=1e-12);sd=np.where(good,sd,1)
    z=np.where(good[:,None,:],(filled-center[:,None,:])/sd[:,None,:],0);good=deduplicate(z,good);z=np.where(good[:,None,:],z,0);X=np.concatenate([np.ones((len(a),a.shape[1],1)),np.clip(z,-5,5)],axis=2)
    return X,(med,center,sd,good)
def btransform(a,st):
    med,center,sd,good=st
    if a.ndim==2:z=np.where(good,(np.where(np.isfinite(a),a,med)-center)/sd,0);return np.c_[np.ones(len(a)),np.clip(z,-5,5)]
    z=np.where(good[:,None,:],(np.where(np.isfinite(a),a,med[:,None,:])-center[:,None,:])/sd[:,None,:],0);return np.concatenate([np.ones((len(a),a.shape[1],1)),np.clip(z,-5,5)],axis=2)
def bsolve(X,y):
    XX=X.transpose(0,2,1)@X;rhs=X.transpose(0,2,1)@y[:,:,None];D=X.shape[2];out=[]
    for pp in PENALTIES:
      reg=np.diag([0.]+[pp]*(D-1));out.append(np.linalg.solve(XX+reg[None,:,:],rhs)[:,:,0])
    return np.stack(out)
def bfit(a,y,test,tree=False):
    W=len(a);cut=max(32,int(a.shape[1]*.8));stop=cut-1;vl=None
    if a.shape[1]-cut>=8:
      inner,st=bnormalize(a[:,:stop,:]);V=btransform(a[:,cut:,:],st);coef=bsolve(inner,y[:,:stop]);pred=np.einsum('wnd,pwd->pwn',V,coef,optimize=True);val=np.mean((y[None,:,cut:]-pred)**2,axis=2);choose=val.argmin(axis=0);vl=val.min(axis=0)
    else:choose=np.ones(W,int)
    X,st=bnormalize(a);T=btransform(test,st);coef=bsolve(X,y)[choose,np.arange(W)];mu=np.sum(X*coef[:,None,:],axis=2);v=np.sum(T*coef,axis=1)
    if tree:
      for w in range(W):
        active=np.std(X[w,:,1:],axis=0)>1e-12
        if active.any():
          A=X[w,:,1:][:,active];tr=DecisionTreeRegressor(max_depth=2,min_samples_leaf=max(20,a.shape[1]//6),random_state=SEED);tr.fit(A,y[w]);v[w]=.5*v[w]+.5*tr.predict(T[w,1:][active][None,:])[0];mu[w]=.5*mu[w]+.5*tr.predict(A)
    res=y-mu
    if vl is not None:res*=np.clip(np.sqrt(vl/np.maximum(np.mean(res*res,axis=1),1e-12)),1,2)[:,None]
    return v[:,None]+np.quantile(res,Q,axis=1).T

def losses(a,y,key):
    if key in ['logrv','logrange','suffix_logrv']:return (np.log(np.exp(np.clip(a,-25,1)).mean(axis=1))-y)**2
    return ((a>0).mean(axis=1)-(y>0))**2

def run(start,stop):
    worlds=np.arange(start,stop);W=len(worlds);reg=json.loads((OUT/'candidate-registration.json').read_text());x,y=data('0855');days=x.day.to_numpy();perms=[permutation(len(x),int(w),days,x.regular_grid.to_numpy()) for w in worlds];Y=y[TARGETS].to_numpy();yn=np.stack([Y[p] for p in perms]);features=feature_worlds(x,yn);basecols=columns(x);nominated={};devscores=[];results=[]
    def mats(ff,cols,ii,i):return np.stack([ff[c][:,ii] for c in cols],axis=2),np.stack([ff[c][:,i] for c in cols],axis=1)
    for k,key in enumerate(TARGETS):
      accum={g:np.zeros(W) for g in ['control']+list(GROUPS)};counts=0
      for i in np.flatnonzero((days<=DEV_END)&x.eligible.to_numpy()):
        ii=indices(x,y,i,key)
        if len(ii)<MIN_TRAIN:continue
        ty=yn[:,ii,k];counts+=1
        for g in accum:
          cols=basecols if g=='control' else columns(x,[g]);a,t=mats(features,cols,ii,i);law=bfit(a,ty,t);accum[g]+=losses(law,yn[:,i,k],key)
      gains=np.stack([accum['control']-accum[g] for g in GROUPS],axis=1)/counts;order=np.argsort(-gains,axis=1);names=list(GROUPS);chosen=[]
      for w in range(W):chosen.append([names[j] for j in order[w,:3] if gains[w,j]>0])
      nominated[key]=chosen
      for w,world in enumerate(worlds):
        for g,v in accum.items():devscores.append(dict(world=int(world),target=key,group=g,n=counts,loss=v[w]/counts))
      print('nulls',start,stop,'screen',key,flush=True)
    # Separate sets perworld are batched by identical nominations; selection itself uses development only.
    for c in CORE:
      xx,yy=data(c);yy=yframe(xx,yy);yn0=np.stack([yy[TARGETS].to_numpy()[p] for p in perms]);ff=feature_worlds(xx,yn0)
      for key in keys(c):
        pk=parent_key(key);k=TARGETS.index(pk)
        if key=='remaining':target=np.stack([yy.remaining.to_numpy()[p] for p in perms])
        elif key=='suffix_logrv':target=np.stack([yy.suffix_logrv.to_numpy()[p] for p in perms])
        elif c in INTRA and key=='daily':
          target=np.stack([np.where(np.isfinite(yy.remaining),xx.prefix_move.to_numpy()+yy.remaining.to_numpy()[p],yn0[w,:,k]) for w,p in enumerate(perms)])
          if start==0:target[0]=yy.daily.to_numpy() # exact archived arithmetic avoids tree response ties from roundoff
        else:target=yn0[:,:,k]
        losses_all={m:[] for m in ['control','selected_ridge','selected_tree','best_single','equal_pool']};ns=[]
        for i in np.flatnonzero((days>DEV_END)&xx.eligible.to_numpy()&np.isfinite(yy[key].to_numpy())):
          ii=indices(xx,yy,i,key);ii=ii[np.isfinite(target[:,ii]).all(axis=0)]
          if len(ii)<MIN_TRAIN:continue
          cols=columns(xx);a,t=mats(ff,cols,ii,i);base=bfit(a,target[:,ii],t);laws={'control':base};sel=np.empty_like(base);tree=np.empty_like(base);single=np.empty_like(base)
          groupsets={tuple(g) for g in nominated[pk]}
          for gs in groupsets:
            ww=np.array([j for j,g in enumerate(nominated[pk]) if tuple(g)==gs]);col=columns(xx,list(gs));a,t=mats(ff,col,ii,i);sel[ww]=bfit(a[ww],target[ww][:,ii],t[ww]);tree[ww]=bfit(a[ww],target[ww][:,ii],t[ww],tree=True)
            col=columns(xx,list(gs[:1]));a,t=mats(ff,col,ii,i);single[ww]=bfit(a[ww],target[ww][:,ii],t[ww])
          laws.update(selected_ridge=sel,selected_tree=tree,best_single=single,equal_pool=np.c_[base,sel])
          for name,law in laws.items():losses_all[name].append(losses(law,target[:,i],key))
          ns.append(i)
        for w,world in enumerate(worlds):
          bl=np.asarray(losses_all['control'])[:,w]
          for name in ['selected_ridge','selected_tree','best_single','equal_pool']:
            vl=np.asarray(losses_all[name])[:,w];gain=float(np.mean(bl-vl));sc=reg['thresholds'][pk]
            results.append(dict(world=int(world),clock=c,target=key,model=name,n=len(bl),control_loss=bl.mean(),loss=vl.mean(),gain=gain,normalized_gain=gain/max(sc,1e-12),nominated='|'.join(nominated[pk][w])))
        print('nulls',start,stop,'confirm',c,key,flush=True)
    write(f'nulls/worlds-{start:03}-{stop:03}.csv',pd.DataFrame(results));write(f'nulls/development-{start:03}-{stop:03}.csv',pd.DataFrame(devscores));print('null batch complete',start,stop,flush=True)

def collect():
    a=pd.concat([read(p) for p in sorted((OUT/'nulls').glob('worlds-*.csv'))],ignore_index=True);assert set(a.world)==set(range(100));assert not a.duplicated(['world','clock','target','model']).any()
    dev=pd.concat([read(p) for p in sorted((OUT/'nulls').glob('development-*.csv'))],ignore_index=True);write('nulls/all-development.csv',dev)
    thresholds={}
    for r in dev[dev.group.eq('control')].itertuples():thresholds[(r.world,r.target)]=.02*r.loss if r.target.startswith('log') else max(.0025,.01*r.loss)
    a['frozen_development_normalized_gain']=a.normalized_gain
    a['world_development_threshold']=[thresholds[(r.world,parent_key(r.target))] for r in a.itertuples()]
    a['normalized_gain']=a.gain/a.world_development_threshold;write('nulls/all-worlds.csv',a)
    peaks=a.groupby('world').normalized_gain.max();rows=[]
    for r in a[a.world.eq(0)].itertuples():
      same=a[(a.clock==r.clock)&(a.target==r.target)&(a.model==r.model)&a.world.gt(0)];rows.append(dict(clock=r.clock,target=r.target,model=r.model,gain=r.gain,normalized_gain=r.normalized_gain,individual_p=(1+(same.gain>=r.gain-1e-12).sum())/100,family_max_p=(1+(peaks.loc[1:]>=r.normalized_gain-1e-12).sum())/100))
    write('nulls/selection-ranks.csv',pd.DataFrame(rows));save('nulls/receipt.json',dict(worlds=99,actual_world=0,block_lengths=[21,42],full_within_registered_selection=True,upstream_conditional=['authentic source transformations','source availability rules','archived protected references','monthly GARCHparentstates'],recomputed=['GIFT matured residual bias and reliability','developmentgroup screen','top3positive groupnomination','allorigin nested penalties','past normalization','tree/ridge/equalpool/bestsingle comparison'],limitations='Conditional outcome-permutation worlds do not reconstruct a physically coherent global market or new rawsource-vintage paths. Full-range nulls conditional on actual prefix; not a joint market generator.'))
if __name__=='__main__':
    import sys
    if sys.argv[1]=='collect':collect()
    else:run(int(sys.argv[1]),int(sys.argv[2]))
