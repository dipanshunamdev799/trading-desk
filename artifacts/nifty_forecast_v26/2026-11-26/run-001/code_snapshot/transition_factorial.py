"""Registered H04 fitted recursion × innovation family diagnostic; no new fits."""
import copy,joblib
from .forensic_common import *
from .transitions import normal_filter,NORMAL_ABS
from .geometry import describe
from research.nifty_forecast_v25 import generate as original

def main():
    if (OUT/'transitions/factorial-cases.csv.gz').exists():raise RuntimeError('Preserve completed crossed-family diagnostic')
    prep=joblib.load(OUT/'database/preparation.joblib');frame=prep['frame'];states=joblib.load(V25/'models/preparation.joblib')['states'];fits=json.loads((OUT/'transitions/gaussian-monthly-fits.json').read_text());r=frame.daily_log.to_numpy()
    original.SPECS['V26_StudentFit_NormalNoise']=('zero','egarch','normal','hold');original.SPECS['V26_NormalFit_StudentNoise']=('zero','egarch','student','hold')
    refs=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz');refs=refs[(refs.horizon.eq(5)&refs.model.eq('V23_distribution'))|(refs.horizon.eq(21)&refs.model.eq('V23_sign'))]
    save('transitions/factorial-registration.json',dict(recorded_before_generation_utc=now(),parent_hypothesis='H04',new_fits=0,scope='Required2x2mechanismattribution,notnewoptimizedcandidatefamily.',factor1='HistoricalGaussianvsStudent6likelihoodfitanditsownfilteredoriginvariance',factor2='Sampledvariance1GaussianvsStudent6futureinnovations',centering='EachfittedrecursionretainsitsoriginalEabscenter(.79788456Gaussian,.75Student6),evenwhenthesimulationdriveriscrossed. Thuscrossedarmsdeliberatelymismatchconditionalcalibration;driverchangescanalterexpectedlogvariance,notjusttailthickness. Noquietrecenter/refit.',budgets='Original265/217origins,1024commonrandoms,zero-location,historicalcandleexcursionssame.'))
    rows=[];laws=[];recipes=[]
    for count,(day,group) in enumerate(refs.groupby('day',sort=True)):
        i=frame.index.get_loc(day);s=states[i];fit=fits[day[:7]];params=copy.deepcopy(fit['parameters']);params['next_variance']=float(normal_filter(r[int(fit['training'][0]):i]*100,params,params['initial'])[-1])/10000
        params['mu']+=params['alpha']*(.75-NORMAL_ABS)/(1-params['beta']);normal=copy.deepcopy(s);normal['process']['egarch']=params
        for name,state,key in [('StudentFit_GaussianNoise',s,'V26_StudentFit_NormalNoise'),('GaussianFit_Student6Noise',normal,'V26_NormalFit_StudentNoise')]:
            path,recipe=original.simulate(state,frame,i,key);recipes.append(dict(day=day,model=name,seed=recipe['seed'],draws=1024,path_sha256=recipe['path_sha256'],fit_month=day[:7],recursion_center=.75 if name.startswith('StudentFit') else NORMAL_ABS))
            for case in group.itertuples():
                h=int(case.horizon);g=describe(path[:,:h].astype(float));actual=describe(original.actual_path(frame,i,h));law=Law.build(g['terminal']);rv=Law.build(g['rv']);lo,hi=rv.quantiles([.1,.9]);mean=rv.moments()[0];q=(actual['rv'][0]/mean)**2;anchor=original.trailing_risk(frame,i,h)
                row=dict(day=day,horizon=h,cohort=case.cohort,target=case.target,model=name,clock='native_0910',law=len(laws),**score(law,float(case.actual),h),rv_mean=mean,rv_actual=float(actual['rv'][0]),rv_crps=rv.crps(float(actual['rv'][0])),rv_mae=abs(mean-actual['rv'][0]),rv_cover80=int(lo<=actual['rv'][0]<=hi),rv_width80=hi-lo,variance_qlike=q-np.log(q)-1)
                for target,k,mult in [('expand25','rv',1.25),('expand50','rv',1.5),('contract20','rv',.8)]:
                    pred=g[k]>mult*anchor if target!='contract20' else g[k]<mult*anchor;truth=actual[k][0]>mult*anchor if target!='contract20' else actual[k][0]<mult*anchor;p=float(pred.mean());prob=np.clip(p,1e-5,1-1e-5);row.update({target+'_p':p,target+'_event':bool(truth),target+'_brier':(p-truth)**2,target+'_log_loss':float(-np.log(prob if truth else 1-prob))})
                rows.append(row);laws.append(law)
        if (count+1)%75==0:print('CrossedEGARCHfit/innovationdiagnostics',count+1,'/265',flush=True)
    write('transitions/factorial-cases.csv.gz',pd.DataFrame(rows));store('transitions/factorial-endpoint-laws.npz',laws);save('transitions/factorial-path-recipes.json',recipes)
    all_=pd.concat([pd.read_csv(OUT/'transitions/cases.csv.gz'),pd.DataFrame(rows)],ignore_index=True);metrics=['brier','crps','rv_mae','rv_crps','variance_qlike','rv_cover80','rv_width80','expand25_brier','expand50_brier','contract20_brier']
    write('transitions/factorial-summary.csv',all_.groupby(['horizon','model'],as_index=False)[metrics].mean())
    strong_intervals(all_)
    save('transitions/factorial-receipt.json',dict(recorded_at_utc=now(),new_parameter_fits=0,complete_endpoint_laws=len(rows),parent_monthly_fits=20,conditional_mismatch_explicit=True,exact_finite_laws=True))
    print('Crossedlikelihood/innovationdiagnosticscomplete:',len(rows),'laws;nonewfits.',flush=True)

def strong_intervals(new):
    prior=pd.read_csv(OUT/'reproduction/path-cases.csv.gz');point=pd.read_csv(OUT/'reproduction/point-risk-cases.csv.gz');rows=[]
    for h,g in new.groupby('horizon'):
        names=sorted(g.model.unique())
        for metric in ['rv_mae','rv_crps','variance_qlike','expand25_brier']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index()
            refs={}
            for model in ['V24_india_independent_days_v23_shape','V24_student_t_gjr_same_anchor_v23_shape','V24_constant_vol_diffusion_unchanged']:
                pg=prior[prior.horizon.eq(h)&prior.model.eq(model)].set_index('day').reindex(mat.index)
                refs[model]=pg['expansion_brier' if metric=='expand25_brier' else metric].to_numpy()
            if metric in ['rv_mae','variance_qlike','expand25_brier']:
                for model in ['GJR','student_EGARCH','fixed_iv_rv']:
                    pg=point[point.horizon.eq(h)&point.model.eq(model)].set_index('day').reindex(mat.index);refs['protected_point_'+model]=pg[dict(rv_mae='mae',variance_qlike='qlike',expand25_brier='brier')[metric]].to_numpy()
            for ref,values in refs.items():
                for block in [21,42]:
                    ci=block_intervals(values[:,None]-mat.to_numpy(),block,261126+h+block);ci['horizon']=h;ci['metric']=metric;ci['model']=mat.columns.tolist();ci['reference']=ref;ci['source_clock']='08:55carriedto09:10' if ref.startswith('protected_point') else 'V24savedsourceclock';rows.append(ci)
    write('transitions/strong-reference-intervals.csv.gz',pd.concat(rows,ignore_index=True))

if __name__=='__main__':main()
