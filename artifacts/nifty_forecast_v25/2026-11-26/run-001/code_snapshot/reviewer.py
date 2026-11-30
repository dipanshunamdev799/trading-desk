"""Independent read-only verification of V25 units, chronology and exact laws.

This reviewer never calls an experiment writer or changes a fitted model.
``--stable-only`` audits daily/synthetic material while a registered recursive
engineering correction is running. The full invocation checks every casebook.
"""
import gzip
import importlib.util
import joblib
from scipy.integrate import quad
from scipy.special import ndtr,log_ndtr
from scipy.stats import t as student
from .common import *
from .database import load,FIELDS
from .synthetic import lognormal_score,simulate_environment
from .models import ridge_fit,apply
from .generate import simulate,common_random
from .laws import Law

REVIEWED=['models.py','generate.py','database.py','diagnostics.py','precision.py','evidence.py','synthetic.py','gap_controls.py','laws.py','common.py','reviewer.py']


def independent_discrete_crps(x,w,y):
    """Integrate the step CDF; distinct from the law's pair-distance formula."""
    ix=np.argsort(x,kind='stable');x=x[ix];w=w[ix];cdf=np.cumsum(w)[:-1]
    low=np.maximum(0,np.minimum(y,x[1:])-x[:-1]);high=np.maximum(0,x[1:]-np.maximum(y,x[:-1]))
    return float(max(0,x[0]-y)+max(0,y-x[-1])+np.sum(cdf*cdf*low+(1-cdf)**2*high))


def replay_book(cases_name,book_name):
    f=pd.read_csv(OUT/cases_name)
    with np.load(OUT/book_name,allow_pickle=False) as book:a,w,o=[book[k] for k in ['atoms','weights','offsets']]
    assert len(o)-1==len(f),cases_name
    assert np.array_equal(np.sort(f.law),np.arange(len(f))),cases_name
    assert np.isfinite(a).all() and np.isfinite(w).all() and (w>=0).all() and (a>-1).all()
    maxima={k:0. for k in ['mass','p','mean','brier','crps','mae','squared_error']}
    for row in f.itertuples(index=False):
        lo,hi=o[int(row.law):int(row.law)+2];x=a[lo:hi];ww=w[lo:hi];y=float(row.actual)
        p=float(ww[x>0].sum());mean=float(ww@x)
        result=dict(mass=float(ww.sum()-1),p=p-row.p,mean=mean-row.mean,brier=(p-(y>0))**2-row.brier,
            crps=independent_discrete_crps(x,ww,y)-row.crps,mae=abs(mean-y)-row.mae,squared_error=(mean-y)**2-row.squared_error)
        for k,v in result.items():maxima[k]=max(maxima[k],abs(v))
    assert max(maxima.values())<1e-10,(cases_name,maxima)
    return dict(cases=cases_name,law_file=book_name,rows=len(f),laws=len(o)-1,atoms=len(a),models=int(f.model.nunique()),
        horizons={str(k):int(v) for k,v in f.groupby('horizon').size().items()} if 'horizon' in f else {},
        clocks={str(k):int(v) for k,v in f.groupby('clock').size().items()} if 'clock' in f else {},maximum_errors=maxima,
        case_sha256=sha(OUT/cases_name),law_sha256=sha(OUT/book_name))


