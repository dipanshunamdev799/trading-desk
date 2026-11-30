"""Algebraically equivalent close-only null scorer; no excursion materialization."""
import numpy as np
from functools import lru_cache
from .models import shape_weights,ARMS

def loss(a,w,y):
    ix=np.argsort(a);a=a[ix];w=w[ix];return float(w@np.abs(a-y)-np.sum(w*a*(2*np.cumsum(w)-w-1)))

def scores(levels,delta,tilt,ivdelta,asym,rho,randomgamma,actual):
    n=len(levels);r=np.diff(np.c_[np.zeros(n),levels],axis=1);k=np.arange(21);old=(levels[:,4]>0).astype(int)+2*(levels[:,20]>0);mass=np.bincount(old,minlength=4)/n;uni=np.full(n,1/n);out={};fake=None
    for arm in ARMS:
        if arm=='parent':continue
        if arm in ['conditional_shape','fixed_shape','random_shape']:
            if fake is None:fake=np.repeat(levels[:,:,None],4,axis=2)
            gamma=.25*np.tanh(delta) if arm=='conditional_shape' else (.25 if arm=='fixed_shape' else randomgamma);w,_=shape_weights(fake,gamma);rr=r
        else:
            spec={'future_scale':(delta,1,0,0),'term_tilt':(delta,1,tilt,0),'first_only':(delta,0,0,0),'fixed_decay':(delta,.5,0,0),'past_decay':(delta,rho,0,0),'implied_realized':(ivdelta,1,0,0),'asymmetry':(0,1,0,.15*np.tanh(asym))}[arm]
            d,rh,t,aa=spec;factor=np.exp(.5*d*rh**k+.5*t*(1-2*k/20));rr=r*factor[None,:]*np.exp(aa*np.where(r<0,1,-1));w=uni
            if arm not in ['future_scale','implied_realized']:
                code=(rr[:,:5].sum(axis=1)>0).astype(int)+2*(rr.sum(axis=1)>0);count=np.bincount(code,minlength=4)
                if np.any((mass>1e-12)&(count==0)):rr=r
                else:w=mass[code]/count[code]
        for h,y in actual.items():out[arm,h]=loss(np.sqrt(252*np.mean(rr[:,:h]**2,axis=1)),w,y)
    return out
