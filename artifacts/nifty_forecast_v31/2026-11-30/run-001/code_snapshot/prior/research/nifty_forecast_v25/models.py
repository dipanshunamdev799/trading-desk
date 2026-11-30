"""Training-only daily heads and fitted likelihood-score state recursions."""
import gzip,joblib
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import norm,t as student
from .common import *
from .database import load,FIELDS,STATES
from research.nifty_forecast_v14.volatility import filter_garch,fitted_variables,innovations_logpdf
from .laws import Law,score,sign_projection,store

def ridge_fit(x,y,penalty=125.,weights=None):
    x=np.asarray(x,float);y=np.asarray(y,float)
    valid=np.isfinite(x).sum(axis=0)>=12;indices=[];seen=set()
    for k in np.flatnonzero(valid):
        key=np.nan_to_num(x[:,k],nan=1e100).tobytes()
        if key not in seen:indices.append(k);seen.add(key)
    a=x[:,indices];center=np.nanmedian(a,axis=0);scale=np.nanstd(a,axis=0).clip(.000001)
    z=np.clip((np.where(np.isfinite(a),a,center)-center)/scale,-4,4)
    design=np.c_[np.ones(len(x)),z];reg=np.diag([25.]+[penalty]*len(indices))
    w=np.ones(len(x)) if weights is None else np.asarray(weights,float)
    beta=np.linalg.solve((design*w[:,None]).T@design+reg,(design*w[:,None]).T@y)
    return dict(indices=np.array(indices,int),center=center,scale=scale,beta=beta,n=len(x))

def apply(m,x):
    v=np.asarray(x,float)[...,m['indices']]
    z=np.clip((np.where(np.isfinite(v),v,m['center'])-m['center'])/m['scale'],-4,4)
    return m['beta'][0]+z@m['beta'][1:]

def standardize_state(m,x):
    a=np.asarray(x,float);center=np.zeros(a.shape[-1]);scale=np.ones(a.shape[-1])
    center[m['indices']]=m['center'];scale[m['indices']]=m['scale']
    return np.clip((np.where(np.isfinite(a),a,center)-center)/scale,-4,4),center,scale

def fit_process(r,kind):
    # Exact V14 parameterization/filter, newly fitted solely to earlier DAILY
    # returns. KeepStudent6 fixed so recursive shape controls are comparable.
    percent=np.asarray(r,float)*100;initial=max(float(np.mean(percent[:25]**2)),.06)
    eg=kind=='egarch';asymmetric=kind!='garch';spec=('egarch' if eg else 'gjr','student','none',252,asymmetric)
    guess=[np.log(max(.06,np.var(percent))),.92,.15,-.05] if eg else [-3.6,.15,2.7,-.35 if asymmetric else -15.]
    bounds=[(-4,3),(.12,.987),(.012,.55),(-.38,.24)] if eg else [(-8,1),(-5,3),(-1,5),(-5,3) if asymmetric else (-15,-15)]
    def parameters(v):return fitted_variables([*v,6.] if eg else [*v,-15.,6.,0.],spec)
    def objective(v):
        p=parameters(v);variance=filter_garch(percent,np.zeros(len(percent)),p,initial)[:-1]
        return float(-np.mean(innovations_logpdf(percent[12:]/np.sqrt(variance[12:]),'student',6,0)-.5*np.log(variance[12:])))
    fitted=minimize(objective,guess,bounds=bounds,method='L-BFGS-B',options={'maxiter':40,'ftol':1e-8})
    p=parameters(fitted.x);p.update(initial=initial,optimizer_ok=bool(fitted.success),objective=float(fitted.fun),message=str(fitted.message))
    return p

def gas_filter(r,base_sigma,gains,mode,return_path=False):
    """Student6 score; location and log-scale only, filtered rather than smoothed."""
    m=0.;f=np.log(base_sigma);ll=0.;states=[]
    a,b=gains
    for v in r:
        sigma=np.exp(f);z=(v-m)/sigma
        ll+=float(student.logpdf(z/np.sqrt(4/6),6)-np.log(sigma*np.sqrt(4/6)))
        if return_path:states.append((m,sigma))
        location_score=7*z/(4+z*z)
        scale_score=7*z*z/(4+z*z)-1
        if mode!='scale':m=float(np.clip(.97*m+a*sigma*location_score,-.004,.004))
        if mode!='location':f=float(np.clip(.97*f+.03*np.log(base_sigma)+b*scale_score,np.log(.0015),np.log(.05)))
    return (m,float(np.exp(f)),ll,states)

