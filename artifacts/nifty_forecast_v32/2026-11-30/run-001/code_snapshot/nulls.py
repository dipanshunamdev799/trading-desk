from .common import *
from .core import *
import sys
def order(n,world):
 rng=np.random.default_rng(SEED+world*101);a=np.roll(np.arange(n),rng.integers(n));b=21 if world%2==0 else 42;blocks=[a[i:i+b] for i in range(0,n,b)];return np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
def fastcrps(x,w,y):
 return crps(np.sqrt(x),w,np.sqrt(y))
def main(start=0,stop=99):
 z=dict(np.load(OUT/'models/conditional-designs.npz'));allrows=[]
 # Parent panels are immutable; materialize sorted1024variance laws once.
 banks={p.stem:dict(np.load(p)) for p in (OUT/'parents').glob('*.npz')}
 for world in range(start,stop):
  if (OUT/f'calibration-nulls/world-{world:03}.csv').exists():continue
  rows=[];saved={}
  for parent,clock in CELLS:
   for h in H:
    key=parent+'|'+clock+'|'+str(h);days=z[key+'|days'];n=len(days);pits=z[key+'|pits'];ranks=np.argsort(np.argsort(pits+np.random.default_rng(SEED+world).uniform(0,1e-10,len(pits)),kind='stable'),kind='stable');u=((ranks+.5)/n)[order(n,world)];yy=np.array([np.quantile(banks[d][parent][:,H.index(h),2],u[j],method='inverted_cdf') for j,d in enumerate(days)]);rules,count,pred,states=fit_rules(z[key+'|means'],z[key+'|medians'],z[key+'|logdisp'],u,yy,z[key+'|ends'],z[key+'|decisions'],z[key+'|valid'],days,z[key+'|X'],h==21,True)
    saved[key+'|null_y']=yy;saved[key+'|rules']=rules;saved[key+'|prediction']=pred
    # SharedC21conditionalhead; C5 derivesitsconditionalcorrectionfromC21dates.
    if h==21:predmap=dict(zip(days,pred));saved[key+'|conditional_days']=days
    losses={model:[] for model in MODELS+['conditional_B3']}
    # Conditional correction forC5 is computed separatelyfromC21null labels.
    if h==5:
     kk=parent+'|'+clock+'|21';dd=z[kk+'|days'];pit21=z[kk+'|pits'];rk=np.argsort(np.argsort(pit21+np.random.default_rng(SEED+world).uniform(0,1e-10,len(pit21)),kind='stable'),kind='stable');uu=((rk+.5)/len(dd))[order(len(dd),world)];y21=np.array([np.quantile(banks[d][parent][:,1,2],uu[j],method='inverted_cdf') for j,d in enumerate(dd)]);pr21=fit_rules(z[kk+'|means'],z[kk+'|medians'],z[kk+'|logdisp'],uu,y21,z[kk+'|ends'],z[kk+'|decisions'],z[kk+'|valid'],dd,z[kk+'|X'],True)[2];predmap=dict(zip(dd,pr21))
    for j,day in enumerate(days):
     v=banks[day][parent][:,H.index(h),2]
     for model in losses:
      k=0 if model.endswith('frozen') else 1;ell,d,g=rules[j,k]
      if model=='conditional_B3':ell=np.clip(ell+predmap.get(day,0.),-.35,.35)
      vv,w=marginal(v,model,ell,d,g);losses[model].append(fastcrps(vv,w,yy[j]))
    base=np.mean(losses['B0']);statics=MODELS;strongstatic=min(np.mean(losses[x]) for x in statics)
    for model,loss in losses.items():rows.append(dict(world=world,parent=parent,clock=clock,horizon=h,model=model,rv_crps=np.mean(loss),gain=base-np.mean(loss),gain_vs_best_static=strongstatic-np.mean(loss)))
  np.savez_compressed(target(f'calibration-nulls/states/world-{world:03}.npz'),**saved);write(f'calibration-nulls/world-{world:03}.csv',pd.DataFrame(rows))
  if (world+1)%10==0:print('Calibrationoutcome-nullworlds',world+1,flush=True)
 if start==0 and stop==99:collect()
def collect():
 d=pd.concat([read_csv(OUT/f'calibration-nulls/world-{w:03}.csv') for w in range(99)],ignore_index=True);assert d.world.nunique()==99;write('validation/nulls.csv',d);print('99nullworldscollected',len(d),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='collect':collect()
 else:main(*map(int,sys.argv[1:]))
