from .common import *
from research.nifty_forecast_v30.models import increments, future, build, scaled
from research.nifty_forecast_v30.evaluate import supports, actualC
from scipy.spatial.distance import cdist

def direction(path,mode='mean_sign'):
    a=supports(path,21);b=supports(path,5);stat=a['downvar']/np.maximum(a['downvar']+a['upvar'],1e-15)-.5
    cell=(path[:,4,3]>0).astype(int)+2*(path[:,20,3]>0);F=np.array([cell==k for k in range(4)],float).T
    if mode in ['mean_sign','budget']:F=np.c_[F,b['endpoint'],a['endpoint']]
    if mode=='budget':F=np.c_[F,b['variance'],a['variance']]
    F=F/np.maximum(np.sqrt(np.mean(F**2,axis=0)),1e-12)
    u,s,v=np.linalg.svd(F,full_matrices=False);u=u[:,s>max(s)*1e-12];t=stat-u@(u.T@stat)
    mx=np.max(abs(t));t=t/mx if mx>1e-12 else np.zeros(len(path));error=float(np.max(abs(F.T@t/len(t))))
    if error>1e-10:t=np.zeros(len(path))
    return t,dict(projection_error=error,rank=u.shape[1],fallback=error>1e-10 or mx<=1e-12,slope=float(t@stat/len(t)))

def weights(t,gamma):return (1+float(gamma)*t)/len(t)
def gamma(pred,slope):return float(.5*np.tanh(.5*pred/max(slope,.01)))

def crps(a,w,y):
    ix=np.argsort(a,kind='stable');x=a[ix];v=w[ix]
    return float(w@abs(a-y)-np.sum(v*x*(2*np.cumsum(v)-v-1)))

def crps_poly(a,t,y):
    n=len(a);ix=np.argsort(a,kind='stable');x=a[ix];u=np.full(n,1/n);v=t[ix]/n;U=np.cumsum(u);V=np.cumsum(v)
    return np.array([np.mean(abs(a-y))-np.sum(u*x*(2*U-u-1)),np.mean(t*abs(a-y))-np.sum(x*(v*(2*U-u-1)+u*(2*V-v))),-np.sum(v*x*(2*V-v))])

def quant(a,w,levels):
    ix=np.argsort(a,kind='stable');return a[ix][np.searchsorted(np.cumsum(w[ix]),levels).clip(0,len(a)-1)]

def scalar(a,w,y):
    q=quant(a,w,[.05,.1,.5,.9,.95]);mean=float(w@a);pin=np.maximum(np.array([.05,.95])*(y-q[[0,4]]),(np.array([.05,.95])-1)*(y-q[[0,4]]))
    return dict(mean=mean,error=mean-y,crps=crps(a,w,y),q05=q[0],median=q[2],q95=q[4],cover80=int(q[1]<=y<=q[3]),width80=q[3]-q[1],pinball05=pin[0],pinball95=pin[1],pit=float(w@(a<=y)))

def state(path,w):
    out={};cell=(path[:,4,3]>0).astype(int)+2*(path[:,20,3]>0)
    for k in range(4):out[f'cell{k}']=float(w@(cell==k))
    for h in [5,21]:
      a=supports(path,h);x=a['endpoint'];mu=w@x;v=w@((x-mu)**2);tail=.02 if h==5 else .05
      for name in ['variance','upvar','downvar']:out[f'{name}{h}']=float(w@a[name])
      out.update({f'mean{h}':float(mu),f'positive{h}':float(w@(x>0)),f'skew{h}':float(w@(x-mu)**3/max(v,1e-15)**1.5),f'taildown{h}':float(w@(x<-tail)),f'tailup{h}':float(w@(x>tail))})
      for label,val in zip(['q05','q50','q95'],quant(x,w,[.05,.5,.95])):out[f'{label}_{h}']=float(val)
    return out

