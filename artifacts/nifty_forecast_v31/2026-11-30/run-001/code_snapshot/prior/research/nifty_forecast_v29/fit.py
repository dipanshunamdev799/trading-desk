"""Small fixed models, chronological transforms and explicit maturity sets."""
from .common import *
from scipy.special import expit,logit

def transform(x,q):
    x=np.asarray(x,float);q=np.asarray(q,float);cols=[];seen=set()
    for j in range(x.shape[1]):
        key=np.nan_to_num(x[:,j],nan=1e99).tobytes()
        if key not in seen and np.isfinite(x[:,j]).sum()>=12:cols.append(j);seen.add(key)
    x=x[:,cols];q=q[cols]
    c=np.nanmedian(x,axis=0) if len(cols) else np.empty(0);s=np.maximum(np.nanstd(x,axis=0),1e-6) if len(cols) else np.empty(0)
    z=np.clip((np.where(np.isfinite(x),x,c)-c)/s,-4,4);v=np.clip((np.where(np.isfinite(q),q,c)-c)/s,-4,4)
    return np.c_[np.ones(len(z)),z],np.r_[1.,v],dict(columns=cols,center=c,scale=s)
def logistic(A,y,offset,pen=10):
    b=np.zeros(A.shape[1]);eye=pen*np.eye(len(b))
    for _ in range(20):
        p=expit(offset+A@b);w=p*(1-p)+1e-9;step=np.linalg.solve((A*w[:,None]).T@A+eye,A.T@(y-p)-eye@b);b+=step
        if np.max(abs(step))<1e-8:break
    return b
def linear(A,y,pen=125):return np.linalg.solve(A.T@A+pen*np.eye(A.shape[1]),A.T@y)
def mature_sets(e,decision=None):
    issue=e.issue_ns.to_numpy(np.int64) if decision is None else np.asarray(decision,np.int64);end=e.mature_ns.to_numpy(np.int64);days=e.day.to_numpy()
    return [np.flatnonzero((end<issue[i])&(days<days[i]))[-252:] for i in range(len(e))]
def logit_series(p,y,x,train,states=False):
    p=np.asarray(p);off=logit(np.clip(p,1e-6,1-1e-6));out=p.copy();st=[]
    for i,tr in enumerate(train):
        if len(tr)<40:continue
        A,q,tf=transform(x[tr],x[i]);b=logistic(A,y[tr],off[tr]);out[i]=expit(off[i]+q@b)
        if states:st.append(dict(i=i,train=tr,parameters=b,transform=tf))
    return out,st
def linear_series(y,x,train,fallback=0.,pen=125,states=False):
    out=np.full(len(y),fallback,float);st=[]
    for i,tr in enumerate(train):
        tr=tr[np.isfinite(y[tr])]
        if len(tr)<40:continue
        A,q,tf=transform(x[tr],x[i]);b=linear(A,y[tr],pen);out[i]=q@b
        if states:st.append(dict(i=i,train=tr,parameters=b,transform=tf,residual_variance=float(np.var(y[tr]-A@b))))
    return out,st
