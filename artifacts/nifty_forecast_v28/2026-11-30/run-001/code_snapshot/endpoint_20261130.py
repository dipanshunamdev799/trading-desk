"""Chronological economic corrections to exact protected coherent endpoint laws."""
import json
import numpy as np,pandas as pd
from scipy.special import expit,logit
from .study_20261130 import *
from .database_20261130 import GROUPS,INTERACTIONS,BASE,GLOBAL,DOMESTIC,VOL
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import sign_projection,score

ARMS={'parent':[],'bias_slope':[],'global_only':GLOBAL,'domestic_only':DOMESTIC,'volatility_only':VOL,'common_controls':BASE,
      **{k:BASE+v for k,v in GROUPS.items()},**{k:BASE+GROUPS[g]+[v] for k,(g,v) in INTERACTIONS.items()},
      'economic_factor2':BASE+sorted(set(sum(GROUPS.values(),[]))),'economic_delayed5':BASE+sorted(set(sum(GROUPS.values(),[])))}
FAMILY=list(GROUPS)+list(INTERACTIONS)+['economic_factor2']


def parent_data(h):
    t=pd.read_csv(V26/'reproduction/endpoint-cases.csv.gz')
    name='V23_direction' if h==5 else 'V23_sign'
    e=t[t.horizon.eq(h)&t.model.eq(name)].sort_values('day').reset_index(drop=True)
    z=np.load(V26/'reproduction/endpoint-laws.npz');a,w,o=z['atoms'],z['weights'],z['offsets']
    laws=[Law(a[o[int(k)]:o[int(k)+1]],w[o[int(k)]:o[int(k)+1]]) for k in e.law]
    assert len(e)==(265 if h==5 else 217)
    return e,laws


def transform(train,current,factors=False):
    """Training-only standardization/imputation and exact duplicate removal."""
    x=np.asarray(train,float);v=np.asarray(current,float)
    unique=[];seen=set()
    for j in range(x.shape[1]):
        key=np.nan_to_num(x[:,j],nan=1e99).tobytes()
        if key not in seen and np.isfinite(x[:,j]).sum()>=12:unique.append(j);seen.add(key)
    x=x[:,unique];v=v[unique]
    if not len(unique):return np.empty((len(x),0)),np.empty(0),dict(indices=[])
    center=np.nanmedian(x,axis=0);scale=np.maximum(np.nanstd(x,axis=0),1e-6)
    z=np.clip((np.where(np.isfinite(x),x,center)-center)/scale,-4,4)
    q=np.clip((np.where(np.isfinite(v),v,center)-center)/scale,-4,4)
    info=dict(indices=unique,center=center,scale=scale)
    if factors:
        _,_,vt=np.linalg.svd(z,full_matrices=False);load=vt[:2].T
        z=z@load;q=q@load;info['loadings']=load
    return z,q,info


def fit_logit(Z,y,offset):
    b=np.zeros(Z.shape[1]);pen=np.eye(len(b))*10.
    for _ in range(25):
        p=expit(offset+Z@b);w=p*(1-p)+1e-9
        step=np.linalg.solve((Z*w[:,None]).T@Z+pen,Z.T@(y-p)-pen@b)
        b+=step
        if np.max(abs(step))<1e-8:break
    return b


def probabilities(e,F,arm,keep_states=False,exclude_training_month=None):
    p0=e.p.to_numpy();off=logit(np.clip(p0,1e-6,1-1e-6));y=e.actual.gt(0).to_numpy(float)
    mat=F.reindex(e.day)[ARMS[arm]].to_numpy(float) if ARMS[arm] else np.empty((len(e),0))
    if arm=='economic_delayed5':mat=F.shift(5).reindex(e.day)[ARMS[arm]].to_numpy(float)
    mature=e.mature_ns.to_numpy(np.int64);issued=e.issue_ns.to_numpy(np.int64)
    out=p0.copy();counts=np.zeros(len(e),int);states=[]
    for i in range(len(e)):
        tr=np.flatnonzero((mature<issued[i])&(issued<issued[i]))[-252:];counts[i]=len(tr)
        if exclude_training_month:
            start=exclude_training_month+'-01';end=(pd.Timestamp(start)+pd.offsets.MonthEnd()).strftime('%Y-%m-%d')
            tr=tr[~((e.day.iloc[tr].to_numpy()<=end)&(e.target.iloc[tr].to_numpy()>=start))]
            counts[i]=len(tr)
        if arm=='parent' or len(tr)<40:continue
        z,q,tf=transform(mat[tr],mat[i],arm=='economic_factor2')
        Z=np.c_[np.ones(len(tr)),off[tr],z]
        b=fit_logit(Z,y[tr],off[tr]);out[i]=expit(off[i]+np.r_[1.,off[i],q]@b)
        if keep_states:states.append(dict(day=e.day.iloc[i],arm=arm,training_days=e.day.iloc[tr].tolist(),latest_mature_ns=int(mature[tr].max()),parameters=b,transform=tf))
    return out,counts,states


def conditional_null(F,seed):
    """Preserve chronological common-market projection; block-permute only economic residuals."""
    rng=np.random.default_rng(SEED+1000+seed);out=F.copy()
    economic=sorted(set(sum(GROUPS.values(),[])+[q[1] for q in INTERACTIONS.values()])-set(BASE))
    common=F[BASE].to_numpy(float)
    blocks=[np.arange(i,min(i+5,len(F))) for i in range(0,len(F),5)]
    perm=np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
    for col in economic:
        a=F[col].to_numpy();pred=np.full(len(F),np.nan)
        for i in range(42,len(F)):
            tr=np.arange(max(0,i-126),i);tr=tr[np.isfinite(a[tr])]
            if len(tr)<30:continue
            z,q,_=transform(common[tr],common[i]);Z=np.c_[np.ones(len(tr)),z]
            b=np.linalg.solve(Z.T@Z+20*np.eye(Z.shape[1]),Z.T@a[tr]);pred[i]=np.r_[1.,q]@b
        err=a-pred
        # Keep missingness at its original date. For donors lacking finite residuals, use a past-only zero residual.
        shuffled=np.nan_to_num(err[perm],nan=0.)
        out[col]=np.where(np.isfinite(a),pred+shuffled,np.nan)
    return out


