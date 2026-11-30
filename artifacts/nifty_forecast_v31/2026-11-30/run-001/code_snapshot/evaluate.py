from .common import *
from .maths import *
from .fit import CELLS,MODES

def arms(design,key,j,tt):
    count=design[key+'|count'][j];pr=design[key+'|prediction'][j];hi=design[key+'|history'][j];ro=design[key+'|rolling'][j];active=count>=40;sl=design[key+'|slopes'][j];preds=design[key+'|prediction'];ends=design[key+'|ends'];valid=design[key+'|valid'];decision=design[key+'|decisions'][j];eligible=np.flatnonzero(valid&(ends<decision)&(np.arange(len(ends))<j));rnd=float(np.random.default_rng(SEED+j).choice(preds[eligible])) if len(eligible)>=40 else 0.
    result={'parent':('mean_sign',0.)}
    for k,mode in enumerate(MODES):result[mode]=(mode,gamma(pr,sl[k]) if active else 0.)
    for mode,k in [('mean_sign',1),('budget',2)]:result['fixed_'+mode]=(mode,.25 if active else 0.)
    for label,pred in [('historical',hi),('rolling',ro),('random_timing',rnd),('sign_reflection',-pr)]:result[label]=('mean_sign',gamma(pred,sl[1]) if active else 0.)
    return result

