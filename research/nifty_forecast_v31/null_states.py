"""Archive null fitted states and verify their existing scores; no new worlds."""
from .common import *
from .fit import CELLS,train_predict
from .nulls import permutation
from .maths import gamma

def main():
    d=np.load(OUT/'models/designs.npz');days=d['days'];positions={x:j for j,x in enumerate(days)};kern=read_csv(OUT/'nulls/primary-kernels.csv.gz');published=read_csv(OUT/'validation/conditional-nulls.csv').set_index(['world','parent','clock','horizon','model']);maxerr=0.;fitcount=0
    for world in range(99):
      arrays={'days':days}
      for parent,clock,primary in CELLS:
       if not primary:continue
       key=parent+'|'+clock;y=d[key+'|y'].copy();ix=np.flatnonzero(np.isfinite(y));perm=permutation(len(ix),world);y[ix]=y[ix[perm]];pr,hi,ro,count,states=train_predict(d[key+'|X'],y,d[key+'|ends'],d[key+'|decisions'],d[key+'|valid'],days,True);coef=np.full((len(days),4),np.nan);center=np.full((len(days),3),np.nan);scale=center.copy();columns=np.full((len(days),3),-1,int)
       for q in states:
        j=q['index'];b=q['parameters'];tf=q['transform'];coef[j,:len(b)]=b;center[j,:len(tf['center'])]=tf['center'];scale[j,:len(tf['scale'])]=tf['scale'];columns[j,:len(tf['columns'])]=tf['columns']
       fitcount+=len(states)
       for name,a in [('null_y',y),('prediction',pr),('history',hi),('rolling',ro),('count',count),('coefficients',coef),('transform_center',center),('transform_scale',scale),('transform_columns',columns)]:arrays[key+'|'+name]=a
       for mode,slot in [('mean_sign',1),('budget',2)]:
        gg=np.array([gamma(p,s) if c>=40 else 0. for p,s,c in zip(pr,d[key+'|slopes'][:,slot],count)])
        for h in PRIMARY:
         g=kern[kern.parent.eq(parent)&kern.clock.eq(clock)&kern['mode'].eq(mode)&kern.horizon.eq(h)].sort_values('day');jj=np.array([positions[x] for x in g.day]);v=gg[jj];gain=float(np.mean(-(g.c1.to_numpy()*v+g.c2.to_numpy()*v*v)));maxerr=max(maxerr,abs(gain-published.loc[world,parent,clock,h,mode].gain))
      np.savez_compressed(target(f'nulls/fitted-states/world-{world:03}.npz'),**arrays)
      if (world+1)%20==0:print('Existingnull fitted states archived',world+1,flush=True)
    assert maxerr<1e-12;save('verification/null-state-replay.json',dict(worlds=99,new_worlds=0,fitted_states=fitcount,max_existing_score_error=maxerr,training_sets='Reconstructexactlyfrommodels/designs.npz ends<decision,days<day,valid,finitey,last252. Eachnullpreservesfinite-labelmask. Allcoefficients/normalizers/predictions/nulltargetssavedperworld.',upstream='Protectedparents,constraintdirections,features,sourceclocks,scalesfixed; theseconditionalstatesarenotindependentvalidation.'));print('99 null-state archives replay published scores',maxerr,flush=True)

if __name__=='__main__':main()
