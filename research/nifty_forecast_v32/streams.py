from .common import *
from .core import *
from .evaluate import parameter
def main():
 z=dict(np.load(OUT/'models/static-designs.npz'));pop=read_csv(OUT/'database/populations.csv');ds=sorted(pop[pop.horizon.eq(21)].day);chosen=[ds[j] for j in [0,43,86,130,173,216]];data=read_csv(OUT/'autopsy/parent-cases.csv.gz');rows=[]
 for day in chosen:
  bank=dict(np.load(OUT/'highres'/f'{day}.npz'))
  for parent,clock in CELLS:
   for h in H:
    q=data[data.day.eq(day)&data.parent.eq(parent)&data.clock.eq(clock)&data.horizon.eq(h)].iloc[0];y=q.actual_variance
    for stream,(start,end) in enumerate([(0,4096),(4096,8192)]):
     v=bank[parent][start:end,H.index(h),2];base=crps(np.sqrt(v),np.full(len(v),1/len(v)),np.sqrt(y))
     for model in ['B2_monthly','B3_frozen','B3_monthly']:
      vv,w=marginal(v,model,*parameter(z,parent,clock,h,day,model));sc=crps(np.sqrt(vv),w,np.sqrt(y));rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=model,stream=stream,scenarios=4096,parent_crps=base,rv_crps=sc,gain=base-sc))
 write('verification/independent-streams.csv',pd.DataFrame(rows));print('Independentstreamdiagnostics',len(rows),flush=True)
if __name__=='__main__':main()
