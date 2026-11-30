from .common import *
from .maths import *
from .fit import CELLS,MODES,train_predict
from .parents_replay import refreshed
import sys

def cdf_crps(x,w,y):
    ix=np.argsort(x);x=x[ix];w=w[ix];nodes=np.unique(np.r_[x,y]);mids=(nodes[1:]+nodes[:-1])/2;cdf=np.r_[0,np.cumsum(w)][np.searchsorted(x,mids,side='right')];return float(np.sum(np.diff(nodes)*(cdf-(mids>=y))**2))

def guards():
    d=np.load(OUT/'models/designs.npz');days=d['days'];fits=json.loads((OUT/'models/fitted-states.json').read_text());assert all(x['last_label_ns']<x['decision_ns'] and min(x['training_days'])>='2025-01-01' and max(x['training_days'])<x['day'] for x in fits);c=read_csv(OUT/'verification/constraints.csv.gz');rows=c[c.model.isin(['mean_sign','budget','fixed_mean_sign','fixed_budget','historical','rolling','random_timing','sign_reflection'])];assert rows.sign_error.max()<1e-10 and rows.mean_error.max()<1e-10;budget=rows[rows.model.isin(['budget','fixed_budget'])];assert budget.variance_error.max()<1e-10;assert rows.min_weight.min()>=.5/1024-1e-14 and rows.weight_sum_error.max()<1e-12;rest=c[c.model.eq('V30_mean_restored')];assert rest.mean_error.max()<1e-10 and rest.sign_error.max()<1e-10;tests=[]
    recipes=read_csv(OUT/'models/law-recipes.csv.gz');basehash=recipes[recipes.model.eq('parent')].set_index(['day','parent','clock']).law_hash.to_dict();fallback=recipes[recipes.model.isin(['mean_sign','budget','sign_only'])&(recipes.n_train<40)];assert all(q.law_hash==basehash[q.day,q.parent,q.clock] for q in fallback.itertuples());save('verification/exact-fallback-and-restoration.json',dict(exact_under40_primary_laws=len(fallback),V30_restored_max_mean_error=rest.mean_error.max(),V30_restored_max_sign_error=rest.sign_error.max(),V30_restoration_fallbacks=int(c.restore_fallback.fillna(False).sum())))
    for parent,clock,primary in CELLS:
      if not primary:continue
      k=parent+'|'+clock;X=d[k+'|X'];y=d[k+'|y'];end=d[k+'|ends'];dec=d[k+'|decisions'];valid=d[k+'|valid'];base=d[k+'|prediction']
      duplicate=train_predict(np.c_[X,X[:,0]],y,end,dec,valid,days)[0];assert np.max(abs(duplicate-base))<1e-12
      for j in [80,160,230]:
       # Poison all unavailable labels and all later feature rows, recomputing the actual head.
       yy=y.copy();yy[(end>=dec[j])|(days>=days[j])]=1e6;xx=X.copy();xx[j+1:]=1e6;pr=train_predict(xx,yy,end,dec,valid,days)[0];error=abs(pr[j]-base[j]);assert error<1e-12;tests.append(dict(parent=parent,clock=clock,day=days[j],prediction_change=error))
    p=read_csv(OUT/'models/parameters.csv');available=p[p.available];assert (available.source_last_bar_ns<available.decision_ns).all();assert (available.last_feature_completed_day<available.day).all();cal=read_csv(OUT/'registration-frozen-scales.csv');assert (cal.calibration_last<'2025-10-15').all()
    projection=read_csv(OUT/'verification/projection-directions.csv');save('verification/timing-and-constraints.json',dict(checked_utc=now(),fitted_states=len(fits),maturity_pass=True,poisons=tests,duplicate_feature_invariance=True,max_sign_cell_error=rows.sign_error.max(),max_arithmetic_mean_error=rows.mean_error.max(),max_budget_error=budget.variance_error.max(),minimum_weight=rows.min_weight.min(),projection_fallbacks=int(projection.fallback.sum()),availability_pass=True,pre_evaluation_scale_pass=True))
    print('V31 constraints/timing/futurepoison/duplicate guards pass',flush=True)

