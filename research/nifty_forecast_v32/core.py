from .common import *
from research.nifty_forecast_v31.maths import crps,quant,supports,actualC,future
from research.nifty_forecast_v29.fit import transform,linear
LEVELS=[.5,.6,.8,.9,.95]
MODELS=['B0']+[b+'_'+s for s in ['frozen','monthly'] for b in ['B1','B2','B3','B4']]
def atoms(path):return np.stack([np.c_[supports(path,h)['upvar'],supports(path,h)['downvar'],supports(path,h)['variance'],supports(path,h)['endpoint']] for h in H],axis=1)
def directions(a):
 v=a[:,1,2];lv=np.log(np.maximum(v,1e-12));z=np.clip((lv-lv.mean())/max(lv.std(),1e-6),-3,3);cell=(a[:,0,3]>0).astype(int)+2*(a[:,1,3]>0);F=np.c_[(cell[:,None]==np.arange(4)).astype(float),a[:,0,3],a[:,1,3]];out=[];errs=[]
 for k,s in enumerate([v,z*z,z*z,z**3]):
  f=np.c_[F,a[:,:,2]] if k==2 else F;f=f/np.maximum(np.sqrt(np.mean(f*f,axis=0)),1e-12);u,ss,_=np.linalg.svd(f,full_matrices=False);u=u[:,ss>ss.max()*1e-12];t=s-u@(u.T@s);mx=max(abs(t));t=t/mx if mx>1e-12 else t*0;error=max(abs(f.T@t/len(t)));errs.append(error);out.append(t if error<1e-10 else t*0)
 return np.array(out).T,max(errs)
def marginal(v,model,ell,d,g):
 if model.startswith('B1'):d=1;g=0
 elif model.startswith('B2'):ell=0;g=0
 elif model.startswith('B3') or model.startswith('conditional') or model.startswith('delayed') or model.startswith('randomized'):g=0
 elif model.startswith('B4'):ell=0;d=1
 else:ell=0;d=1;g=0
 m=np.mean(v);q=(v/max(m,1e-15))**d;x=np.exp(ell)*m*q/np.mean(q);rank=np.argsort(np.argsort(v,kind='stable'),kind='stable')/(len(v)-1);w=np.exp(g*(rank-.5)**2*4);w/=w.sum();return x,w
def joint_weights(t,model,ell,d,g):
 c=np.zeros(4)
 if model.startswith('B1'):c[0]=.25*np.tanh(ell/.35)
 elif model.startswith('B2'):c[2]=.25*np.tanh(np.log(d)/np.log(1.35))
 elif model.startswith('B3') or model.startswith(('conditional','delayed','randomized')):c[[0,1]]=[.25*np.tanh(ell/.35),.25*np.tanh(np.log(d)/np.log(1.35))]
 elif model.startswith('B4'):c[3]=.25*np.tanh(g/.2)
 return (1+t@c)/len(t)
def risk_score(v,w,y,seed,anchor=None):
 rv=np.sqrt(v);yr=np.sqrt(y);mean=w@v;lv=np.log(np.maximum(v,1e-15));lmean=w@lv;ix=np.argsort(v,kind='stable');sv=v[ix];sr=rv[ix];sw=w[ix];cdf=np.cumsum(sw)
 def Q(p):return sr[np.searchsorted(cdf,p).clip(0,len(sr)-1)]
 def C(x,yy):return float(sw@abs(x-yy)-np.sum(sw*x*(2*cdf-sw-1)))
 median=Q([.5])[0]**2;out=dict(rv_crps=C(sr,yr),variance_crps=C(sv,y),variance_mean=mean,variance_median=median,variance_dispersion=w@(v-mean)**2,variance_skew=(w@(v-mean)**3)/max(w@(v-mean)**2,1e-15)**1.5,rv_mean=w@rv,rv_median=np.sqrt(median),actual_variance=y,actual_rv=yr,mean_variance_error=mean-y,median_variance_error=median-y,rv_std=np.sqrt(w@(rv-w@rv)**2),logvar_predictive_variance=w@(lv-lmean)**2)
 left=w@(v<y);right=w@(v<=y);out['pit']=left+np.random.default_rng(seed).random()*(right-left)
 for level in LEVELS:
  alpha=1-level;lo,hi=Q([alpha/2,1-alpha/2]);out.update({f'cover{int(level*100)}':int(lo<=yr<=hi),f'width{int(level*100)}':hi-lo,f'interval{int(level*100)}':hi-lo+2/alpha*(max(lo-yr,0)+max(yr-hi,0))})
 for p in [.025,.05,.1,.5,.9,.95,.975]:
  z=Q([p])[0];out['pinball'+str(p)]=max(p*(yr-z),(p-1)*(yr-z))
 threshold=4*(mean if anchor is None else anchor);prob=float(w@(v>threshold));out.update(extreme_p=prob,extreme_event=int(y>threshold),extreme_brier=(prob-(y>threshold))**2,ESS=1/np.sum(w*w));return out
