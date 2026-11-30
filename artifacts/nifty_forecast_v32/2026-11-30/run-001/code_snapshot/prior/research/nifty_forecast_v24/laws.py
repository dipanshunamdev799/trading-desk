"""Exact laws with explicit zero-mass and feasibility handling."""
from scipy.optimize import brentq
from scipy.special import expit, logit, logsumexp
from research.nifty_forecast_v23.laws import Law, mix, logshape, metrics as old_metrics
from .common import *

def score(law, actual, h):
    result=old_metrics(law,actual,h)
    p=np.clip(result['p'],EPS,1-EPS)
    result['log_loss']=float(-np.log(p if actual>0 else 1-p))
    result['magnitude_mae']=abs(float(law.weights@abs(law.atoms))-abs(actual))
    return result

def sign_projection(law,positive):
    x,w=law.atoms,law.weights
    pos,neg,zero=x>0,x<0,x==0
    p0=float(w[zero].sum());qp=float(w[pos].sum());qn=float(w[neg].sum())
    if positive < -1e-12 or positive > 1-p0+1e-12:
        return law,'infeasible requested mass with preserved zero atom'
    positive=float(np.clip(positive,0,1-p0));negative=1-p0-positive
    if (positive>1e-12 and qp<=0) or (negative>1e-12 and qn<=0):
        return law,'infeasible missing sign support; unchanged fallback'
    a=w.copy()
    if qp>0:a[pos]*=positive/qp
    if qn>0:a[neg]*=negative/qn
    return Law.build(x,a),'exact sign KL projection with zero mass preserved'

def shape_map(donor,parent,mode='median_idr'):
    values=np.log1p(donor.atoms)
    baseline=np.log1p(parent.atoms)
    if mode=='median_idr':
        dm,ds,_=logshape(donor);pm,ps,_=logshape(parent)
        donor_quantiles=donor.quantiles([.1,.9]);parent_quantiles=parent.quantiles([.1,.9])
        if donor_quantiles[1]-donor_quantiles[0]<1e-12 and parent_quantiles[1]-parent_quantiles[0]>1e-12:
            raise ValueError('Infeasible nonzero interdecile width from degenerate donor')
        return Law(np.expm1(np.clip(pm+(values-dm)*ps/max(ds,1e-8),-5,2.5)),donor.weights.copy())
    dm=float(donor.weights@donor.atoms);pm=float(parent.weights@parent.atoms)
    ds=np.sqrt(donor.weights@(donor.atoms-dm)**2);ps=np.sqrt(parent.weights@(parent.atoms-pm)**2)
    if ds<1e-12 and ps>1e-12:raise ValueError('Infeasible nonzero variance from degenerate donor')
    mapped=pm+(donor.atoms-dm)*ps/max(ds,1e-8)
    if (mapped<=-1).any():raise ValueError('Infeasible arithmetic moment mapping on return support')
    return Law(mapped,donor.weights.copy())

def mean_preserving_sign(law,p):
    """I-projection under sign and arithmetic-mean constraints; report infeasibility."""
    x,w=law.atoms,law.weights
    zp=float(w[x==0].sum());positive=x>0;negative=x<0
    target=float(w@x);pn=1-zp-p
    if p<0 or pn<0 or not positive.any() or not negative.any():
        return law,'infeasible support'
    lower=p*x[positive].min()+pn*x[negative].min()
    upper=p*x[positive].max()+pn*x[negative].max()
    if not lower-1e-12<=target<=upper+1e-12:
        return law,'infeasible sign/mean convex hull'
    scale=max(np.sqrt(w@(x-target)**2),.001)
    def candidate(b):
        result=np.zeros(len(w));result[x==0]=w[x==0]
        for use,mass in [(positive,p),(negative,pn)]:
            logw=np.log(w[use])+b*x[use]/scale
            result[use]=mass*np.exp(logw-logsumexp(logw))
        return result
    fun=lambda b:float(candidate(b)@x-target)
    if fun(-500)*fun(500)>0:return law,'infeasible finite tilt bracket'
    b=brentq(fun,-500,500,xtol=1e-12)
    value=Law.build(x,candidate(b))
    assert abs(value.weights@value.atoms-target)<2e-10 and abs(value.positive()-p)<1e-10
    return value,'exact feasible sign plus arithmetic-mean I-projection'

def store(name,laws):
    sizes=np.array([len(a.atoms) for a in laws])
    np.savez_compressed(OUT/name,atoms=np.concatenate([a.atoms for a in laws]),weights=np.concatenate([a.weights for a in laws]),offsets=np.r_[0,np.cumsum(sizes)])

def load(name,root=OUT):
    with np.load(root/name,allow_pickle=False) as archive:
        return tuple(archive[k] for k in ['atoms','weights','offsets'])

def piece(book,i):
    a,w,o=book
    return Law.build(a[o[i]:o[i+1]],w[o[i]:o[i+1]])