def numerics():
    scores=read_csv(OUT/'scores/C.csv.gz');scores=scores[scores.horizon.isin(PRIMARY)];m=read_csv(OUT/'database/daily.csv',index_col=0);checks=[];maxerr=0.;maxadd=0.;maxgeom=0.;energychecks=[];scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');days=sorted(scores.day.unique());oldparams=read_csv(V30/'models/parameters.csv',float_precision='round_trip').set_index(['day','parent','clock'])
    for num,day in enumerate(days):
      bank=np.load(OUT/'parents'/f'{day}.npz');laws=np.load(OUT/'laws'/f'{day}.npz');i=m.index.get_loc(day)
      for (parent,clock),g in scores[scores.day.eq(day)].groupby(['parent','clock']):
       base=bank[parent];vp=laws[parent+'|'+clock+'|V30_path'] if parent!='refreshed_Gaussian' else None
       for q in g.itertuples():
        w=laws[parent+'|'+clock+'|'+q.model+'|weights'];path=base
        if q.model in ['V30_sign','V30_unconstrained']:path=vp
        if q.model=='V30_mean_restored':
         # A failed entropy control is exact parent; independently compare recipe hash.
         path=vp
         rec_hash=hashlib.sha256(path.tobytes()+w.tobytes()).hexdigest()
         if rec_hash!=read_hash(day,parent,clock,q.model):path=base
        a=supports(path,q.horizon);actual=actualC(m,i,q.horizon);y=supports(actual,q.horizon)
        for name in ['upvar','downvar','variance','rv','endpoint']:
         error=abs(cdf_crps(a[name],w,float(y[name][0]))-getattr(q,name+'_crps'));maxerr=max(maxerr,error)
        maxadd=max(maxadd,float(np.max(abs(a['upvar']+a['downvar']-a['variance']))));maxgeom=max(maxgeom,float(max(np.max(path[:,:,0]-path[:,:,1]),np.max(path[:,:,3]-path[:,:,1]),np.max(path[:,:,2]-path[:,:,0]),np.max(path[:,:,2]-path[:,:,3]))))
        if num%50==0 and q.model in ['mean_sign','budget']:
         su,sd=scales.loc[q.horizon,['up_scale','down_scale']];xy=np.c_[a['upvar']/su,a['downvar']/sd];yy=np.array([y['upvar'][0]/su,y['downvar'][0]/sd]);e=w@np.sqrt(np.sum((xy-yy)**2,axis=1))-.5*np.einsum('i,ij,j',w,cdist(xy,xy),w);energychecks.append(abs(e-q.energy))
        checks.append(dict(day=day,parent=parent,clock=clock,horizon=q.horizon,model=q.model))
      if (num+1)%75==0:print('IndependentCDF law checks',num+1,flush=True)
    assert maxerr<1e-10 and maxadd<1e-10 and maxgeom<1e-12 and max(energychecks)<1e-10
    save('verification/independent-numerics.json',dict(checked_utc=now(),primary_laws=len(checks),scalar_scores=5*len(checks),max_CDF_score_error=maxerr,max_up_plus_down_identity_error=maxadd,OHLC_geometry_violation=maxgeom,independent_energy_samples=len(energychecks),max_energy_error=max(energychecks),note='V30unconstrainedandV30signsharetransformedpath; scenario weightsdiffer. Sumsemivariance=sumdailylogreturnssquared; annualizedfigures252/h times sum.'))
    print('IndependentCDF/energy reconstruction pass',maxerr,flush=True)

_hash=None
def read_hash(day,parent,clock,model):
    global _hash
    if _hash is None:_hash=read_csv(OUT/'models/law-recipes.csv.gz').set_index(['day','parent','clock','model']).law_hash.to_dict()
    return _hash[day,parent,clock,model]

def convergence():
    design=np.load(OUT/'models/designs.npz');days=design['days'];m=read_csv(OUT/'database/daily.csv',index_col=0);pop=read_csv(OUT/'database/original-populations.csv');scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');rows=[]
    for j,day in enumerate(days):
      if j%50:continue
      bank=np.load(OUT/'convergence'/f'{day}.npz');i=m.index.get_loc(day)
      for parent,clock,primary in CELLS:
       if not primary or not design[parent+'|'+clock+'|valid'][j]:continue
       k=parent+'|'+clock
       for n in [512,1024,2048]:
        path=bank[parent][:n];pr=design[k+'|prediction'][j];active=design[k+'|count'][j]>=40
        for mode in ['mean_sign','budget']:
         t,note=direction(path,mode);g=gamma(pr,note['slope']) if active else 0.;w=weights(t,g)
         for h in PRIMARY:
          if not ((pop.day==day)&(pop.horizon==h)).any():continue
          actual=actualC(m,i,h);ss=scales.loc[h,['up_scale','down_scale']].to_numpy(float);poly=joint_poly(path,t,actual,h,ss);gain=-(poly[1]*g+poly[2]*g*g);a=supports(path,h);yy=supports(actual,h);rv_gain=crps(a['rv'],np.full(n,1/n),yy['rv'][0])-crps(a['rv'],w,yy['rv'][0]);rows.append(dict(day=day,parent=parent,clock=clock,horizon=h,model=mode,scenarios=n,joint_gain=gain,rv_gain=rv_gain,projection_error=note['projection_error']))
    write('verification/scenario-convergence.csv',pd.DataFrame(rows));print('Nestedscenario convergence',len(rows),flush=True)