def joint_score(a,w,y,h,scales):
 u,d,v,e=a.T;yu,yd,yv,ye=y;su,sd=scales;qu=quant(u,w,[.1,.9]);qd=quant(d,w,[.1,.9]);return dict(joint=.5*(crps(u,w,yu)/su+crps(d,w,yd)/sd),up_crps=crps(u,w,yu),down_crps=crps(d,w,yd),endpoint_crps=crps(e,w,ye),endpoint_mean=w@e,positive=w@(e>0),up_mean=w@u,down_mean=w@d,up_cover80=int(qu[0]<=yu<=qu[1]),down_cover80=int(qd[0]<=yd<=qd[1]),up_width80=qu[1]-qu[0],down_width80=qd[1]-qd[0],ud_cov=w@((u-w@u)*(d-w@d)),endpoint_variance_cov=w@((e-w@e)*(v-w@v)))
def fit_rules(means,medians,logdisp,pits,y,ends,dec,valid,days,X=None,conditional=False,record=False):
 n=len(days);result=np.zeros((n,2,3));result[:,:,1]=1;counts=np.zeros(n,int);states=[];frozen=None;monthly=None;month=None;pred=np.zeros(n)
 for j in range(n):
  tr=np.flatnonzero(valid&np.isfinite(y)&(ends<dec[j])&(days<days[j]))[-252:];counts[j]=len(tr)
  if len(tr)<40 or not valid[j]:continue
  if frozen is None:
   first=tr[:40];frozen=estimate(means[first],medians[first],logdisp[first],pits[first],y[first])
  if month!=days[j][:7]:monthly=estimate(means[tr],medians[tr],logdisp[tr],pits[tr],y[tr]);month=days[j][:7]
  result[j]=[frozen,monthly]
  if conditional:
   A,q,tf=transform(X[tr],X[j]);label=np.log(np.maximum(y[tr],1e-12)/np.maximum(means[tr],1e-12))-monthly[0];b=linear(A,label,125);pred[j]=np.clip(.5*q@b,-.2,.2)
   if record:states.append(dict(day=days[j],training_indices=tr,last_maturity_ns=int(ends[tr].max()),decision_ns=int(dec[j]),parameters=b,transform=tf,correction=pred[j]))
  if record:states.append(dict(day=days[j],kind='static_rules',training_indices=tr,decision_ns=int(dec[j]),last_maturity_ns=int(ends[tr].max()),frozen=frozen,monthly=monthly))
 return result,counts,pred,states
def estimate(m,med,disp,pit,y):
 ell=np.clip(.5*np.log(max(np.mean(y),1e-12)/max(np.mean(m),1e-12)),-.35,.35);ratio=np.mean(np.log(np.maximum(y,1e-12)/np.maximum(med,1e-12))**2)/max(np.mean(disp),1e-6);d=np.clip(np.exp(.25*np.log(max(ratio,1e-6))),.75,1.35);g=.2*np.tanh(2*(np.mean((pit-.5)**2)-1/12));return np.array([ell,d,g])
