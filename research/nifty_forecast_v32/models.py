from .common import *
from .core import *
import sys
def main(conditional=False):
 assert (OUT/'autopsy/completed-before-fitting.json').exists() and (OUT/'autopsy/complete.json').exists()
 if conditional:assert (OUT/'scores/static-complete.json').exists()
 data=read_csv(OUT/'autopsy/parent-cases.csv.gz');m=read_csv(OUT/'database/daily.csv',index_col=0);f=read_csv(OUT/'database/snapshots.csv.gz');arrays={};states=[];params=[]
 for parent,clock in CELLS:
  for h in H:
   g=data[data.parent.eq(parent)&data.clock.eq(clock)&data.horizon.eq(h)].sort_values('day');days=g.day.to_numpy(dtype=str);means=g.variance_mean.to_numpy();med=g.variance_median.to_numpy();disp=g.logvar_predictive_variance.to_numpy();pit=g.pit.to_numpy();y=g.actual_variance.to_numpy();ends=np.array([stamp(m.index[m.index.get_loc(d)+h],'18:00') for d in days]);dec=g.decision_ns.to_numpy(np.int64);valid=np.ones(len(days),bool);X=[]
   for day in days:
    i=m.index.get_loc(day);snap=f[f.day.eq(day)&f.clock.eq(clock)].iloc[0];a=np.load(OUT/'parents'/f'{day}.npz')[parent];pv=np.mean(a[:,1,2]);past=252*np.mean(m.daily_log.iloc[max(1,i-21):i].to_numpy()**2);X.append([np.log(max(pv,1e-12)),np.log(max(past,1e-12)),np.log(max(snap.iv**2,1e-12)/max(pv,1e-12))])
   X=np.array(X);result,count,pred,st=fit_rules(means,med,disp,pit,y,ends,dec,valid,days,X,conditional and h==21,True);key=parent+'|'+clock+'|'+str(h)
   for name,a in [('days',days),('means',means),('medians',med),('logdisp',disp),('pits',pit),('y',y),('ends',ends),('decisions',dec),('valid',valid),('X',X),('rules',result),('counts',count),('pred',pred)]:arrays[key+'|'+name]=a
   if conditional and h==21:
    delayed=np.array([X[max(0,j-5)] for j in range(len(X))]);rnd=X.copy()
    for j in range(len(X)):
     tr=np.flatnonzero((ends<dec[j])&(days<days[j]));rnd[j]=X[np.random.default_rng(SEED+j).choice(tr)] if len(tr) else np.nan
    arrays[key+'|delayed']=fit_rules(means,med,disp,pit,y,ends,dec,valid,days,delayed,True)[2];arrays[key+'|randomized']=fit_rules(means,med,disp,pit,y,ends,dec,valid,days,rnd,True)[2]
   for q in st:states.append(dict(parent=parent,clock=clock,horizon=h,**q))
   for j,day in enumerate(days):
    for k,kind in enumerate(['frozen','monthly']):params.append(dict(day=day,parent=parent,clock=clock,horizon=h,kind=kind,n_train=count[j],ell=result[j,k,0],dispersion=result[j,k,1],shape=result[j,k,2],conditional_correction=pred[j]))
 np.savez_compressed(target('models/'+('conditional' if conditional else 'static')+'-designs.npz'),**arrays);write('models/'+('conditional' if conditional else 'static')+'-parameters.csv',pd.DataFrame(params));save('models/'+('conditional' if conditional else 'static')+'-states.json',states);print('Calibrationstates',len(states),'conditional',conditional,flush=True)
if __name__=='__main__':main(len(sys.argv)>1)