def kernels():
    a=read_csv(OUT/'nulls/primary-kernels.csv.gz').sort_values(['day','parent','clock','horizon','mode']).reset_index(drop=True);b=read_csv(OUT/'nulls/score-kernels.csv.gz');b=b[b.primary&b.horizon.isin(PRIMARY)].sort_values(['day','parent','clock','horizon','mode']).reset_index(drop=True);assert len(a)==len(b);err=float(np.max(abs(a[['c0','c1','c2']].to_numpy()-b[['c0','c1','c2']].to_numpy())));assert err<1e-12
    recipes=read_csv(OUT/'models/law-recipes.csv.gz').set_index(['day','parent','clock','model']);scores=read_csv(OUT/'scores/C.csv.gz').set_index(['day','parent','clock','horizon','model']);errors=[]
    for q in a.itertuples():
      g=recipes.loc[q.day,q.parent,q.clock,q.mode].gamma;expected=q.c0+g*q.c1+g*g*q.c2;actual=scores.loc[q.day,q.parent,q.clock,q.horizon,q.mode].joint;errors.append(abs(expected-actual))
    assert max(errors)<1e-10;save('verification/kernel-equivalence.json',dict(primary_rows=len(a),precompute_vs_full_kernel_error=err,actual_score_polynomial_error=max(errors),null_law='Exactquadraticinboundedlinearprobabilitytilt; noapproximatejointscore',selection_worlds=99));print('Exactnull polynomial equivalence',max(errors),flush=True)

def parents():
    rows=[];receipts=read_csv(V30/'models/completed-filter-receipts.csv').set_index('day');m=read_csv(OUT/'database/daily.csv',index_col=0);assert m.index.min()>='2025-01-01' and m.index.max()<='2026-11-17'
    for p in sorted((OUT/'parents').glob('*.npz')):
      bank=np.load(p);old=np.load(V30/'parents'/p.name)
      for parent in ['Gaussian_EGARCH','raw_IV']:
       expected=future(old[parent]);assert np.array_equal(bank[parent],expected);rows.append(dict(day=p.stem,parent=parent,exact=True,sha256=hashlib.sha256(bank[parent].tobytes()).hexdigest()))
      digest=hashlib.sha256(bank['refreshed_Gaussian'].tobytes()).hexdigest();assert digest==receipts.loc[p.stem,'path_sha256'];rows.append(dict(day=p.stem,parent='refreshed_Gaussian',exact=True,sha256=digest))
    write('verification/exact-parent-source-checks.csv',pd.DataFrame(rows));print('ExactprotectedCparentchecks',len(rows),flush=True)

def definitions():
    save('verification/metric-definitions.json',dict(daily_return='Log(close_t/close_t-1); primaryCusesnext5or21fullsessions, excludesorigin',raw_semivariance='U=sum(max(r,0)^2), D=sum(min(r,0)^2), V=U+D; scoredannualizedunit252/h times rawsum; rawsumcolumnsalsosaved',RV='sqrt(252/h*sum(r^2)), distinctfromtotalvariance',endpoint='exp(sumdailylogreturns)-1; exactarithmeticmeanconstraintsat5/21',share='D/(U+D); nozero-total-varianceobservedtargetsinevaluationscope; numericaldenominatorfloor1e-15',range='exp(maxfutureloghigh-minfutureloglow)-1, high/lowratio',upward='exp(maxfutureloghigh)-1 relativeinitialreference. Signedmaximumfuturehighreturn; canbenegativeifallfuturehighsbelowinitial. Nottrough-to-peakrunup.',drawdown='OHLCupperenvelope max(1-exp(low_t-runningmaxhigh_t)); withinbarhigh-before-lowunknown. SeparateclosegridDDincludesinitialreferenceandisexactlowerbound.',probability='Jointscenario probabilities; primarypreservationat5/21only, notallsecondaryhorizons',quantiles='WeightedleftinverseCDF;5/95pinball;80%interval10/90. PITisrightCDF, includesdiscretemasses; noIIDuniformitytest',energy='ExactweightedempiricalE||X-y||-.5E||X-Xprime||, normalizedbyfrozentrainingsidescales',A_B='Retainedconceptuallyonly; noV31leaderboardcombinescurrentobservedoutcomeswithC',no_intrabar_order_invented=True))

if __name__=='__main__':globals()[sys.argv[1]]()
