"""Predeclared representative precision and persistent-parameter experiments."""
import copy,joblib
from .common import *
from .database import load
from .models import fit_process,apply
from .generate import simulate,common_random,risk_score,actual_path,trailing_risk
from .laws import Law,score,store
from research.nifty_forecast_v14.volatility import filter_garch

def main():
    if (OUT/'precision/cases.csv.gz').exists():raise RuntimeError('Preserve completed precision experiment')
    f=load();states=joblib.load(OUT/'models/preparation.joblib')['states'];pos={d:i for i,d in enumerate(f.index)}
    q=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');q=q[q.horizon.eq(21)&q.model.eq('V23_sign')].sort_values('day').reset_index(drop=True)
    selected=q.iloc[[0,43,86,130,173,216]]
    names=['zero_gjr_student','ridge_gjr_student','gas_location_scale','state_fitted_var_gjr'];rows=[];laws=[];recipes=[]
    for row in selected.itertuples():
        i=pos[row.day];s=states[i]
        for n in [1024,4096,16384]:
            for seed in [0,1]:
                panel=common_random(i,n,seed)
                for name in names:
                    p,recipe=simulate(s,f,i,name,n,seed,random=panel);recipes.append(dict(day=row.day,**recipe))
                    for h in [5,21]:
                        actual=float(np.expm1(f.daily_log.iloc[i:i+h].sum()));law=Law.build(np.expm1(p[:,h-1,3].astype(float)))
                        risk=risk_score(p[:,:h].astype(float),actual_path(f,i,h),h,trailing_risk(f,i,h))
                        rows.append(dict(day=row.day,horizon=h,model=name,draws=n,seed=seed,law=len(laws),**score(law,actual,h),**risk));laws.append(law)
        print('Precision1024/4096/16384 complete:',row.day,flush=True)
    write('precision/cases.csv.gz',pd.DataFrame(rows));store('precision/laws.npz',laws);save('precision/path-recipes.json',recipes)
    r=f.daily_log.to_numpy();cases=[];lawbook=[];states_archive=[]
    for row in selected.itertuples():
        i=pos[row.day];s=states[i];tr=np.asarray(s['training'],int);shared=common_random(i,1024,73);scenario={5:[],21:[]};parameters=[]
        for b,boot in enumerate(s['bootstrap']):
            ids=np.asarray(s['bootstrap_training'][b],int);process=fit_process(r[ids],'gjr')
            process['next_variance']=float(filter_garch(100*r[tr],np.zeros(len(tr)),process,process['initial'])[-1])/10000
            ss=copy.deepcopy(s);ss['mu']=float(np.clip(apply(boot,s['feature_row'])*s['sigma'],-.004,.004));ss['process']['gjr']=process
            path,recipe=simulate(ss,f,i,'ridge_gjr_student',1024,73,random=shared)
            parameters.append(dict(draw=b,mu=ss['mu'],process=process,coefficient=boot,bootstrap_training=ids.tolist(),path_sha256=recipe['path_sha256']))
            for h in [5,21]:
                a=np.expm1(path[:,h-1,3].astype(float));scenario[h].append(a);law=Law.build(a)
                actual=float(np.expm1(f.daily_log.iloc[i:i+h].sum()))
                cases.append(dict(day=row.day,horizon=h,model='conditional_parameter_draw',parameter_draw=b,law=len(lawbook),**score(law,actual,h)));lawbook.append(law)
        for h in [5,21]:
            all_=np.concatenate(scenario[h]);law=Law.build(all_);actual=float(np.expm1(f.daily_log.iloc[i:i+h].sum()))
            cases.append(dict(day=row.day,horizon=h,model='coefficient_and_gjr_parameter_mixture',parameter_draw=-1,law=len(lawbook),**score(law,actual,h)));lawbook.append(law)
        states_archive.append(dict(day=row.day,parameters=parameters,conditional_draws_per_parameter=1024,common_seed=shared['seed']))
        print('Persistent coefficient/GJR parameter mixture complete:',row.day,flush=True)
    write('precision/parameter-cases.csv.gz',pd.DataFrame(cases));store('precision/parameter-laws.npz',lawbook);save('precision/parameter-states.json',states_archive)
    save('precision/contract.json',dict(recorded_at_utc=now(),representative_origins=selected.day.tolist(),selection='Fixed evenly spread original monthly indices0,43,86,130,173,216; chosen before scores.',
        simulation_draws=[1024,4096,16384],independent_seeds=2,models=names,
        parameters='Sixteen coefficient andGJR parameter refits from already registered five-session blocks; parameter vector held fixed for each complete21-session path. Conditional current volatility state filtered using actual PAST returns only. All parameter laws share same1024 innovations, reducing MonteCarlo confounding of parameter spread.',
        warning='Representative six-origin numerical sensitivity is not an additional market validation sample or an estimator of population significance. Two seeds do not justify a precise numerical confidence interval. Full-market uncertainty still uses original265/217 origins and dependent blocks.'))

if __name__=='__main__':main()