def fit_gas(r,mode):
    sigma=max(.002,float(np.std(r)))
    bounds=[(0,.10) if mode!='scale' else (0,0),(0,.15) if mode!='location' else (0,0)]
    fit=minimize(lambda g:-gas_filter(r,sigma,g,mode)[2]/len(r),[.015 if mode!='scale' else 0,.035 if mode!='location' else 0],bounds=bounds,method='L-BFGS-B',options={'maxiter':30,'ftol':1e-8})
    return dict(gains=fit.x,base_sigma=sigma,mode=mode,ok=bool(fit.success),objective=float(fit.fun),message=str(fit.message))

def fit_state_transition(x,r,sigma,baseline,train):
    # External states four-dimensional; price/vol features evolve endogenously
    # in simulation and are not independently invented by this VAR.
    current=x[train,:4];center=np.nanmedian(current,axis=0)
    center=np.where(np.isfinite(center),center,0.);scale=np.nanstd(current,axis=0)
    scale=np.where(np.isfinite(scale)&(scale>1e-6),scale,1.)
    z=np.clip((np.where(np.isfinite(x[:,:4]),x[:,:4],center)-center)/scale,-4,4)
    eligible=train[(train+1<len(x))&(np.isfinite(baseline[train]))]
    if len(eligible)<30:return dict(center=center,scale=scale,A=np.eye(4)*.8,residuals=np.zeros((1,5)),training=eligible)
    a=z[eligible];b=z[eligible+1]
    A=np.linalg.solve(a.T@a+25*np.eye(4),a.T@b+25*.8*np.eye(4))
    radius=float(max(abs(np.linalg.eigvals(A))))
    if radius>.98:A*=.98/radius
    err=np.c_[np.clip((r[eligible]-baseline[eligible])/sigma[eligible],-8,8),b-a@A]
    err-=err.mean(axis=0);err[:,0]/=max(.1,err[:,0].std())
    return dict(center=center,scale=scale,A=A,residuals=err,training=eligible,spectral_radius=float(max(abs(np.linalg.eigvals(A)))))

