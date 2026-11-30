"""Chronological conditional path geometry; full sampled laws, no future labels."""
from scipy.special import softmax
from .common import *
from .database import eligible,GROUPS
from .geometry import describe,localize,accumulate,TILT
from research.nifty_forecast_v25.models import ridge_fit,apply

ARMS=['historical_raw','unconditional_joint','volatility_joint','momentum_joint','positioning_joint','breadth_joint','joint_joint','geometry_tilt','independent_scale_shape','fixed_scale_shape','independent_days','temporally_shuffled']

def kernel(x,q,columns):
    m=ridge_fit(x[:,columns],np.zeros(len(x)));z=x[:,columns][:,m['indices']];v=q[columns][m['indices']]
    a=np.clip((np.where(np.isfinite(z),z,m['center'])-m['center'])/m['scale'],-4,4);b=np.clip((np.where(np.isfinite(v),v,m['center'])-m['center'])/m['scale'],-4,4)
    distance=np.mean((a-b)**2,axis=1) if a.shape[1] else np.zeros(len(x));w=.5/len(x)+.5*softmax(-.5*distance)
    return w,dict(columns=columns,transform=m,query=v,distance=distance)

def fit_weights(d,i):
    tr=eligible(d,i)
    if len(tr)<34:raise ValueError('Insufficient fully matured geometry labels')
    x=d['x'][tr];q=d['x'][i];weights={'unconditional':np.full(len(tr),1/len(tr))};fits={}
    for name,columns in GROUPS.items():weights[name],fits[name]=kernel(x,q,columns)
    y=np.column_stack([d['geometry'][k][tr] for k in TILT]);center=y.mean(axis=0);scale=y.std(axis=0).clip(.03);z=(y-center)/scale
    model=ridge_fit(x,z);mu=np.asarray(apply(model,q));theta=.25*np.clip(mu,-1,1)
    tilted=weights['joint']*np.exp(np.clip(z@theta,-3,3));tilted/=tilted.sum();weights['tilt']=.5*weights['joint']+.5*tilted
    return tr,weights,dict(kernel=fits,geometry_model=model,target_center=center,target_scale=scale,prediction_standardized=mu,theta=theta,training=tr)

def uniforms(i,h,n=1024,seed=0):
    rng=np.random.default_rng(SEED+1973*i+101*h+seed)
    return dict(u=rng.random(n),v=rng.random(n),daily=rng.random((n,h)),order=np.argsort(rng.random((n,h)),axis=1),seed=SEED+1973*i+101*h+seed)

def indices(w,u):return np.minimum(np.searchsorted(np.cumsum(w),u,side='right'),len(w)-1)

def predict(d,i,n=1024,seed=0,arms=None):
    tr,weights,fit=fit_weights(d,i);panel=uniforms(i,d['h'],n,seed);result={};recipes={};wanted=ARMS if arms is None else arms
    for name in wanted:
        group=name.removesuffix('_joint') if name.endswith('_joint') else 'joint'
        if name in ['historical_raw','unconditional_joint','independent_days']:group='unconditional'
        if name=='geometry_tilt':group='tilt'
        w=weights[group];ids=tr[indices(w,panel['u'])];other=ids.copy();p=d['paths'][ids].copy();s=d['anchor'][i]
        if name=='historical_raw':pass
        elif name=='independent_scale_shape':
            other=tr[indices(w,panel['v'])];rv=d['geometry']['rv'];p*=((s*rv[other]/d['anchor'][other])/rv[ids])[:,None,None]
        elif name=='fixed_scale_shape':p*=(s/d['geometry']['rv'][ids])[:,None,None]
        elif name=='independent_days':
            each=tr[indices(w,panel['daily'])];local=localize(d['paths'][tr]);lookup={j:k for k,j in enumerate(tr)};locations=np.searchsorted(tr,each)
            p=local[locations,np.arange(d['h'])[None,:]]*(s/d['anchor'][each])[:,:,None];p=accumulate(p)
        else:p*= (s/d['anchor'][ids])[:,None,None]
        if name=='temporally_shuffled':
            loc=localize(p);p=accumulate(loc[np.arange(n)[:,None],panel['order']])
        p=p.astype(np.float32);result[name]=p
        recipes[name]=dict(model=name,origin=i,draws=n,seed=panel['seed'],donor_indices=ids,scale_donor_indices=other,group=group,path_sha256=hashlib.sha256(p.tobytes()).hexdigest())
    return result,dict(training=tr,fit=fit,recipes=recipes)
