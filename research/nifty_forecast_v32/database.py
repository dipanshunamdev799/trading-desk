from .common import *
from .core import *
from research.nifty_forecast_v31.parents_replay import inputs,refreshed
from research.nifty_forecast_v30.database import random22
from research.nifty_forecast_v27.forensics import normal_filter,center_mu,NORMAL_ABS
import copy,sys
def generate(day,n=8192):
 sim,frame,states,fits=inputs();i=frame.index.get_loc(day);G=fits[day[:7]]['parameters'];start=fits[day[:7]]['training'][0];v=float(normal_filter(100*frame.daily_log.to_numpy()[int(start):i],G,G['initial'])[-1])/1e4;ss=copy.deepcopy(states[i]);ss['process']['egarch']=dict(mu=center_mu(G,NORMAL_ABS),alpha=G['alpha'],beta=G['beta'],leverage=G['leverage'],next_variance=v);panel=random22(i,n);a,_=sim(ss,frame,i,'V30_Gaussian',n=n,random=panel);b,_=sim(states[i],frame,i,'zero_iv_student',n=n,random=panel);return {'Gaussian_EGARCH':future(a),'raw_IV':future(b),'refreshed_Gaussian':refreshed(day,n)}
def main(high=False):
 pop=read_csv(V31/'database/original-populations.csv');m=read_csv(V31/'database/daily.csv',index_col=0);f=read_csv(V31/'database/clock-snapshots.csv.gz');rows=[];replay=[];days=np.array(sorted(pop.day.unique()));source=read_csv(V31/'comparison/complete.csv');scales=read_csv(V31/'registration-frozen-scales.csv').set_index('horizon');prior=read_csv(V31/'scores/C.csv.gz');prior=prior[prior.horizon.isin(H)&prior.model.isin(['parent','mean_sign','V30_mean_restored'])].set_index(['day','parent','clock','horizon','model'])
 for j,day in enumerate(days):
  name=('highres/' if high else 'parents/')+day+'.npz'
  if high and (OUT/name).exists():continue
  paths=generate(day) if high else dict(np.load(V31/'parents'/f'{day}.npz'));stored={}
  for parent,p in paths.items():
   if high:assert np.array_equal(p[:1024],np.load(V31/'parents'/f'{day}.npz')[parent])
   stored[parent]=atoms(p)
  np.savez_compressed(target(name),**stored)
  if high:
   if (j+1)%25==0:print('Nested8192parentorigins',j+1,flush=True)
   continue
  law=np.load(V31/'laws'/f'{day}.npz');i=m.index.get_loc(day)
  for parent,clock in CELLS:
   F=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0]
   if not F.available:continue
   a=stored[parent]
   for hh,h in enumerate(H):
    q=pop[pop.day.eq(day)&pop.horizon.eq(h)]
    if not len(q):continue
    yy=atoms(actualC(m,i,h if h==21 else 21)) if i+21<len(m) else None
    rr=m.daily_log.iloc[i+1:i+h+1].to_numpy();y=np.array([252*np.mean(np.maximum(rr,0)**2),252*np.mean(np.minimum(rr,0)**2),252*np.mean(rr**2),np.expm1(rr.sum())]);w=np.full(1024,1/1024)
    sc=risk_score(a[:,hh,2],w,y[2],SEED+j+h);js=joint_score(a[:,hh],w,y,h,scales.loc[h,['up_scale','down_scale']].to_numpy(float));past=m.daily_log.iloc[max(1,i-63):i].to_numpy();risk=252*np.mean(past**2);historical=np.array([252*np.mean(m.daily_log.iloc[e-20:e+1].to_numpy()**2) for e in range(21,i)]);cuts=np.quantile(historical,[1/3,2/3]);state='low' if risk<cuts[0] else ('high' if risk>cuts[1] else 'medium');rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,cohort=q.cohort.iloc[0],risk_state=state,decision_ns=int(F.decision_ns),last_bar_ns=int(F.last_bar_close_ns),**sc,**js))
    ref=prior.loc[(day,parent,clock,h,'parent')];replay.append(dict(day=day,parent=parent,clock=clock,horizon=h,model='parent',rv_error=abs(sc['rv_crps']-ref.rv_crps),joint_error=abs(js['joint']-ref.joint)))
    for model in ['mean_sign','V30_mean_restored']:
     if (day,parent,clock,h,model) not in prior.index:continue
     pp=law[parent+'|'+clock+'|V30_path'] if model=='V30_mean_restored' else paths[parent];aa=atoms(pp)[:,hh];ww=law[parent+'|'+clock+'|'+model+'|weights'];ss=joint_score(aa,ww,y,h,scales.loc[h,['up_scale','down_scale']].to_numpy(float));rs=crps(np.sqrt(aa[:,2]),ww,np.sqrt(y[2]));r=prior.loc[(day,parent,clock,h,model)];replay.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=model,rv_error=abs(rs-r.rv_crps),joint_error=abs(ss['joint']-r.joint)))
 if high:save('highres/complete.json',dict(utc=now(),origins=len(days),scenarios=8192,exact_first1024=True,source='V30random22independent1024blocks, originalparams/donors and Gaussianfiltercontinuation; reconstructfullOHLCwithdatabase.generate'));return
 t=pd.DataFrame(replay);assert max(t.rv_error.max(),t.joint_error.max())<1e-10;write('replay/score-checks.csv',t);d=pd.DataFrame(rows);write('autopsy/parent-cases.csv.gz',d);write('database/populations.csv',pop);write('database/daily.csv',m.reset_index());write('database/snapshots.csv.gz',f)
 write('autopsy/cohort-risk.csv',d.groupby(['parent','clock','horizon','cohort','risk_state']).mean(numeric_only=True).reset_index());write('autopsy/overall.csv',d.groupby(['parent','clock','horizon']).mean(numeric_only=True).reset_index());counts=[]
 for key,g in d.groupby(['parent','clock','horizon']):
  h=key[2];last=-999;kept=[]
  for day in sorted(g.day):
   i=m.index.get_loc(day)
   if i-last>=h:kept.append(day);last=i
  counts.append(dict(parent=key[0],clock=key[1],horizon=h,n=len(g),greedy_disjoint=len(kept),days='|'.join(kept)))
 write('database/exact-population-counts.csv',pd.DataFrame(counts));save('autopsy/completed-before-fitting.json',dict(utc=now(),rows=len(d),max_parent_replay_error=max(t.rv_error.max(),t.joint_error.max()),scope='Parentforecasterrorautopsy beforefit; no models/thresholds chosenfromtheseerrors'));print('Exactreplay/autopsycomplete',len(d),flush=True)
if __name__=='__main__':main(len(sys.argv)>1 and sys.argv[1]=='high')
