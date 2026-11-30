from .common import *
from .maths import gamma
from .fit import CELLS,train_predict
import sys

def prepare():
    from .maths import joint_poly,actualC
    d=np.load(OUT/'models/designs.npz');days=d['days'];m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');ss=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');rows=[]
    for j,day in enumerate(days):
      bank=np.load(OUT/'parents'/f'{day}.npz');i=m.index.get_loc(day)
      for parent,clock,primary in CELLS:
       if not primary or not d[parent+'|'+clock+'|valid'][j]:continue
       tt=np.load(OUT/'directions'/f'{day}-{parent}.npz')
       for h in PRIMARY:
        if not ((pop.day==day)&(pop.horizon==h)).any():continue
        for mode in ['mean_sign','budget']:
         poly=joint_poly(bank[parent],tt[mode],actualC(m,i,h),h,ss.loc[h,['up_scale','down_scale']].to_numpy(float));rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,mode=mode,primary=True,c0=poly[0],c1=poly[1],c2=poly[2]))
    write('nulls/primary-kernels.csv.gz',pd.DataFrame(rows));print('Primary null kernels',len(rows),flush=True)

def permutation(n,world):
    b=21 if world%2==0 else 42;rng=np.random.default_rng(SEED+world*1009);rotation=rng.integers(0,n);indices=np.roll(np.arange(n),rotation);blocks=[indices[j:j+b] for j in range(0,n,b)];return np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])

def main(start=0,stop=99,repair=False):
    d=np.load(OUT/'models/designs.npz');days=d['days'];kern=read_csv(OUT/'nulls/primary-kernels.csv.gz');positions={x:j for j,x in enumerate(days)}
    for world in range(start,stop):
      dest=f'nulls/world-{world:03}.csv'
      if (OUT/dest).exists() and not repair:continue
      if repair and not (OUT/f'development/null-controls-initial/world-{world:03}.csv').exists():
       import shutil
       shutil.copyfile(OUT/dest,target(f'development/null-controls-initial/world-{world:03}.csv'))
      rows=[]
      for parent,clock,primary in CELLS:
       if not primary:continue
       key=parent+'|'+clock;orig=d[key+'|y'];ix=np.flatnonzero(np.isfinite(orig));perm=permutation(len(ix),world);y=orig.copy();y[ix]=orig[ix[perm]];pr,hi,ro,count,_=train_predict(d[key+'|X'],y,d[key+'|ends'],d[key+'|decisions'],d[key+'|valid'],days)
       for mode,slot in [('mean_sign',1),('budget',2)]:
        gg=np.array([gamma(p,s) if c>=40 else 0. for p,s,c in zip(pr,d[key+'|slopes'][:,slot],count)]);fixed=np.where(count>=40,.25,0.)
        for h in PRIMARY:
         g=kern[kern.parent.eq(parent)&kern.clock.eq(clock)&kern['mode'].eq(mode)&kern.horizon.eq(h)].sort_values('day');jj=np.array([positions[x] for x in g.day]);v=gg[jj];fx=fixed[jj];gain=-(g.c1.to_numpy()*v+g.c2.to_numpy()*v*v);fg=-(g.c1.to_numpy()*fx+g.c2.to_numpy()*fx*fx)
         control=kern[kern.parent.eq(parent)&kern.clock.eq(clock)&kern['mode'].eq('mean_sign')&kern.horizon.eq(h)].set_index('day').reindex(g.day);hist=np.array([gamma(p,s) if c>=40 else 0. for p,s,c in zip(hi,d[key+'|slopes'][:,1],count)])[jj];rolling=np.array([gamma(p,s) if c>=40 else 0. for p,s,c in zip(ro,d[key+'|slopes'][:,1],count)])[jj];hg=-(control.c1.to_numpy()*hist+control.c2.to_numpy()*hist*hist);rg=-(control.c1.to_numpy()*rolling+control.c2.to_numpy()*rolling*rolling)
         rows.append(dict(world=world,parent=parent,clock=clock,horizon=h,model=mode,n=len(g),gain=gain.mean(),gain_vs_fixed=(gain-fg).mean(),gain_vs_historical=(gain-hg).mean(),gain_vs_rolling=(gain-rg).mean(),refitted_states=int(np.sum(count>=40))))
      write(dest,pd.DataFrame(rows))
      if (world+1)%10==0:print('Refitted conditional null worlds',world+1,flush=True)
    if start==0 and stop==99:
      collect()
      if repair:
       old=pd.concat([read_csv(OUT/f'development/null-controls-initial/world-{w:03}.csv') for w in range(99)],ignore_index=True);new=read_csv(OUT/'validation/conditional-nulls.csv');assert np.array_equal(old.gain.to_numpy(),new.gain.to_numpy());save('verification/null-control-comparator-repair.json',dict(utc=now(),primary_null_gains_unchanged=True,reason='H2historical/rollingcomparatorsmustuseactualmean_signdirection,notbudgetdirection; diagnosticcontrastcolumnsonlycorrected; all99headsrefittedagain; originalssaved.'))

def collect():
    frames=[read_csv(OUT/f'nulls/world-{w:03}.csv') for w in range(99)];z=pd.concat(frames,ignore_index=True);assert len(z)==99*16;write('validation/conditional-nulls.csv',z);print('Collected99 worlds',len(z),flush=True)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='prepare':prepare()
    elif len(sys.argv)>1 and sys.argv[1]=='collect':collect()
    elif len(sys.argv)>1 and sys.argv[1]=='repair':main(repair=True)
    else:main(*map(int,sys.argv[1:]))
