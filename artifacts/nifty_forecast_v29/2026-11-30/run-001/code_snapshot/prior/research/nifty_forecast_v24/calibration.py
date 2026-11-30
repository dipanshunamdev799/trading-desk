"""Low-complexity probability estimation with chronological inputs only."""
from scipy.special import expit,logit
from .common import *

def logistic_fit(p,y,mode='slope',x=None,w=None):
    p=np.clip(np.asarray(p,float),EPS,1-EPS)
    offset=logit(p)
    columns=[np.ones(len(p))]
    penalty=[.10]
    if mode!='intercept':
        columns.append(offset);penalty.append(.50)
    center=scale=None
    if x is not None:
        x=np.asarray(x,float)
        enough=np.isfinite(x).sum(axis=0)>=8
        center=np.zeros(x.shape[1]);scale=np.ones(x.shape[1])
        for j in np.flatnonzero(enough):
            center[j]=np.nanmedian(x[:,j]);scale[j]=max(np.nanstd(x[:,j]),1e-5)
        clean=np.where(np.isfinite(x),x,center)
        z=np.clip((clean-center)/scale,-4,4)
        for j in range(z.shape[1]):columns.append(z[:,j]);penalty.append(1.)
    a=np.column_stack(columns);reg=np.diag(penalty)
    weights=np.ones(len(a))/len(a) if w is None else np.asarray(w,float)/np.sum(w)
    # Coefficients are deviations from identity: logits = logit(p)+a*beta.
    beta=np.zeros(a.shape[1])
    for _ in range(12):
        q=expit(offset+a@beta)
        grad=a.T@(weights*(np.asarray(y,float)-q))-reg@beta
        hess=(a*(weights*q*(1-q))[:,None]).T@a+reg
        step=np.linalg.solve(hess,grad)
        beta+=step
        if max(abs(step))<1e-10:break
    return dict(beta=beta,mode=mode,center=center,scale=scale,training_n=len(a))

def logistic_predict(model,p,x=None):
    p=float(np.clip(p,EPS,1-EPS));offset=logit(p)
    a=[1.]
    if model['mode']!='intercept':a.append(offset)
    if model['center'] is not None:
        v=np.where(np.isfinite(x),x,model['center'])
        a.extend(np.clip((v-model['center'])/model['scale'],-4,4))
    return float(expit(offset+np.asarray(a)@model['beta']))

def block_weights(n,h,rng,draws=32):
    block=min(max(5,h),n)
    ids=(rng.integers(0,n,size=(draws,int(np.ceil(n/block)),1))+np.arange(block)[None,None,:])%n
    ids=ids.reshape(draws,-1)[:,:n]
    return np.array([np.bincount(z,minlength=n) for z in ids],float)

def auc(prob,y):
    # A mathematically identical sign mass may differ by 1e-16 after summing
    # differently represented laws. Preserve those ties for rank diagnostics.
    p=np.round(np.asarray(prob),12);b=np.asarray(y,bool)
    if not b.any() or b.all():return np.nan
    r=pd.Series(p).rank(method='average').to_numpy()
    return float((r[b].sum()-b.sum()*(b.sum()+1)/2)/(b.sum()*(~b).sum()))