def chronology_and_units():
    f=load();prep=joblib.load(OUT/'models/preparation.joblib');states=prep['states']
    r=f.daily_log.to_numpy(float);sigma=f.trailing_sigma.to_numpy(float)
    pre=pd.read_csv(OUT/'database/prequential-innovations.csv').set_index('origin_index')
    mature=f.mature_ns.to_numpy(np.int64);snapshot=f.snapshot_ns.to_numpy(np.int64)
    np.testing.assert_allclose(f.daily_log.iloc[1:],np.log(f.close/f.close.shift()).iloc[1:],atol=2e-15,rtol=0)
    np.testing.assert_allclose(f.overnight_log.iloc[1:]+f.regular_log.iloc[1:],r[1:],atol=2e-15,rtol=0)
    expected_sigma=pd.Series(r).shift().rolling(21,min_periods=15).std().to_numpy()
    np.testing.assert_allclose(sigma,expected_sigma,atol=2e-15,rtol=0,equal_nan=True)
    source=pd.read_csv(root_for(14)/'intraday-profile.csv')
    for interval in [1,5]:
        q=source[source.interval.eq(interval)].set_index('day').raw_variance.reindex(f.index)
        np.testing.assert_allclose(f[f'intraday_rv_{interval}']**2,q,rtol=2e-12,atol=1e-15,equal_nan=True)
    baseline=np.full(len(f),np.nan);std=np.full(len(f),np.nan)
    baseline[pre.index]=pre.mu_log;std[pre.index]=pre.standardized_log_innovation
    daily=pd.read_csv(OUT/'daily/cases.csv.gz')
    with np.load(OUT/'daily/laws.npz',allow_pickle=False) as z:a,w,o=[z[k] for k in ['atoms','weights','offsets']]
    arith_max=0.;log_max=0.;empirical_max=0.;heads=0;pooled=0;bootstraps=0
    for i,st in states.items():
        tr=np.asarray(st['training'],int)
        assert (tr<i).all() and mature[tr].max()<snapshot[i]
        assert st['latest_mature_ns']==int(mature[tr].max())
        j=int(daily[daily.day.eq(f.index[i])&daily.model.eq('daily_structural_gaussian')].law.iloc[0]);lo,hi=o[j:j+2]
        mean=float(w[lo:hi]@a[lo:hi]);sd=float(np.sqrt(w[lo:hi]@((a[lo:hi]-mean)**2)));p=pre.loc[i]
        actual=float(np.expm1(r[i]));innovation=actual-mean
        arith_max=max(arith_max,abs(mean-p.expected_return),abs(sd-p.predictive_sd),abs(actual-p.actual_return),
            abs(innovation-p.innovation),abs(innovation/sd-p.standardized_innovation))
        log_max=max(log_max,abs((r[i]-st['mu'])-p.log_innovation),abs((r[i]-st['mu'])/st['sigma']-p.standardized_log_innovation))
        ei=np.asarray(st['empirical_origin_indices'],int)
        assert (ei<i).all() and np.isfinite(std[ei]).all()
        expected=(std[ei]-std[ei].mean())/max(.1,std[ei].std()) if len(ei)>=30 else student.ppf((np.arange(513)+.5)/513,6)*np.sqrt(4/6)
        empirical_max=max(empirical_max,float(np.max(abs(expected-np.asarray(st['empirical'])))))
        tt=np.asarray(st['transition']['training'],int)
        assert (tt+1<i).all() and (mature[tt]<snapshot[i]).all()
        for h,head in st['heads'].items():
            ht=np.asarray(head['training'],int)
            if h=='pooled':
                hh=np.asarray(head['training_horizons'],int);pooled+=1
                np.testing.assert_allclose(np.asarray(head['training_weights']),1/np.bincount(ht,minlength=len(f))[ht],atol=0,rtol=0)
            else:hh=np.full(len(ht),h)
            assert (ht+hh<=i).all() and (mature[ht+hh-1]<snapshot[i]).all()
            heads+=1
        for ids in st['bootstrap_training']:
            ids=np.asarray(ids,int);assert np.isin(ids,tr).all();bootstraps+=1
    assert max(arith_max,log_max,empirical_max)<2e-12
    for month,fit in prep['monthly'].items():
        first=min(i for i in states if f.index[i].startswith(month));tr=np.asarray(fit['training'],int)
        assert (tr<first).all() and mature[tr].max()<snapshot[first]
    # A closed-form lognormal is not substituted for the finite513-point
    # baseline used to define arithmetic innovations.
    return dict(observations=len(f),bounds=[f.index[0],f.index[-1]],daily_states=len(states),head_fits_checked=heads,
        date_balanced_pooled_heads=pooled,bootstrap_coefficient_fits=bootstraps,monthly_process_fits=len(prep['monthly']),
        maximum_arithmetic_unit_error=arith_max,maximum_log_innovation_error=log_max,maximum_prequential_empirical_error=empirical_max,
        information='Every daily/bootstrap/head/VAR/process label fully mature before guarded08:55. Empirical pools use only earlier prequential log errors. Arithmetic innovation moments use the actual finite baseline law.',
        intraday='Stored intraday RV is unannualized sqrt(sum intraday logreturn²). Its square plus overnight logreturn² has the same daily log² units as the forecast second moment.')