def main():
    if (OUT/'models/preparation.joblib').exists():raise RuntimeError('Preserve completed model preparation')
    f=load();n=len(f);r=f.daily_log.to_numpy();sigma=f.trailing_sigma.to_numpy();x=f[FIELDS].to_numpy(float)
    forecasts=[];laws=[];states={};baseline=np.full(n,np.nan);standardized=np.full(n,np.nan);innov=np.full(n,np.nan)
    records=[];cache={};monthly={};grid=(np.arange(513)+.5)/513
    normal=norm.ppf(grid);tshock=student.ppf(grid,6)*np.sqrt(4/6)
    ylabels={h:np.array([np.sum(r[i:i+h]) if i+h<=n and np.isfinite(r[i:i+h]).all() else np.nan for i in range(n)]) for h in [1,3,5,21]}
    days=f.index.to_numpy(dtype='U10')
    for i in range(n):
        tr=np.flatnonzero((np.arange(n)<i)&np.isfinite(r)&np.isfinite(sigma))[-252:]
        if len(tr)<60 or not np.isfinite(sigma[i]):continue
        assert f.mature_ns.iloc[tr].max()<f.snapshot_ns.iloc[i]
        s=float(max(.002,sigma[i]));m=ridge_fit(x[tr],r[tr]/sigma[tr]);mu=float(np.clip(apply(m,x[i])*s,-.004,.004))
        baseline[i]=mu;innov[i]=r[i]-mu;standardized[i]=innov[i]/s
        month=days[i][:7]
        if month not in monthly:
            a=np.flatnonzero((np.arange(n)<i)&np.isfinite(r))[-252:];past=r[a]
            processes={k:fit_process(past,k) for k in ['garch','gjr','egarch']}
            gas={k:fit_gas(past,k) for k in ['location','scale','joint']}
            monthly[month]=dict(training=a,processes=processes,gas=gas,fit_last=days[a[-1]])
            print('Prepared past-only distribution states:',month,flush=True)
        pars=monthly[month];start=int(pars['training'][0]);process={}
        for k,p in pars['processes'].items():
            v=float(filter_garch(100*r[start:i],np.zeros(i-start),p,p['initial'])[-1])/10000
            process[k]=p|dict(next_variance=v)
        gs={}
        for k,g in pars['gas'].items():
            a,b,_,_=gas_filter(r[start:i],g['base_sigma'],g['gains'],k)
            gs[k]=g|dict(next_mu=a,next_sigma=b)
        earlier=np.flatnonzero((np.arange(n)<i)&np.isfinite(standardized))[-252:]
        empirical=standardized[earlier].copy()
        empirical=(empirical-empirical.mean())/max(.1,empirical.std()) if len(empirical)>=30 else tshock
        ar=ridge_fit(x[tr,-2:-1],r[tr]/sigma[tr]);ar_mu=float(np.clip(apply(ar,x[i,-2:-1])*s,-.004,.004))
        retrain=np.flatnonzero((np.arange(n)<i)&np.isfinite(innov)&np.isfinite(sigma))[-252:]
        z=np.c_[pd.Series(standardized).shift(),pd.Series(abs(standardized)).shift(),pd.Series(standardized).shift().rolling(5).mean(),x[:,:3]]
        ir=ridge_fit(z[retrain],innov[retrain]/sigma[retrain]) if len(retrain)>=60 else None
        residual_mu=float(np.clip(mu+float(apply(ir,z[i]))*s,-.004,.004)) if ir else mu
        cards={'zero_trailing_gaussian':(0.,s,normal),'historical_drift_gaussian':(.3*np.mean(r[tr[-126:]]),s,normal),
            'daily_ar_gaussian':(ar_mu,s,normal),'daily_structural_gaussian':(mu,s,normal),'innovation_regression_gaussian':(residual_mu,s,normal),
            'zero_empirical_symmetric':(0.,s,np.r_[empirical,-empirical]),'structural_empirical_asymmetric':(mu,s,empirical)}
        for k,p in process.items():cards['zero_'+k+'_student']=(0.,np.sqrt(p['next_variance']),tshock)
        for k,g in gs.items():cards['gas_'+k]=(g['next_mu'],g['next_sigma'],tshock)
        for name,(location,scale,shock) in cards.items():
            law=Law.build(np.expm1(np.clip(location+scale*shock,-2,1)))
            density=float(student.logpdf((r[i]-location)/(scale*np.sqrt(4/6)),6)-np.log(scale*np.sqrt(4/6))) if ('student' in name or name.startswith('gas_')) else float(norm.logpdf(r[i],location,scale)) if 'gaussian' in name else np.nan
            forecasts.append(dict(day=days[i],origin_index=i,model=name,issue_ns=int(f.issue_ns.iloc[i]),snapshot_ns=int(f.snapshot_ns.iloc[i]),mature_ns=int(f.mature_ns.iloc[i]),law=len(laws),mu_log=location,sigma_log=scale,negative_log_density=-density,**score(law,float(np.expm1(r[i])),1)))
            laws.append(law)
        probability=float(((r[tr[-126:]]>0).sum()+10)/(min(126,len(tr))+20))
        law=sign_projection(Law.build(np.expm1(s*normal)),probability)[0]
        forecasts.append(dict(day=days[i],origin_index=i,model='historical_beta_sign',issue_ns=int(f.issue_ns.iloc[i]),snapshot_ns=int(f.snapshot_ns.iloc[i]),mature_ns=int(f.mature_ns.iloc[i]),law=len(laws),mu_log=np.nan,sigma_log=s,negative_log_density=np.nan,**score(law,float(np.expm1(r[i])),1)));laws.append(law)
        heads={}
        for h,y in ylabels.items():
            eligible=np.flatnonzero((np.arange(n)+h<=i)&np.isfinite(y)&np.isfinite(sigma))[-252:]
            if len(eligible)<60:continue
            model=ridge_fit(x[eligible],y[eligible]/(h*sigma[eligible]))
            pred=float(np.clip(apply(model,x[i])*s,-.004,.004))
            heads[h]=dict(model=model,mu_daily=pred,training=eligible)
        rr=[];cc=[]
        for h,y in ylabels.items():
            ix=np.flatnonzero((np.arange(n)+h<=i)&np.isfinite(y)&np.isfinite(sigma))[-252:]
            rr.extend(ix);cc.extend([h]*len(ix))
        rr=np.array(rr);cc=np.array(cc)
        if len(np.unique(rr))>=60:
            w=1/np.bincount(rr,minlength=n)[rr]
            target=np.array([ylabels[h][j]/(h*sigma[j]) for j,h in zip(rr,cc)])
            model=ridge_fit(x[rr],target,weights=w)
            heads['pooled']=dict(model=model,mu_daily=float(np.clip(apply(model,x[i])*s,-.004,.004)),training=rr,training_horizons=cc,training_weights=w)
        # A missing future external state never enters transition estimation.
        transition=fit_state_transition(x,r,np.maximum(sigma,.002),baseline,tr[tr<i-1])
        rng=np.random.default_rng(SEED+i+270);block=5
        betas=[];training_boot=[]
        for j in range(16):
            ids=(rng.integers(len(tr),size=int(np.ceil(len(tr)/block)))[:,None]+np.arange(block))%len(tr);ix=tr[ids.ravel()[:len(tr)]]
            boot=ridge_fit(x[ix],r[ix]/sigma[ix]);betas.append(boot);training_boot.append(ix)
        states[i]=dict(day=days[i],training=tr,ridge=m,mu=mu,ar_mu=ar_mu,innovation_mu=residual_mu,sigma=s,process=process,gas=gs,
            empirical=empirical,empirical_origin_indices=earlier,heads=heads,transition=transition,bootstrap=betas,bootstrap_training=training_boot,
            iv_sigma=float(f.iv_prev.iloc[i]/np.sqrt(252)) if np.isfinite(f.iv_prev.iloc[i]) and f.iv_prev.iloc[i]>0 else s,
            latest_mature_ns=int(f.mature_ns.iloc[tr].max()),feature_row=x[i])
        base_law=Law.build(np.expm1(mu+s*normal));actual=np.expm1(r[i]);am,av=base_law.moments()
        records.append(dict(day=days[i],origin_index=i,baseline='daily_structural_gaussian',expected_return=am,predictive_sd=np.sqrt(av),actual_return=actual,
            innovation=actual-am,standardized_innovation=(actual-am)/max(np.sqrt(av),1e-6),mu_log=mu,log_innovation=innov[i],standardized_log_innovation=standardized[i],
            prior_count=len(tr),last_mature_ns=int(f.mature_ns.iloc[tr].max()),snapshot_ns=int(f.snapshot_ns.iloc[i]),issue_ns=int(f.issue_ns.iloc[i])))
    checkpoint=OUT/'models/preparation.joblib';checkpoint.parent.mkdir(parents=True,exist_ok=True)
    joblib.dump(dict(states=states,monthly=monthly,fields=FIELDS),checkpoint,compress=3)
    write('daily/cases.csv.gz',pd.DataFrame(forecasts));store('daily/laws.npz',laws)
    write('database/prequential-innovations.csv',pd.DataFrame(records))
    save('models/feature-definitions.json',dict(fields=FIELDS,external_states=STATES,gas_source='https://doi.org/10.1002/jae.1279',gas_score='nu=6 standardized t: score_mu=7z/(4+z²),score_logsigma=7z²/(4+z²)-1; location scaling sigma; persistence.97; at most2fitted gains.',
        garch='Reuse exact V14 variance parameterization and filter; refit from prior daily returns with fixedStudent6, monthly schedule. These are established controls, not a new mechanism.',
        baseline_innovation='Arithmetic observed return minus prequential structural Gaussian expected arithmetic return; standardize by its own predictive arithmetic SD. Log residuals are stored separately.',
        causal='Each origin state contains every exact training index. Future state transition errors require both next state and daily outcome observed before cutoff. No smoothing.',
        failures='Optimizer success flags/messages retained for every monthly fit; finite terminal iterates used under fixed bounds, no quiet penalty changes.'))
    p=OUT/'models/preparation.joblib';joblib.dump(dict(states=states,monthly=monthly,fields=FIELDS),p,compress=3)
    with gzip.open(OUT/'models/fitted-states.json.gz','wt',encoding='utf-8') as out:json.dump(dict(states=states,monthly=monthly),out,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v))
    print('Daily preparation complete:',len(states),'causal states;',len(forecasts),'daily laws.',flush=True)

if __name__=='__main__':main()
