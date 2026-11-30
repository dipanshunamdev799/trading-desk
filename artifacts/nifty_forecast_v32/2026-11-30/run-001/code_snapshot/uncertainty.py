from .common import *
from .core import *
from .database import generate
from research.nifty_forecast_v31.parents_replay import inputs
from research.nifty_forecast_v30.database import random22
from research.nifty_forecast_v27.forensics import normal_fit,normal_filter,center_mu,NORMAL_ABS
import copy
def main():
 sim,frame,states,fits=inputs();pop=read_csv(OUT/'database/populations.csv');days=sorted(pop[pop.horizon.eq(21)].day);chosen=[days[j] for j in [0,43,86,130,173,216]];rows=[];records=[]
 for num,day in enumerate(chosen):
  i=frame.index.get_loc(day);G=fits[day[:7]]['parameters'];tr=np.asarray(fits[day[:7]]['training']);assert frame.index[tr].max()<day and frame.index[tr].min()>='2025-01-01';r=frame.daily_log.to_numpy();bps=[];rng=np.random.default_rng(SEED+i)
  for b in range(3):
   n=len(tr);starts=rng.integers(0,n,int(np.ceil(n/42)));ix=((starts[:,None]+np.arange(42))%n).reshape(-1)[:n];bp=normal_fit(r[tr[ix]])
   for k,bound in [('mu',.2),('beta',.015),('alpha',.04),('leverage',.04)]:bp[k]=float(np.clip(bp[k],G[k]-bound,G[k]+bound))
   bp['beta']=min(bp['beta'],.995);bps.append(bp);records.append(dict(day=day,training_days=frame.index[tr].tolist(),block=42,bootstrap=b,parameters=bp))
  source=np.load(OUT/'parents'/f'{day}.npz')['refreshed_Gaussian'];basevar=float(normal_filter(100*r[int(tr[0]):i+1],G,G['initial'])[-1])/1e4;bootstates=np.array([float(normal_filter(100*r[int(tr[0]):i+1],bp,bp['initial'])[-1])/1e4 for bp in bps]);sd=min(float(np.std(np.log(bootstates))),.25);paths={}
  for kind in ['state_only','parameter_only','combined','donor_only']:
   pieces=[]
   for b,bp in enumerate(bps):
    par=copy.deepcopy(bp if kind in ['parameter_only','combined'] else G);statevar=basevar*np.exp([-sd,0,sd][b]) if kind in ['state_only','combined'] else basevar;ss=copy.deepcopy(states[i]);ss['process']['egarch']=dict(mu=center_mu(par,NORMAL_ABS),alpha=par['alpha'],beta=par['beta'],leverage=par['leverage'],next_variance=statevar);panel=random22(i);shift={k:np.concatenate([v[:,1:],v[:,-1:]],axis=1) if isinstance(v,np.ndarray) else v for k,v in panel.items()}
    if kind=='donor_only':shift['donors']=np.random.default_rng(SEED+i+b).random(shift['donors'].shape)
    p,_=sim(ss,frame,i,'V30_Gaussian',random=shift);p=p[:,:21].astype(float);pieces.append(p[np.arange(len(p))%3==b])
   paths[kind]=np.concatenate(pieces)
  for hidx,h in enumerate(H):
   rr=r[i+1:i+h+1];y=252*np.mean(rr**2)
   for kind in ['fixed','state_only','parameter_only','combined','donor_only']:
    v=source[:,hidx,2] if kind=='fixed' else atoms(paths[kind])[:,hidx,2];sc=risk_score(v,np.full(len(v),1/len(v)),y,SEED+i+h,anchor=source[:,hidx,2].mean());rows.append(dict(day=day,horizon=h,model=kind,state_log_sd=sd,**sc))
  print('Pastonlyuncertaintydiagnostic',num+1,'of6',flush=True)
 write('uncertainty/cases.csv',pd.DataFrame(rows));save('uncertainty/bootstrap-fits.json',records);save('uncertainty/definition.json',dict(utc=now(),selected_origins=chosen,block=42,refits=18,bounds='mu±.2,beta±.015,alpha/leverage±.04; latentlogstateSD<=.25',interpretation='Smallboundedexplanatorymixture,notfullBayesianposteriororprimarycandidate. Conditionalinnovationuncertaintyretained; stateandparameterchangesseparated; donoronlychangesOHLCdonorsandthereforemaynotchangecloseRV.'))
if __name__=='__main__':main()
