"""Monthly past-only variance fits; daily filter updates; explicit target-unit mapping."""
from .fit import *
from scipy.optimize import minimize
from scipy.special import gammaln

def filt(kind,p,r):
    z=np.asarray(r)*100;v=np.empty(len(z)+1);v[0]=max(float(np.mean(z[:min(21,len(z))]**2)),.01)
    for j,q in enumerate(z):
      if kind=='GARCH':nxt=p[0]+p[1]*q*q+p[2]*v[j]
      else:
        zz=np.clip(q/np.sqrt(v[j]),-10,10);nxt=np.exp(np.clip(p[0]+p[1]*np.log(v[j])+p[2]*(abs(zz)-np.sqrt(2/np.pi))+p[3]*zz,-8,6))
      v[j+1]=np.clip(nxt,.015,64)
    return v/1e4

def fitvar(kind,r):
    if kind=='GARCH':init=[.02,.07,.90];bounds=[(.0001,2),(.001,.4),(.1,.995)]
    else:init=[-.03,.94,.13,-.05];bounds=[(-1,1),(.1,.995),(.001,.6),(-.4,.4)]
    def objective(p):
      v=filt(kind,p,r)[:-1]*1e4;z=np.asarray(r)*100;u=z*z/v
      if kind=='Student_EGARCH':nll=.5*np.log(v)+3.5*np.log1p(u/4)
      else:nll=.5*(np.log(v)+u)
      pen=1e3*max(p[1]+p[2]-.997,0)**2 if kind=='GARCH' else 0
      return float(np.mean(nll[10:])+pen)
    res=minimize(objective,init,bounds=bounds,method='L-BFGS-B',options=dict(maxiter=80,ftol=1e-7));return res.x,dict(ok=bool(res.success),objective=float(res.fun),message=str(res.message),n=len(r))

def run():
    assert (OUT/'candidate-registration.json').exists();x,y=data('0855');r=y.daily.to_numpy();rows=[];states=[]
    # Two distinct maturity patterns suffice for all14clocks.
    for delay in [1,2]:
      for kind in ['GARCH','Gaussian_EGARCH','Student_EGARCH']:
        month=None;p=None;fitfirst=None;receipt=None
        for i in range(1,len(r)):
          ii=np.arange(max(1,i-delay-251),i-delay+1);ii=ii[np.isfinite(r[ii])]
          if len(ii)<MIN_TRAIN:continue
          if month!=x.day.iloc[i][:7]:
            p,receipt=fitvar(kind,r[ii]);month=x.day.iloc[i][:7];fitfirst=int(ii[0]);states.append(dict(clock_delay=delay,month=month,model=kind,training=ii,parameters=p,**receipt))
          hist=r[fitfirst:ii[-1]+1];v=float(filt(kind,p,hist)[-1]);rows.append(dict(day=x.day.iloc[i],i=i,delay=delay,model=kind,variance=v,fit_first=fitfirst,filter_last=int(ii[-1]),fit_month=month))
    write('models/variance-states.csv',pd.DataFrame(rows));save('models/variance-fits.json',states);print('Variance baselines fitted',len(rows),flush=True)
if __name__=='__main__':run()
