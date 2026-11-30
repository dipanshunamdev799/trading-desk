from .common import *
from .core import *
from .evaluate import parameter,read_actual
from research.nifty_forecast_v31.verify import cdf_crps
import sys
def guards():
 z=dict(np.load(OUT/'models/conditional-designs.npz'));tests=[]
 for parent,clock in CELLS:
  k=parent+'|'+clock+'|21';days=z[k+'|days'];args=[z[k+'|'+n] for n in ['means','medians','logdisp','pits','y','ends','decisions','valid']];X=z[k+'|X'];base=fit_rules(*args,days,X,True)[2];dup=fit_rules(*args,days,np.c_[X,X[:,0]],True)[2];assert max(abs(base-dup))<1e-12
  for j in [70,140,200]:
   yy=z[k+'|y'].copy();unavailable=(z[k+'|ends']>=z[k+'|decisions'][j])|(days>=days[j]);yy[unavailable]=1e6;xx=X.copy();xx[j+1:]=1e6;ar=args.copy();ar[4]=yy;result,count,pred,states=fit_rules(*ar,days,xx,True,True);err=abs(pred[j]-base[j]);assert err<1e-12;tests.append(dict(parent=parent,clock=clock,day=days[j],change=err))
 for filename in ['static','conditional']:
  st=json.loads((OUT/f'models/{filename}-states.json').read_text());assert all(q['last_maturity_ns']<q['decision_ns'] for q in st)
 c=pd.concat([read_csv(OUT/'verification/static-constraints.csv.gz'),read_csv(OUT/'verification/conditional-constraints.csv.gz')]);assert c.sign_mean_error.max()<1e-10;assert c[c.model.str.startswith('B2')].variance_error.max()<1e-10;assert c.min_weight.min()>=.5/1024-1e-12
 a=read_csv(OUT/'autopsy/parent-cases.csv.gz');assert (a.last_bar_ns<a.decision_ns).all();save('verification/guards.json',dict(utc=now(),poisons=tests,duplicate_invariance=True,maturity_pass=True,clock_pass=True,max_sign_mean_error=c.sign_mean_error.max(),max_B2_budget_error=c[c.model.str.startswith('B2')].variance_error.max(),min_joint_weight=c.min_weight.min()))
 print('V32maturity/poison/duplicate/constraints pass',flush=True)
def numerics():
 d=pd.concat([read_csv(OUT/'scores/static.csv.gz'),read_csv(OUT/'scores/conditional.csv.gz')],ignore_index=True);zstatic=dict(np.load(OUT/'models/static-designs.npz'));zcond=dict(np.load(OUT/'models/conditional-designs.npz'));maxerr=0.;count=0;budget=0.;minimum=1.;recipes=[]
 for j,(day,g) in enumerate(d.groupby('day')):
  bank=dict(np.load(OUT/'parents'/f'{day}.npz'));dirs={k:directions(v)[0] for k,v in bank.items()}
  for q in g.itertuples():
   a=bank[q.parent];hh=H.index(q.horizon);z=zcond if q.model.startswith(('conditional','delayed','randomized')) else zstatic;y=read_actual(day,q.horizon);p=parameter(z,q.parent,q.clock,q.horizon,day,q.model)
   if q.representation=='marginal':
    v,w=marginal(a[:,hh,2],q.model,*p)
    if q.model.startswith('B2'):budget=max(budget,abs(w@v-np.mean(a[:,hh,2])))
   else:v=a[:,hh,2];w=joint_weights(dirs[q.parent],q.model,*parameter(z,q.parent,q.clock,21,day,q.model))
   err=abs(cdf_crps(np.sqrt(v),w,np.sqrt(y[2]))-q.rv_crps);maxerr=max(maxerr,err);count+=1;minimum=min(minimum,float(v.min()))
   if q.representation=='joint':
    for idx,field in [(0,'up_crps'),(1,'down_crps'),(3,'endpoint_crps')]:maxerr=max(maxerr,abs(cdf_crps(a[:,hh,idx],w,y[idx])-getattr(q,field)));count+=1
  if (j+1)%80==0:print('CDFreconstructions',j+1,flush=True)
 assert maxerr<1e-10 and budget<1e-10 and minimum>=0;save('verification/numerics.json',dict(utc=now(),scores=count,max_CDF_error=maxerr,B2_marginal_EV_error=budget,min_variance=minimum));print('IndependentCDFchecks pass',count,maxerr,flush=True)