def gas_finite_difference():
    c=np.sqrt(4/6);errors=[]
    for mu in [-.004,0.,.003]:
        for sigma in [.002,.008,.03]:
            for z in [-8.,-2.,-.5,0.,.5,2.,8.]:
                y=mu+sigma*z
                def ll(m,f):return float(student.logpdf((y-m)/(np.exp(f)*c),6)-f-np.log(c))
                dm=sigma*1e-5;df=1e-5;f=np.log(sigma)
                fdmu=(ll(mu+dm,f)-ll(mu-dm,f))/(2*dm);fdscale=(ll(mu,f+df)-ll(mu,f-df))/(2*df)
                exactmu=7*z/(sigma*(4+z*z));exactscale=7*z*z/(4+z*z)-1
                errors.append((abs(fdmu-exactmu)/max(1,abs(exactmu)),abs(fdscale-exactscale)))
    a=np.asarray(errors);assert np.max(a)<2e-8,a.max(axis=0)
    return dict(points=len(errors),max_relative_mu_score_error=float(a[:,0].max()),max_logsigma_score_error=float(a[:,1].max()),
        identity='raw dlogp/dmu=7z/[sigma(4+z²)]; dlogp/dlogsigma=7z²/(4+z²)-1. The implemented location update sigma*7z/(4+z²) equals sigma² times the raw location score.',
        mode='Location-only GAS uses its fixed fitted sigma; joint GAS updates both location and log sigma using Student6 likelihood scores.')


def pairwise_small_laws():
    rng=np.random.default_rng(SEED+919);maximum=0.;count=0
    examples=[(np.array([-.025,0,.04]),np.array([.2,.1,.7]),0.)]
    for n in [2,3,7,13]:
        for unused in range(10):
            x=rng.normal(0,.04,n);w=rng.dirichlet(np.ones(n));y=float(rng.normal(0,.04));examples.append((x,w,y))
    for x,w,y in examples:
        pair=float(w@abs(x-y)-.5*np.sum(w[:,None]*w[None,:]*abs(x[:,None]-x[None,:])))
        cdf=independent_discrete_crps(x,w,y);original=Law.build(x,w).crps(y)
        maximum=max(maximum,abs(pair-cdf),abs(pair-original));count+=1
    assert maximum<1e-14
    return dict(laws=count,maximum_pairwise_CDF_and_Law_error=maximum,includes_explicit_zero_mass=True)


