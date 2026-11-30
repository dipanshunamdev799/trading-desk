"""H04 matched Gaussian/Student volatility transition laws on original origins."""
import copy,joblib
from scipy.optimize import minimize
from .forensic_common import *
from .geometry import describe
from .generate import geometry_score
from .database import eligible
from research.nifty_forecast_v25 import generate as original

NORMAL_ABS=float(np.sqrt(2/np.pi))
MODELS=['Gaussian_EGARCH','Student6_EGARCH','Student6_GJR','raw_IV_Student6','fixed75IV25RMS_Student6']

def normal_filter(percent,parameters,initial):
    mu,beta,alpha,leverage=[parameters[k] for k in ['mu','beta','alpha','leverage']];z=np.empty(len(percent)+1);z[0]=np.log(initial)
    for j,value in enumerate(percent):
        shock=float(np.clip(value*np.exp(-.5*z[j]),-8,8));z[j+1]=float(np.clip((1-beta)*mu+beta*z[j]+alpha*(abs(shock)-NORMAL_ABS)+leverage*shock,-5,5))
    return np.exp(z)

def normal_fit(r):
    percent=np.asarray(r)*100;initial=max(float(np.mean(percent[:25]**2)),.06);guess=[np.log(max(.06,np.var(percent))),.92,.15,-.05]
    bounds=[(-4,3),(.12,.987),(.012,.55),(-.38,.24)]
    def unpack(v):return dict(mu=float(v[0]),beta=float(v[1]),alpha=float(v[2]),leverage=float(v[3]))
    def objective(v):
        variance=normal_filter(percent,unpack(v),initial)[:-1];shock=percent/np.sqrt(variance)
        return float(np.mean(.5*(np.log(2*np.pi)+shock[12:]**2+np.log(variance[12:]))))
    fit=minimize(objective,guess,bounds=bounds,method='L-BFGS-B',options={'maxiter':40,'ftol':1e-8})
    return unpack(fit.x)|dict(form='egarch',distribution='normal',nu=6.,skew=0.,exog='none',initial=initial,optimizer_ok=bool(fit.success),objective=float(fit.fun),message=str(fit.message),expected_absolute_normal=NORMAL_ABS,raw_parameters=fit.x.tolist())