def main():
    assert not (OUT/'scores/C.csv.gz').exists();design=np.load(OUT/'models/designs.npz');days=design['days'];pop=read_csv(OUT/'database/original-populations.csv');m=read_csv(OUT/'database/daily.csv',index_col=0);par30=read_csv(V30/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock']);scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');rows=[];bands=[];checks=[];recipes=[];kernels=[];sharecontrols=[]
    for j,day in enumerate(days):
      bank=np.load(OUT/'parents'/f'{day}.npz');i=m.index.get_loc(day);saved={}
      for parent,clock,primary in CELLS:
       key=parent+'|'+clock
       if not design[key+'|valid'][j]:continue
       base=bank[parent];tt=dict(np.load(OUT/'directions'/f'{day}-{parent}.npz'));aa=arms(design,key,j,tt);s0=state(base,np.full(len(base),1/len(base)));models={}
       for model,(mode,g) in aa.items():models[model]=(base,weights(tt[mode],g),mode,g)
       if parent!='refreshed_Gaussian':
        q=par30.loc[(day,parent,clock)];vp,vw,_=build(base,'asymmetry',q.delta,q.tilt,q.ivdelta,q.asym,q.rho);models['V30_sign']=(vp,vw,'legacy',0.);fp=scaled(base,0.,asym=.15*np.tanh(q.asym));models['V30_unconstrained']=(fp,np.full(len(base),1/len(base)),'legacy',0.);mp,mw,failed,error=restore_v30_means(base,vp,vw);models['V30_mean_restored']=(mp,mw,'restored',0.);checks.append(dict(day=day,parent=parent,clock=clock,model='V30_mean_restored',restore_fallback=failed,restore_error=error))
        saved[parent+'|'+clock+'|V30_path']=vp
       for model,(p,w,mode,g) in models.items():
        s=state(p,w);errsign=max(abs(s['cell'+str(k)]-s0['cell'+str(k)]) for k in range(4));errmean=max(abs(s['mean'+str(h)]-s0['mean'+str(h)]) for h in PRIMARY);errvar=max(abs(s['variance'+str(h)]-s0['variance'+str(h)]) for h in PRIMARY)
        checks.append(dict(day=day,parent=parent,clock=clock,model=model,sign_error=errsign,mean_error=errmean,variance_error=errvar,min_weight=float(w.min()),weight_sum_error=abs(w.sum()-1)))
        recipes.append(dict(day=day,parent=parent,clock=clock,model=model,mode=mode,gamma=g,n_train=int(design[key+'|count'][j]),law_hash=hashlib.sha256(p.tobytes()+w.tobytes()).hexdigest(),mean5=s['mean5'],mean21=s['mean21'],variance5=s['variance5'],variance21=s['variance21']))
        saved[parent+'|'+clock+'|'+model+'|weights']=w
       for h in HORIZONS:
        co=pop[pop.day.eq(day)&pop.horizon.eq(21 if h==21 else 5)]
        if not len(co) or i+h>=len(m):continue
        actual=actualC(m,i,h);ss=scales.loc[h,['up_scale','down_scale']].to_numpy(float);a=supports(base,h);xy=np.c_[a['upvar']/ss[0],a['downvar']/ss[1]];D=cdist(xy,xy);ep={mode:energy_poly(base,t,actual,h,ss,D) for mode,t in tt.items()}
        for mode in ['mean_sign','budget']:
         poly=joint_poly(base,tt[mode],actual,h,ss);kernels.append(dict(day=day,parent=parent,clock=clock,horizon=h,mode=mode,primary=primary,c0=poly[0],c1=poly[1],c2=poly[2]))
        for model,(p,w,mode,g) in models.items():
         ev=float(ep[mode]@np.array([1,g,g*g])) if mode in ep else None;sc=scorelaw(p,w,actual,h,ss,energy_value=ev);rows.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=model,primary=primary,cohort=co.cohort.iloc[0],n_train=int(design[key+'|count'][j]),**sc))
        # Share-only reference forecasts are separate marginal laws, not invented coherent paths.
        yy=supports(actual,h);actualshare=yy['downvar'][0]/max(yy['variance'][0],1e-15);r=m.daily_log.to_numpy();histor=[]
        for end in range(h,i):
         rr=r[end-h+1:end+1];histor.append(np.sum(np.minimum(rr,0)**2)/max(np.sum(rr**2),1e-15))
        for label,value in [('symmetric',.5),('historical',np.mean(histor)),('rolling',np.mean(histor[-60:]))]:sharecontrols.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=label,prediction=value,actual=actualshare,share_crps=abs(value-actualshare),kind='pointmassshareonly'))
        atoms=np.r_[a['downvar']/np.maximum(a['variance'],1e-15),a['upvar']/np.maximum(a['variance'],1e-15)];sharecontrols.append(dict(day=day,parent=parent,clock=clock,horizon=h,model='symmetric_mirror',share_crps=crps(atoms,np.full(len(atoms),1/len(atoms)),actualshare),kind='mirroredsharelaw; doubledscenariosnotnewobservations'))
       for first,last in [(1,1),(2,3),(4,5),(6,10),(11,21)]:
        if i+last>=len(m):continue
        yy=m.daily_log.iloc[i+first:i+last+1].to_numpy();yu=252*np.mean(np.maximum(yy,0)**2);yd=252*np.mean(np.minimum(yy,0)**2)
        for model in ['parent','mean_sign','budget','fixed_mean_sign','fixed_budget','historical','rolling','sign_reflection']:
         p,w,_,_=models[model];rr=increments(p)[:,first-1:last,3];u=252*np.mean(np.maximum(rr,0)**2,axis=1);d=252*np.mean(np.minimum(rr,0)**2,axis=1);bands.append(dict(day=day,parent=parent,clock=clock,model=model,first=first,last=last,up_mean=w@u,down_mean=w@d,up_actual=yu,down_actual=yd,up_crps=crps(u,w,yu),down_crps=crps(d,w,yd),share_mean=w@(d/np.maximum(u+d,1e-15)),share_actual=yd/max(yu+yd,1e-15),share_crps=crps(d/np.maximum(u+d,1e-15),w,yd/max(yu+yd,1e-15))))
      np.savez_compressed(target('laws/'+day+'.npz'),**saved)
      if (j+1)%25==0:print('Joint semivariance scored origins',j+1,flush=True)
    write('scores/C.csv.gz',pd.DataFrame(rows));write('scores/bands.csv.gz',pd.DataFrame(bands));write('scores/share-controls.csv.gz',pd.DataFrame(sharecontrols));write('models/law-recipes.csv.gz',pd.DataFrame(recipes));write('verification/constraints.csv.gz',pd.DataFrame(checks));write('nulls/score-kernels.csv.gz',pd.DataFrame(kernels));save('scores/completed.json',dict(utc=now(),rows=len(rows),bands=len(bands)));print('Jointscore rows',len(rows),flush=True)

if __name__=='__main__':main()