def path_information_and_parameters():
    f=load();prep=joblib.load(OUT/'models/preparation.joblib');states=prep['states']
    q=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');q=q[q.horizon.eq(21)&q.model.eq('V23_sign')].sort_values('day')
    positions={d:i for i,d in enumerate(f.index)};rows=[];mixes=[]
    names=['zero_gjr_student','ridge_gjr_student','gas_location','gas_scale_zero','gas_location_scale',
        'state_persistence_gjr','state_mean_revert_gjr','state_fitted_var_gjr','state_reversed_gjr','parameter_mixture_gjr']
    x=f[FIELDS].to_numpy(float)
    for day in q.day.iloc[[0,len(q)//2,-1]]:
        i=positions[day];st=states[i];tr=np.asarray(st['training'],int);n=512;random=common_random(i,n)
        poisoned=f.copy()
        for column in poisoned:
            if pd.api.types.is_numeric_dtype(poisoned[column]):poisoned.loc[poisoned.index[i:],column]=-123456
            else:poisoned.loc[poisoned.index[i:],column]='future_sentinel'
        duplicate=np.c_[x,x[:,0]];m=ridge_fit(duplicate[tr],f.daily_log.to_numpy()[tr]/f.trailing_sigma.to_numpy()[tr])
        ds=st|dict(ridge=m,feature_row=duplicate[i]);perror=float(np.max(abs(apply(st['ridge'],x[:i+1])-apply(m,duplicate[:i+1]))))
        assert perror==0
        for name in names:
            original,recipe=simulate(st,f,i,name,n,random=random)
            future,fr=simulate(st,poisoned,i,name,n,random=random)
            copied,cr=simulate(ds,f,i,name,n,random=random)
            passed=np.array_equal(original,future) and np.array_equal(original,copied)
            assert passed,(day,name)
            rows.append(dict(day=day,model=name,all_current_future_source_columns_poisoned=list(f.columns),
                current_asof_feature_row_retained=True,future_source_invariant=True,duplicate_fit_prediction_max_error=perror,
                duplicate_complete_law_invariant=True,full_OHLC_sha256=recipe['path_sha256']))
        combined,recipe=simulate(st,f,i,'parameter_mixture_gjr',n,random=random)
        reconstructed=np.empty_like(combined)
        for b,model in enumerate(st['bootstrap']):
            mu=float(np.clip(apply(model,st['feature_row'])*st['sigma'],-.004,.004))
            ss=st|dict(mu=mu)
            conditional,unused=simulate(ss,f,i,'ridge_gjr_student',n,random=random)
            take=np.arange(n)%16==b;reconstructed[take]=conditional[take]
        assert np.array_equal(combined,reconstructed)
        mixes.append(dict(day=day,parameter_states=16,draws=n,held_parameter_full_path_reconstruction_exact=True,
            full_OHLC_sha256=recipe['path_sha256']))
    save('validation/independent-path-sentinels.json',dict(tests=rows,persistent_parameter_tests=mixes))
    return dict(full_law_future_and_copy_tests=len(rows),parameter_persistence_reconstructions=len(mixes),all_exact=True,
        detailed_file='validation/independent-path-sentinels.json',source_columns=len(f.columns),models=names)


def innovation_translation_identity():
    f=load();pre=pd.read_csv(OUT/'database/prequential-innovations.csv').set_index('day')
    returns=pd.read_csv(OUT/'daily/cases.csv.gz').set_index(['day','model'])
    errors=pd.read_csv(OUT/'daily/innovation-target-cases.csv.gz').set_index(['day','model'])
    joined=returns.join(errors,how='inner',validate='one_to_one',rsuffix='_innovation');assert len(joined)==5460
    with np.load(OUT/'daily/laws.npz',allow_pickle=False) as z:a,w,o=[z[k] for k in ['atoms','weights','offsets']]
    maxima={k:0. for k in ['actual_innovation','predicted_innovation','innovation_sign_p','innovation_sign_brier','extreme_probability','extreme_brier','CRPS_translation','MAE_translation']}
    for (day,model),row in joined.iterrows():
        base=float(pre.at[day,'expected_return']);sd=float(pre.at[day,'predictive_sd']);lo,hi=o[int(row.law):int(row.law)+2]
        x=a[lo:hi]-base;ww=w[lo:hi];actual=float(row.actual-base);mean=float(ww@x);p=float(ww[x>0].sum());extreme=float(ww[abs(x)>2*sd].sum())
        values=dict(actual_innovation=actual-row.actual_innovation,predicted_innovation=mean-row.predicted_innovation,
            innovation_sign_p=p-row.innovation_sign_p,innovation_sign_brier=(p-(actual>0))**2-row.innovation_sign_brier,
            extreme_probability=extreme-row.extreme_probability,extreme_brier=(extreme-(abs(actual)>2*sd))**2-row.extreme_brier,
            CRPS_translation=row.crps-row.innovation_crps,MAE_translation=row.mae-row.innovation_mae)
        for key,value in values.items():maxima[key]=max(maxima[key],abs(float(value)))
    assert max(maxima.values())<2e-12,maxima
    return dict(rows=len(joined),maximum_errors=maxima,
        interpretation='Known date-specific translation of each law and its outcome leaves CRPS and MAE identical. Innovation CRPS/MAE are not independent confirmations of return-law skill. Innovation sign/extreme-event Brier and standardized-residual magnitude/serial questions differ.',
        density_units='negative_log_density in daily cases is the underlying continuous daily LOGreturn density, separate from the finite513-quantile support used for CRPS. Arithmetic-return density adds the log-Jacobian r to logreturn NLL; matched same-day model comparisons are unchanged.')


def quadrature_and_synthetic():
    maximum=0.;count=0
    for mu in [-.1,-.01,0.,.05]:
        for sd in [.002,.01,.08,.3]:
            for z in [-5.,-1.,0.,1.,5.]:
                actual=float(np.expm1(mu+sd*z))
                left=quad(lambda u:float(sd*np.exp(mu+sd*u+2*log_ndtr(u))),-np.inf,z,epsabs=1e-12,epsrel=1e-10)[0]
                right=quad(lambda u:float(sd*np.exp(mu+sd*u+2*log_ndtr(-u))),z,np.inf,epsabs=1e-12,epsrel=1e-10)[0]
                maximum=max(maximum,abs(lognormal_score(mu,sd,actual)['crps']-left-right));count+=1
    assert maximum<2e-11,maximum
    # "null" is a substantive environment name, not a missing CSV value.
    f=pd.read_csv(OUT/'synthetic/cases.csv.gz',keep_default_na=False,na_values=['']);first=OUT/'engineering-amendments/synthetic-first-pass'
    old=pd.read_csv(first/'cases.csv.gz',keep_default_na=False,na_values=['']);keys=['environment','replicate','origin','horizon','model']
    paired=f.merge(old,on=keys,suffixes=('','_old'),validate='one_to_one')
    unaffected=paired.environment.ne('misspecified_transition')
    fields=['actual','mu_log','sd_log','p','brier','crps']
    errors={k:float(np.max(abs(paired.loc[unaffected,k]-paired.loc[unaffected,k+'_old']))) for k in fields}
    assert max(errors.values())<1e-14,errors
    seeds=json.loads((OUT/'synthetic/recipes.json').read_text())['recipes'];changed=[];coef_error=0.
    for rec in seeds:
        if rec['environment']!='misspecified_transition':continue
        a=simulate_environment('persistent',rec['seed']);b=simulate_environment('misspecified_transition',rec['seed'])
        assert not np.array_equal(a[0],b[0]) and not np.array_equal(a[1],b[1]) and np.isnan(b[-1])
        changed.append(rec['seed'])
    lookup=paired.set_index(keys)
    for row in f[f.model.eq('direct_horizon')&f.environment.ne('misspecified_transition')].itertuples():
        d=float(np.sum(row.true_persistence**np.arange(row.horizon)))
        oldrow=lookup.loc[(row.environment,row.replicate,row.origin,row.horizon,row.model)]
        coef_error=max(coef_error,abs(row.estimated_beta*d-oldrow.estimated_beta_old*row.horizon))
    assert coef_error<1e-13
    amendment=read('engineering-amendments/synthetic-correction.json')
    registered=pd.Timestamp(amendment['recorded_before_rerun']).timestamp()
    assert (OUT/'synthetic/cases.csv.gz').stat().st_mtime>registered
    return dict(analytical_lognormal_quadrature_cases=count,maximum_crps_quadrature_error=maximum,synthetic_rows=len(f),
        environments=sorted(f.environment.unique()),replicates_per_environment=12,origins_per_rep=53,models=5,
        unaffected_seven_environment_forecast_errors=errors,distinct_threshold_nonlinear_seeds=changed,
        maximum_direct_persistence_normalized_coefficient_error=coef_error,first_pass_preserved={p.name:sha(p) for p in first.iterdir() if p.is_file()},
        correction_registered_before_saved_rerun=True,
        metadata_limitation=read('synthetic/recipes.json').get('limitations'))


def protected_thresholds():
    f=load();bench=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz');positions={d:i for i,d in enumerate(f.index)};r=f.daily_log.to_numpy()
    result=[]
    for h,name in [(5,'V23_distribution'),(21,'V23_sign')]:
        old=pd.read_csv(root_for(14)/f'targets-{h}.csv',index_col=0)
        g=bench[bench.horizon.eq(h)&bench.model.eq(name)];aerr=terr=0.;event_errors=0
        for row in g.itertuples():
            i=positions[row.day];origin=f.index[i-1];legacy=old.loc[origin]
            threshold=float(np.sqrt(252*np.mean(r[i-h:i]**2)));actual=float(np.sqrt(252*np.mean(r[i:i+h]**2)))
            terr=max(terr,abs(threshold-legacy.trailing_at_origin));aerr=max(aerr,abs(actual-legacy.volatility))
            if 'event_expand' in old:event_errors+=int((actual>=1.25*threshold)!=bool(legacy.event_expand))
            if 'event_contract' in old:event_errors+=int((actual<=.8*threshold)!=bool(legacy.event_contract))
        assert max(aerr,terr)<1e-10 and event_errors==0,(h,aerr,terr,event_errors)
        result.append(dict(horizon=h,origins=len(g),maximum_RMS_threshold_error=terr,maximum_actual_RV_error=aerr,event_mismatches=event_errors,
            origin_mapping='Native issue day -> immediately preceding observed session, then protectedV14 target row.',canonical='sqrt252*RMS last h close-to-close logreturns, expansion>=1.25×RMS and contraction<=.8×RMS.'))
    return result


def original_casebook_population():
    f=load();r=f.daily_log.to_numpy();positions={d:i for i,d in enumerate(f.index)}
    table=pd.read_csv(OUT/'primary/cases.csv.gz');bench=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz')
    reference=bench[(bench.horizon.eq(5)&bench.model.eq('V23_distribution'))|(bench.horizon.eq(21)&bench.model.eq('V23_sign'))]
    joined=table.merge(reference[['day','horizon','target','cohort','issue_ns','mature_ns','actual']],on=['day','horizon'],suffixes=('','_reference'),validate='many_to_one')
    for key in ['target','cohort','issue_ns','mature_ns']:assert (joined[key]==joined[key+'_reference']).all(),key
    assert table.model.nunique()==33 and table.clock.eq('native_0910').all()
    assert table.groupby(['horizon','model']).size().groupby(level=0).nunique().eq(1).all()
    expected={}
    for row in reference.itertuples():
        i=positions[row.day];expected[(row.day,row.horizon)]=float(np.expm1(r[i:i+row.horizon].sum()))
    discrepancy=max(abs(row.actual-expected[(row.day,row.horizon)]) for row in table.itertuples())
    assert discrepancy<2e-8
    prefixes=pd.read_csv(OUT/'primary/joint-marginals.csv.gz');segments=pd.read_csv(OUT/'primary/segments.csv.gz')
    assert prefixes.model.nunique()==segments.model.nunique()==25 and prefixes.joint.all()
    prefix_error=max(abs(row.actual-float(np.expm1(r[positions[row.day]:positions[row.day]+row.horizon].sum()))) for row in prefixes.drop_duplicates(['day','horizon']).itertuples())
    segment_error=max(abs(row.actual-float(np.expm1(r[positions[row.day]+row.first_session-1:positions[row.day]+row.last_session].sum()))) for row in segments.drop_duplicates(['day','first_session','last_session']).itertuples())
    assert max(prefix_error,segment_error)<2e-15
    old=OUT/'engineering-amendments/recursive-first-pass'
    oldcases=pd.read_csv(old/'primary/cases.csv.gz');paired=table.merge(oldcases,on=['day','horizon','model'],suffixes=('','_first'),validate='one_to_one')
    changed=['state_persistence_gjr','state_mean_revert_gjr','state_fitted_var_gjr','state_reversed_gjr','direct75_state_fitted_var_gjr25']
    unchanged=paired[~paired.model.isin(changed)];errors={k:float(np.max(abs(unchanged[k]-unchanged[k+'_first']))) for k in ['p','mean','crps','brier','mae']}
    assert max(errors.values())==0
    assert (OUT/'gap-controls/registration-amendment.json').exists()
    return dict(original_population={str(h):int(g.day.nunique()) for h,g in table.groupby('horizon')},primary_endpoint_models=33,
        primary_original_horizon_laws=len(table),joint_generators=25,direct_heads=5,endpoint_only_mixtures=3,
        joint_six_prefix_rows=len(prefixes),joint_six_segment_rows=len(segments),maximum_original_target_error=discrepancy,
        maximum_prefix_target_error=prefix_error,maximum_segment_target_error=segment_error,
        unaffected_endpoint_models=int(unchanged.model.nunique()),unaffected_endpoint_rows=len(unchanged),maximum_unaffected_endpoint_errors=errors,
        corrected_models=changed,source_clock='All primary native09:10; archived guarded08:55 predictors; exact original issues/target/maturity preserved. Earlier-clock symmetric neutral is explicitly carried forward unchanged in evidence.py.',
        known_gap_supplement='Separate late-exposed two-model supplement, not part of33 primary or H11 four-candidate search. Native component means use nine guarded predictors; post09:20 component heads remain a separate clock. gap_adjusted_daily translates the six-field total-day law; it is not a newly conditioned GIFT residual head.')


def main(stable_only=False):
    start=now();sources={n:sha(SRC/n) for n in REVIEWED};checks={}
    checks['chronology_and_units']=chronology_and_units();checks['gas_scores']=gas_finite_difference();checks['small_weighted_laws']=pairwise_small_laws()
    checks['synthetic']=quadrature_and_synthetic();checks['protected_risk_thresholds']=protected_thresholds()
    checks['full_path_information_and_parameters']=path_information_and_parameters()
    checks['arithmetic_innovation_translation']=innovation_translation_identity()
    if not stable_only:checks['original_population_and_unchanged_controls']=original_casebook_population()
    books=[('daily/cases.csv.gz','daily/laws.npz'),('daily/component-cases.csv.gz','daily/component-laws.npz')]
    if not stable_only:books.extend([('primary/cases.csv.gz','primary/laws.npz'),('precision/cases.csv.gz','precision/laws.npz'),('precision/parameter-cases.csv.gz','precision/parameter-laws.npz')])
    for c,b in [('gap-controls/cases.csv.gz','gap-controls/laws.npz'),('gap-controls/daily-cases.csv.gz','gap-controls/daily-laws.npz')]:
        if (OUT/c).exists() and (OUT/b).exists():books.append((c,b))
    checks['complete_law_replays']=[replay_book(c,b) for c,b in books]
    after={n:sha(SRC/n) for n in REVIEWED}
    checks['source_stability']=dict(before=sources,after=after,unchanged=sources==after)
    record=dict(review_started_at_utc=start,review_finished_at_utc=now(),status='stable_daily_synthetic_checks_only' if stable_only else 'core_numeric_checks_complete',checks=checks,
        demonstrated_findings=[dict(id='R1',status='corrected; all first-pass evidence retained',finding='Recursive state branch previously replaced rolling21 regression normalization/features with conditionalGJR noise sigma; independent materiality mean2.70bp/day and max43.22bp at step2 for feature-only change.',evidence='validation/volatility-feature-definition-mismatch.csv',resolution='Current generator keeps simulated21-return rolling sampleSD and scales Ridge mean by that SD; GJR remains separate innovation scale. All corrected state day1 means match daily origin prediction; corrected H11 reruns same family/return permutations.'),
            dict(id='R2',status='metadata corrected',finding='Synthetic recipe still described beta/h after the coefficient-estimand correction.',resolution='Current metadata describes normalization by known persistence sum; independent test verifies seven unchanged DGP forecast laws and all12 nonlinear eighth-DGP seeds.'),
            dict(id='R3',status='canonical thresholds independently matched',finding='First-pass risk expansion/contraction used sampleSD21 for both horizons, unlike protected horizon-specific RMS5/RMS21.',resolution='Current canonical past-h RMS and realized-RV values match every protected original origin; first-pass risk event comparisons withdrawn.'),
            dict(id='R4',status='parser guard applied in reviewer; reported to root',finding='pandas default NA inference interprets literal synthetic environment null as missing.',resolution='Synthetic CSV readers in this reviewer retain null as text with keep_default_na=False,na_values=[empty]. Raw experiments and all eight summary environments were present.')],
        outstanding='Recursive engineering-correction replay/H11 and canonical risk rescore reviewed separately after completion.' if stable_only else 'See final reviewer findings/engineering correction records for recursive feature/scale correction and risk-event comparability.',
        invariance='Existing independent H11 tests cover future-state poisoning, exact-copy fitted predictions and law hashes; this script adds independent CDF integration and likelihood finite differences. No fitted model changed by reviewer.')
    save('validation/independent-review-stable.json' if stable_only else 'validation/independent-review.json',record)
    print('Independent reviewer checks passed:',json.dumps(dict(stable_only=stable_only,gas=checks['gas_scores'],quadrature_error=checks['synthetic']['maximum_crps_quadrature_error'],law_count=sum(x['laws'] for x in checks['complete_law_replays']),source_stability=sources==after)),flush=True)


if __name__=='__main__':
    import sys
    main('--stable-only' in sys.argv)
