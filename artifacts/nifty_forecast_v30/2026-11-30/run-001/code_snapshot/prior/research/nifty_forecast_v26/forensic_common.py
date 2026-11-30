"""V26-owned forensic outputs; predecessor laws and code remain read-only."""
from pathlib import Path
import json,hashlib,datetime as dt
import numpy as np
import pandas as pd
from . import common as _common
ROOT,OUT,V25,V24=_common.ROOT,_common.OUT,_common.V25,_common.V24
V22=ROOT/'artifacts/nifty_forecast_v22/2026-11-26/run-001'
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score
from research.nifty_forecast_v24.evidence import block_intervals

def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def clean(v):
    if isinstance(v,dict):return {str(k):clean(a) for k,a in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(x) for x in v]
    if isinstance(v,(float,np.floating)) and not np.isfinite(v):return None
    if isinstance(v,np.generic):return v.item()
    return v
def save(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(clean(value),indent=2,allow_nan=False),encoding='utf-8')
def write(name,frame):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);frame.to_csv(p,index=False)
def store(name,laws):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);sizes=np.array([len(l.atoms) for l in laws]);np.savez_compressed(p,atoms=np.concatenate([l.atoms for l in laws]),weights=np.concatenate([l.weights for l in laws]),offsets=np.r_[0,np.cumsum(sizes)])
def loadbook(path):
    with np.load(path) as z:return tuple(z[k] for k in ['atoms','weights','offsets'])
def piece(book,i):
    a,w,o=book;return Law(a[o[i]:o[i+1]],w[o[i]:o[i+1]])
def cdf_crps(law,y):
    x,w=law.atoms,law.weights;grid=np.sort(np.r_[x,y]);ix=np.searchsorted(x,grid[:-1],side='right');f=np.r_[0.,np.cumsum(w)][ix]
    return float(np.diff(grid)@np.square(f-(grid[:-1]>=y)))
def md(f,cols=None,digits=9):
    f=f if cols is None else f[cols]
    def v(x):return '—' if pd.isna(x) else f'{x:.{digits}f}' if isinstance(x,(float,np.floating)) else str(x)
    return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(v(x) for x in r)+' |' for r in f.itertuples(index=False,name=None))+'\n'

def geometry(p):
    """Scale,shape and timing summaries, using only observable daily OHLC order."""
    p=np.asarray(p,float);n,h,_=p.shape;close=np.c_[np.zeros(n),p[:,:,3]];r=np.diff(close,axis=1);gap=p[:,:,0]-close[:,:-1]
    sumsq=np.square(r).sum(axis=1);vol=np.sqrt(sumsq);variation=abs(r).sum(axis=1);signed=r.sum(axis=1);den=np.maximum(vol,1e-12)
    high=p[:,:,1].max(axis=1);low=p[:,:,2].min(axis=1);logrange=high-low
    ddlog=np.max(np.maximum.accumulate(close,axis=1)-close,axis=1)
    rec=np.max(close-np.minimum.accumulate(close,axis=1),axis=1)
    ratio=np.divide(np.square(r),sumsq[:,None],out=np.zeros_like(r),where=sumsq[:,None]>0)
    signs=np.sign(r);streak=np.ones(n,int);longest=np.ones(n,int)
    for k in range(1,h):streak=np.where((signs[:,k]==signs[:,k-1])&(signs[:,k]!=0),streak+1,1);longest=np.maximum(longest,streak)
    return dict(terminal=np.expm1(signed),rv=vol*np.sqrt(252/h),range=np.exp(high)-np.exp(low),drawdown=1-np.exp(-ddlog),path_high=np.expm1(high),path_low=np.expm1(low),
        log_range=logrange,range_normalized=logrange/den,drawdown_normalized=ddlog/den,recovery_normalized=rec/den,efficiency=np.divide(abs(signed),variation,out=np.zeros(n),where=variation>0),signed_efficiency=np.divide(signed,variation,out=np.zeros(n),where=variation>0),
        positive_fraction=(r>0).mean(axis=1),sign_persistence=(signs[:,1:]==signs[:,:-1]).mean(axis=1),sign_changes=(signs[:,1:]!=signs[:,:-1]).sum(axis=1),longest_run=longest,
        variance_concentration=(ratio*ratio).sum(axis=1),largest_variance_share=ratio.max(axis=1),overnight_total_variance_ratio=np.divide(np.square(gap).sum(axis=1),sumsq,out=np.zeros(n),where=sumsq>0),
        range_midpoint_relative_to_origin=(high+low)/np.maximum(logrange,1e-12),max_high_session=p[:,:,1].argmax(axis=1)+1,min_low_session=p[:,:,2].argmin(axis=1)+1,time_above_origin=(p[:,:,3]>0).mean(axis=1),path_variation=variation)

def path_scores(path,actual,h,trailing,weights=None):
    g=geometry(path);a={k:v[0] for k,v in geometry(actual).items()};w=np.full(len(path),1/len(path)) if weights is None else np.asarray(weights,float)/np.sum(weights);out={}
    for key in g:
        law=Law.build(g[key],w);mean=law.moments()[0];q=law.quantiles([.1,.9]);out[key+'_mean']=mean;out[key+'_crps']=law.crps(a[key]);out[key+'_mae']=abs(mean-a[key]);out[key+'_width80']=q[1]-q[0];out[key+'_cover80']=int(q[0]<=a[key]<=q[1]);out[key+'_actual']=a[key]
    for name,condition,event in [('expansion',g['rv']>1.25*trailing,a['rv']>1.25*trailing),('contraction',g['rv']<.8*trailing,a['rv']<.8*trailing)]:
        prob=float(w@condition);out[name+'_p']=prob;out[name+'_actual']=bool(event);out[name+'_brier']=(prob-event)**2
    q=(a['rv']/max(out['rv_mean'],1e-6))**2;out['variance_qlike']=q-np.log(q)-1
    return out