def main():
    if (OUT/'endpoints/cases.csv.gz').exists():raise RuntimeError('Preserve completed endpoint run')
    F=pd.read_csv(OUT/'database/features.csv',index_col=0)
    rows=[];states=[];parents=[];meta=[]
    for h in (5,21):
        e,laws=parent_data(h);offset=len(parents);parents+=laws
        for k,c in enumerate(e.itertuples()):meta.append(dict(day=c.day,horizon=h,parent_law=offset+k,parent_model='V23_direction' if h==5 else 'V23_sign'))
        for arm in ARMS:
            p,n,st=probabilities(e,F,arm,True)
            for item in st:item['horizon']=h
            states+=st
            for i,c in enumerate(e.itertuples()):
                law,note=sign_projection(laws[i],float(p[i])) if arm!='parent' else (laws[i],'unchanged exact parent')
                rows.append(dict(day=c.day,horizon=h,cohort=c.cohort,model=arm,kind='sign_projection',parameter=float(p[i]),parent_law=offset+i,n_train=int(n[i]),**score(law,float(c.actual),h)))
        # Joint log-location heads, including an ordinary bias correction control.
        y=np.log1p(e.actual.to_numpy())-np.array([float(l.weights@np.log1p(l.atoms)) for l in laws])
        for name,cols in [('location_bias',[]),('location_common',BASE),('location_economic',BASE+sorted(set(sum(GROUPS.values(),[]))))]:
            mat=F.reindex(e.day)[cols].to_numpy();mature=e.mature_ns.to_numpy(np.int64);issue=e.issue_ns.to_numpy(np.int64)
            for i,c in enumerate(e.itertuples()):
                tr=np.flatnonzero((mature<issue[i])&(issue<issue[i]))[-252:];delta=0.
                if len(tr)>=40:
                    z,q,tf=transform(mat[tr],mat[i]);Z=np.c_[np.ones(len(tr)),z]
                    b=np.linalg.solve(Z.T@Z+125*np.eye(Z.shape[1]),Z.T@y[tr]);delta=float(np.clip(.5*np.r_[1.,q]@b,-.02 if h==5 else -.05,.02 if h==5 else .05))
                law=Law.build(np.expm1(np.log1p(laws[i].atoms)+delta),laws[i].weights)
                rows.append(dict(day=c.day,horizon=h,cohort=c.cohort,model=name,kind='log_location',parameter=delta,parent_law=offset+i,n_train=len(tr),**score(law,float(c.actual),h)))
        print('Endpoint primary fits done',h,flush=True)
    write('endpoints/cases.csv.gz',pd.DataFrame(rows));write('endpoints/parent-index.csv',pd.DataFrame(meta));save('endpoints/fitted-states.json',states)
    sizes=[len(l.atoms) for l in parents]
    np.savez_compressed(target('endpoints/parent-laws.npz'),atoms=np.concatenate([l.atoms for l in parents]),weights=np.concatenate([l.weights for l in parents]),offsets=np.r_[0,np.cumsum(sizes)])
    save('endpoints/law-definition.json',dict(sign_projection='Exact sign KL projection on archived parent atoms; preserve within-sign shape and any zero mass. parameter=p_positive',log_location='atoms=expm1(log1p(parent_atoms)+parameter); original weights; parent_law indexes supplied npz',source_parent='V26 exact V23_direction h5 / V23_sign h21',all_metrics_same_complete_law=True))
    null=[]
    for seed in range(39):
        ff=conditional_null(F,seed)
        for h in (5,21):
            e,_=parent_data(h);truth=e.actual.gt(0).to_numpy()
            for arm in FAMILY:
                p,_,_=probabilities(e,ff,arm)
                null.append(dict(seed=seed,horizon=h,arm=arm,brier=float(np.mean((p-truth)**2))))
        if (seed+1)%5==0:print('Economic refit/reselection null',seed+1,'/39',flush=True)
    write('validation/economic-refit-nulls.csv',pd.DataFrame(null))
    # Invariance and future poisoning on actual fitted forecasts.
    sent=[]
    for h in (5,21):
        e,_=parent_data(h)
        base,_,_=probabilities(e,F,'oil_fx_interaction')
        for i in range(80,len(e),55):
            ff=F.copy();day=e.day.iloc[i];ff.loc[ff.index>day,:]=1e4
            pp,_,_=probabilities(e,ff,'oil_fx_interaction')
            sent.append(dict(day=day,horizon=h,abs_probability_change=float(abs(base[i]-pp[i]))))
    assert max(q['abs_probability_change'] for q in sent)==0
    X=np.arange(40*3,dtype=float).reshape(40,3);z,q,_=transform(X,X[-1]);zz,qq,_=transform(np.c_[X,X[:,0]],np.r_[X[-1],X[-1,0]])
    assert np.array_equal(z,zz) and np.array_equal(q,qq)
    save('validation/endpoint-sentinels.json',dict(future_rows=sent,exact_duplicate_removed=True,protocol_unchanged=True))


if __name__=='__main__':main()