def scorelaw(path,w,actual,h,scales,energy_matrix=None,energy_value=None):
    a=supports(path,h);y={k:v[0] for k,v in supports(actual,h).items()};out={}
    a['share']=a['downvar']/np.maximum(a['variance'],1e-15);y['share']=y['downvar']/max(y['variance'],1e-15)
    cp=np.maximum.accumulate(np.c_[np.zeros(len(path)),path[:,:h,3]],axis=1)[:,1:];a['close_dd']=np.max(1-np.exp(path[:,:h,3]-cp),axis=1)
    ap=actual[:,:h,3];yp=np.maximum.accumulate(np.c_[np.zeros(len(ap)),ap],axis=1)[:,1:];y['close_dd']=float(np.max(1-np.exp(ap-yp)))
    for name in ['upvar','downvar','variance','rv','endpoint','share','drawdown','upward','range','close_dd']:
      out.update({name+'_'+k:v for k,v in scalar(a[name],w,y[name]).items()})
    su,sd=scales;out['joint']=.5*(out['upvar_crps']/su+out['downvar_crps']/sd)
    xy=np.c_[a['upvar']/su,a['downvar']/sd];yy=np.array([y['upvar']/su,y['downvar']/sd])
    if energy_value is None:
      D=energy_matrix if energy_matrix is not None else cdist(xy,xy);energy_value=w@np.linalg.norm(xy-yy,axis=1)-.5*w@D@w
    out['energy']=float(energy_value)
    mu=w@xy;cov=(xy-mu).T@(w[:,None]*(xy-mu));out['ud_cov']=cov[0,1];out['ud_corr']=cov[0,1]/max(np.sqrt(cov[0,0]*cov[1,1]),1e-15)
    for name in ['upvar','downvar','variance','share','endpoint']:out['actual_'+name]=y[name]
    for name,mask,event in [('down_tail',a['endpoint']<-(.02 if h<=5 else .05),y['endpoint']<-(.02 if h<=5 else .05)),('up_tail',a['endpoint']>(.02 if h<=5 else .05),y['endpoint']>(.02 if h<=5 else .05)),('down_touch',a['low']<=np.log1p(-(.015 if h<=5 else .04)),y['low']<=np.log1p(-(.015 if h<=5 else .04))),('up_touch',a['high']>=np.log1p(.015 if h<=5 else .04),y['high']>=np.log1p(.015 if h<=5 else .04))]:
      p=float(w@mask);out.update({name+'_p':p,name+'_event':int(event),name+'_brier':(p-event)**2})
    return out

def joint_poly(path,t,actual,h,scales):
    a=supports(path,h);y=supports(actual,h);su,sd=scales
    return .5*(crps_poly(a['upvar'],t,y['upvar'][0])/su+crps_poly(a['downvar'],t,y['downvar'][0])/sd)

def energy_poly(path,t,actual,h,scales,D):
    a=supports(path,h);y=supports(actual,h);su,sd=scales;xy=np.c_[a['upvar']/su,a['downvar']/sd];yy=np.array([y['upvar'][0]/su,y['downvar'][0]/sd]);u=np.full(len(t),1/len(t));v=t/len(t);dist=np.linalg.norm(xy-yy,axis=1);Du=D@u
    return np.array([u@dist-.5*u@Du,v@dist-v@Du,-.5*v@D@v])

def restore_v30_means(base,path,initial):
    from scipy.special import logsumexp
    cell=(path[:,4,3]>0).astype(int)+2*(path[:,20,3]>0);bc=(base[:,4,3]>0).astype(int)+2*(base[:,20,3]>0);ret=np.expm1(path[:,[4,20],3]);br=np.expm1(base[:,[4,20],3]);scale=np.maximum(ret.std(axis=0),.001);F=np.c_[[cell==k for k in [1,2,3]]].T if False else np.c_[(cell[:,None]==np.array([1,2,3])).astype(float),ret/scale];tar=np.r_[[np.mean(bc==k) for k in [1,2,3]],br.mean(axis=0)/scale];b=np.zeros(5);lw=np.log(np.maximum(initial,1e-300));w=initial.copy()
    for _ in range(100):
      a=lw+F@b;w=np.exp(a-logsumexp(a));g=w@F-tar
      if max(abs(g))<1e-12:break
      z=F-w@F;H=(z*w[:,None]).T@z+np.eye(5)*1e-12;step=np.linalg.solve(H,g);old=logsumexp(a)-b@tar;rate=1.
      while rate>1e-8:
       bb=b-rate*step
       if logsumexp(lw+F@bb)-bb@tar<=old+1e-14:break
       rate*=.5
      b=bb
    err=float(max(abs(w@F-tar)))
    return (path,w,False,err) if err<1e-10 else (base,np.full(len(base),1/len(base)),True,err)