def main():
    assert (OUT/'registration.json').exists()
    if (OUT/'transitions/cases.csv.gz').exists():raise RuntimeError('Preserve completed volatility transition experiment')
    prep=joblib.load(OUT/'database/preparation.joblib');frame=prep['frame'];data=prep['datasets'];old=joblib.load(V25/'models/preparation.joblib');states=old['states'];r=frame.daily_log.to_numpy();fits={}
    source_paths=[ROOT/'research/nifty_forecast_v26/geometry.py',ROOT/'research/nifty_forecast_v26/generate.py',ROOT/'research/nifty_forecast_v25/generate.py',V25/'models/preparation.joblib',V25/'database/daily-observations.csv']
    source_hashes={str(p.relative_to(ROOT)):sha(p) for p in source_paths}
    save('transitions/registration.json',dict(recorded_before_fit_utc=now(),parent_hypothesis='H04',models=MODELS,draws=1024,Gaussian_centering=NORMAL_ABS,Student6_centering=.75,fit_rule='Same20V25monthlytrainingindices,Ridge-freeGaussianlikelihood,4EGARCHparameters,samebounds,40optimizeriterations,nohyperparametersearch.',thresholds='Originalpast-hRMSexpansion25/50/contraction20;training-only75thpercentilefullymaturedhorizonRVhighstate; mainrootgeometryevents reused.',source_hashes=source_hashes,scope='Fullpath forecastlaws,not chi-square-mapped protected pointprobabilities. RawIVand75/25IV/RMS produceconstantconditionaldailyvarianceStudent6pathlaws; distinguishedfromearlierpointBernoullireferences.'))
    for month,m in old['monthly'].items():
        ix=np.asarray(m['training'],int);p=normal_fit(r[ix]);fits[month]=dict(training=ix,fit_last=m['fit_last'],parameters=p)
    save('transitions/gaussian-monthly-fits.json',fits)
    # Process-local model registry extension; no source file/global state in any
    # other process or any predecessor artifact is modified.
    original.SPECS['V26_Gaussian_EGARCH']=('zero','egarch','normal','hold')
    index=pd.read_csv(V25/'paths/index.csv');ref=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz');ref=ref[(ref.horizon.eq(5)&ref.model.eq('V23_distribution'))|(ref.horizon.eq(21)&ref.model.eq('V23_sign'))]
    rows=[];laws=[];recipes=[]
    for count,day in enumerate(index.day):
        i=frame.index.get_loc(day);s=states[i];month=day[:7];fit=fits[month];params=copy.deepcopy(fit['parameters']);start=int(fit['training'][0]);params['next_variance']=float(normal_filter(r[start:i]*100,params,params['initial'])[-1])/10000
        effective=copy.deepcopy(params);effective['mu']=params['mu']+params['alpha']*(.75-NORMAL_ABS)/(1-params['beta'])
        gaussian=copy.deepcopy(s);gaussian['process']['egarch']=effective
        paths={};pathrecipes={}
        for name,ss,key in [('Gaussian_EGARCH',gaussian,'V26_Gaussian_EGARCH'),('Student6_EGARCH',s,'zero_egarch_student'),('Student6_GJR',s,'zero_gjr_student'),('raw_IV_Student6',s,'zero_iv_student')]:paths[name],pathrecipes[name]=original.simulate(ss,frame,i,key)
        for case in ref[ref.day.eq(day)].itertuples():
            h=int(case.horizon);d=data[h];tr=eligible(d,i);cut=float(np.quantile(d['geometry']['rv'][tr],.75));anchor=float(d['anchor'][i]);actual=describe(d['paths'][i:i+1]);ss=copy.deepcopy(s)
            iv=s['iv_sigma']*np.sqrt(252);ss['iv_sigma']=float(np.sqrt(.75*iv*iv+.25*anchor*anchor)/np.sqrt(252))
            paths['fixed75IV25RMS_Student6'],pathrecipes['fixed75IV25RMS_Student6']=original.simulate(ss,frame,i,'zero_iv_student')
            for name in MODELS:
                p=paths[name][:,:h].astype(float);g=describe(p);w=np.full(len(p),1/len(p));law=Law.build(g['terminal']);v=geometry_score(g,w,actual,h,anchor,cut)
                rows.append(dict(day=day,horizon=h,target=case.target,cohort=case.cohort,clock='native_0910',model=name,law=len(laws),issue_ns=int(case.issue_ns),mature_ns=int(case.mature_ns),latest_mature_ns=int(s['latest_mature_ns']),highcut=cut,anchor=anchor,**score(law,float(case.actual),h),**v));laws.append(law)
                recipes.append(dict(day=day,horizon=h,model=name,origin=i,path_sha256=pathrecipes[name]['path_sha256'],source_seed=pathrecipes[name]['seed'],draws=1024,Gaussian_fit_month=month if name=='Gaussian_EGARCH' else None,Gaussian_original_mu=params['mu'] if name=='Gaussian_EGARCH' else None,Gaussian_simulation_effective_mu=effective['mu'] if name=='Gaussian_EGARCH' else None,next_variance=params['next_variance'] if name=='Gaussian_EGARCH' else None,iv_sigma=ss['iv_sigma'] if name=='fixed75IV25RMS_Student6' else s['iv_sigma'],highcut_training=tr.tolist()))
        if (count+1)%50==0:print('Matched volatility transitions',count+1,'/265',flush=True)
    write('transitions/cases.csv.gz',pd.DataFrame(rows));store('transitions/endpoint-laws.npz',laws);save('transitions/path-recipes.json',recipes)
    table=pd.DataFrame(rows);metrics=['brier','crps','rv_crps','rv_mae','rv_cover80','rv_width80','variance_qlike']+[k for k in table if k.endswith(('_brier','_log_loss')) and k.split('_p')[0] not in ['']]
    metrics=list(dict.fromkeys(metrics));summary=[]
    for (h,name),g in table.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:summary.append(dict(horizon=h,model=name,scope=scope,n=len(t),**{k:float(t[k].mean()) for k in metrics}))
    write('transitions/summary.csv',pd.DataFrame(summary));risksets=[]
    for (h,name),g in table.groupby(['horizon','model']):
        for target in ['expand25','expand50','contract20','high_state','enter_high','persist_high','concentrated']:
            t=g[g[target+'_eligible'].astype(bool)] if target in ['enter_high','persist_high'] else g
            risksets.append(dict(horizon=h,model=name,event=target,n=len(t),event_rate=float(t[target+'_event'].mean()) if len(t) else np.nan,mean_probability=float(t[target+'_p'].mean()) if len(t) else np.nan,brier=float(t[target+'_brier'].mean()) if len(t) else np.nan,log_loss=float(t[target+'_log_loss'].mean()) if len(t) else np.nan))
    write('transitions/eligible-event-summary.csv',pd.DataFrame(risksets));bounds=[]
    for h,g in table.groupby('horizon'):
        for metric in ['rv_mae','rv_crps','variance_qlike','expand25_brier','expand50_brier','contract20_brier','high_state_brier','enter_high_brier','persist_high_brier','concentrated_brier']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=[m for m in MODELS if m!='Student6_EGARCH']
            for b in [21,42]:
                ci=block_intervals(mat.Student6_EGARCH.to_numpy()[:,None]-mat[names].to_numpy(),b,261126+h+b);ci['model']=names;ci['horizon']=h;ci['metric']=metric;ci['reference']='Student6_EGARCH';bounds.append(ci)
    write('transitions/paired-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    assert source_hashes=={str(p.relative_to(ROOT)):sha(p) for p in source_paths},'Source changed during transition experiment'
    save('transitions/receipt.json',dict(recorded_at_utc=now(),monthly_gaussian_fits=len(fits),successful_gaussian_fits=sum(bool(v['parameters']['optimizer_ok']) for v in fits.values()),complete_endpoint_laws=len(rows),full_joint_laws_reconstructible=True,source_hashes=source_hashes,Gaussian_filter_center=NORMAL_ABS,simulation_intercept_compensation='mu_eff=mu_gauss+alpha*(.75-sqrt(2/pi))/(1-beta), leavingGaussianinitialvariancefilteredunderoriginalmu. This exactlycorrectsunchangedoldsimulatorcenter.75 fornormalinnovations.',all_sources_stable=True,no_predecessor_file_mutation=True))
    print('Volatility transition experiment complete:',len(rows),'laws;',len(fits),'Gaussianmonthlyfits.',flush=True)

if __name__=='__main__':main()