def refit_resolution():
 z=dict(np.load(OUT/'models/conditional-designs.npz'));rows=[];saved={};banks={p.stem:dict(np.load(p)) for p in (OUT/'highres').glob('*.npz')}
 for parent,clock in CELLS:
  for h in H:
   k=parent+'|'+clock+'|'+str(h);days=z[k+'|days'];means=[];med=[];disp=[];pits=[]
   for j,day in enumerate(days):
    v=banks[day][parent][:,H.index(h),2];means.append(v.mean());med.append(np.quantile(v,.5,method='inverted_cdf'));disp.append(np.var(np.log(v)));y=z[k+'|y'][j];pits.append(np.mean(v<y)+np.random.default_rng(SEED+j+h).random()*np.mean(v==y))
   result,count,pred,states=fit_rules(np.array(means),np.array(med),np.array(disp),np.array(pits),z[k+'|y'],z[k+'|ends'],z[k+'|decisions'],z[k+'|valid'],days,z[k+'|X'],h==21,True);saved[k+'|rules']=result;saved[k+'|pred']=pred
   for j,day in enumerate(days):
    for model in ['B1_monthly','B2_monthly','B3_monthly','B4_monthly']:
     v=banks[day][parent][:,H.index(h),2];vv,w=marginal(v,model,*result[j,1]);base=z[k+'|rules'][j,1];old,ow=marginal(v,model,*base);y=z[k+'|y'][j];rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=model,refit_rv_crps=crps(np.sqrt(vv),w,np.sqrt(y)),fixed_rv_crps=crps(np.sqrt(old),ow,np.sqrt(y)),ell_change=result[j,1,0]-base[0],dispersion_change=result[j,1,1]-base[1],shape_change=result[j,1,2]-base[2]))
 write('verification/refitting-resolution.csv.gz',pd.DataFrame(rows));np.savez_compressed(target('models/8192-refit-parameters.npz'),**saved);print('8192refittingsensitivitycomplete',len(rows),flush=True)
def high_audit():
 low=pd.concat([read_csv(OUT/'scores/static.csv.gz'),read_csv(OUT/'scores/conditional.csv.gz')]);high=pd.concat([read_csv(OUT/'scores/highres-static.csv.gz'),read_csv(OUT/'scores/highres-conditional.csv.gz')]);keys=['day','parent','clock','horizon','model','representation'];z=low.set_index(keys).join(high[high.scenarios.eq(1024)].set_index(keys)[['rv_crps']],rsuffix='_high');err=float(max(abs(z.rv_crps-z.rv_crps_high)));assert err<1e-12;constraints=pd.concat([read_csv(OUT/'verification/highres-static-constraints.csv.gz'),read_csv(OUT/'verification/highres-conditional-constraints.csv.gz')]);assert constraints.sign_mean_error.max()<1e-10
 zs=dict(np.load(OUT/'models/static-designs.npz'));zc=dict(np.load(OUT/'models/conditional-designs.npz'));pop=read_csv(OUT/'database/populations.csv');days=sorted(pop[pop.horizon.eq(21)].day);chosen=[days[k] for k in [0,43,86,130,173,216]];sample=high[high.scenarios.eq(8192)&high.day.isin(chosen)&high.model.isin(['B2_monthly','B3_frozen','conditional_B3'])];ee=[];cache={}
 for q in sample.itertuples():
  if q.day not in cache:cache[q.day]=dict(np.load(OUT/'highres'/f'{q.day}.npz'))
  a=cache[q.day][q.parent];hh=H.index(q.horizon);zz=zc if q.model=='conditional_B3' else zs
  if q.representation=='marginal':v,w=marginal(a[:,hh,2],q.model,*parameter(zz,q.parent,q.clock,q.horizon,q.day,q.model))
  else:t,_=directions(a);v=a[:,hh,2];w=joint_weights(t,q.model,*parameter(zz,q.parent,q.clock,21,q.day,q.model))
  ee.append(abs(cdf_crps(np.sqrt(v),w,np.sqrt(q.actual_variance))-q.rv_crps))
 assert max(ee)<1e-10;save('verification/high-resolution-audit.json',dict(utc=now(),all_1024_overlap_rows=len(z),max_overlap_score_error=err,independent_8192_scores=len(ee),max_CDF_error=max(ee),max_all_panel_sign_mean_error=constraints.sign_mean_error.max(),max_all_panel_B2_budget_error=constraints[constraints.model.str.startswith('B2')].variance_error.max()));print('Highresolutionauditpassed',len(ee),max(ee),flush=True)
def fallbacks():
 z=dict(np.load(OUT/'models/static-designs.npz'));rows=[]
 for parent,clock in CELLS:
  for h in H:
   key=parent+'|'+clock+'|'+str(h);mask=z[key+'|counts']<40;rules=z[key+'|rules'];assert np.all(rules[mask,:,0]==0) and np.all(rules[mask,:,1]==1) and np.all(rules[mask,:,2]==0);rows.append(dict(parent=parent,clock=clock,horizon=h,initialization_fallback_origins=int(mask.sum())))
 files=['static','conditional','highres-static','highres-conditional'];c=pd.concat([read_csv(OUT/f'verification/{f}-constraints.csv.gz') for f in files]);fail=int((c.projection_error>1e-10).sum());assert fail==0;write('verification/initialization-fallbacks.csv',pd.DataFrame(rows));save('verification/fallbacks.json',dict(utc=now(),projection_failure_fallbacks=fail,all_projection_checks=len(c),initial_rules_identity_verified=True,missing_C21_origins_joint='ExactunchangedparentbeforeC21law/historyavailable; noapproximationorrelaxationofconstraints.'))
if __name__=='__main__':globals()[sys.argv[1]]()
