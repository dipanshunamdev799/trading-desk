"""H11 bounded daily-refit/reselection experiment; all writers are V25-owned.

Run with ``python -m research.nifty_forecast_v25.falsification``.  World0 is an
independent refit of observed data.  The39 counterfactual worlds condition on
the archived risk and exogenous-state tapes; they do not claim a joint-market
or refitted-GARCH null.  Full joint OHLC laws have lossless deterministic
recipes and hashes; every monthly endpoint support is also saved directly.
"""
import copy
import gzip
import platform
import time
import joblib
import scipy
from .common import *
from .database import load, FIELDS, STATES
from .models import ridge_fit, apply, fit_state_transition
from .generate import simulate, common_random
from .laws import Law

CONTROL='zero_gjr_student'
CANDIDATES=['ridge_gjr_student','ridge_decay5_gjr','state_fitted_var_gjr','state_reversed_gjr']
SHIFT='state_shift5_gjr_diagnostic'
MODELS=[CONTROL,*CANDIDATES,SHIFT]
N=512
REPLICATES=39
BLOCK=21
FOUT=OUT/'falsification'
CORE=['models.py','generate.py','laws.py','database.py','common.py','falsification.py']


def inputs():
    frame=load()
    prep=joblib.load(OUT/'models/preparation.joblib')
    table=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz')
    table=table[table.horizon.eq(21)&table.model.eq('V23_sign')].sort_values('day').reset_index(drop=True)
    assert len(table)==217 and table.day.is_unique
    positions={d:i for i,d in enumerate(frame.index)}
    origins=np.array([positions[d] for d in table.day],int)
    assert all(i in prep['states'] for i in origins)
    return frame,prep,table,origins


def registration(frame,prep,table,origins):
    return dict(recorded_at_utc=now(),hypothesis='H11',replicates=REPLICATES,draws=N,block_sessions=BLOCK,
        original_registration_sha256=sha(OUT/'registration.json'),candidate_models=CANDIDATES,
        control=CONTROL,diagnostic_only=SHIFT,origins=len(origins),days=table.day.tolist(),
        horizon=21,issue_clock='09:10 native, guarded08:55 features;18:00 label maturity',
        world0='Observed tape, independently refit daily Ridge and state VAR. Does not reuse fitted coefficients.',
        null='Center the complete available prequential standardized daily log-innovation tape once; permute contiguous21-session blocks without replacement with seed SEED+110000+replicate. Rebuild daily returns as fixed original known-before-day sigma times shuffled innovation. The early period before the first available prequential fit remains unchanged. Recompute every overlapping monthly label and each endogenous prior-return feature.',
        conditioned_on='Original dates and missingness, original guarded four-dimensional exogenous state tape, and original causally fitted GJR parameters/initial variances. The original sigma tape scales the offline counterfactual return construction only. Each constructed world recomputes its own causal rolling21 sampleSD, logSD and prior-return features and uses that SD for daily Ridge target normalization/current mean. No GARCH/GAS parameter refit in this conditional null. Whole-tape block randomization is an offline null construction; forecasts within each constructed tape consume only earlier matured labels.',
        refit='Ridge125(intercept25), original daily252-window with>=60 observations, training-only medians/scales/clips; daily prequential mean clipped±.004. State VAR is re-estimated at every evaluated origin with penalty25 toward.8I and spectral-radius cap.98; paired return/state residuals use refitted prequential means and both dates observed before cutoff. Fit the diagnostic with the first four state columns delayed five sessions and current endogenous prior-return/log-sigma columns.',
        simulation='Use unchanged root simulate() for512 common-random daily recursive21-session OHLC paths per model/origin/world. Future exogenous inputs are recursively simulated, never inserted from observed future rows. GJR recursions and daily/variance caps are identical to the primary generator.',
        selection='Select among the four registered candidates by minimum mean Brier on the last<=126 earlier fully matured same-world candidate forecasts, minimum30. Fixed tie order is candidate list order; before30 use ridge_gjr_student. Diagnostic shifted5 is excluded from all selection and maximum statistics.',
        statistics=['zero-control mean Brier minus selected mean Brier','zero-control mean CRPS minus Brier-selected mean CRPS','maximum four-candidate Brier gain versus zero control','maximum four-candidate CRPS gain versus zero control'],
        rank='(1+count(null statistic>=observed statistic))/(39+1). Bounded conditional randomization reference only; no cumulativeV1–V25 correction, not39 fresh market histories.',
        archival='All40×217×6 monthly endpoint log supports saved asfloat32 plus exactuniform1/512 weights. All fullOHLC support hashes and seed recipes retained. Each world retains exact daily refitted ridge/VAR/residual parameters at evaluated origins; shared risk states and database referenced by immutable SHA256.',
        engineering_correction='Withdrawn full first pass preserved under falsification-first-pass with original source snapshots. Failed corrected-core/old-null-scale preflight preserved under falsification-preflight-rolling-scale. This rerun matches fitted rolling21 features and response normalization to corrected recursive physics, with the same four candidates,39 permutation seeds,217 origins and512draws. See engineering-amendments/recursive-correction.json.',
        source_hashes={f:sha(SRC/f) for f in CORE},
        input_hashes={str(p.relative_to(ROOT)):sha(p) for p in [OUT/'models/preparation.joblib',OUT/'database/daily-observations.csv',OUT/'database/prequential-innovations.csv',OUT/'reproduction/benchmark-cases.csv.gz']},
        software=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,joblib=joblib.__version__))


def null_tapes(frame,prep):
    """Offline randomization; no forecast calls occur here."""
    r=frame.daily_log.to_numpy(float)
    sigma=np.maximum(frame.trailing_sigma.to_numpy(float),.002)
    first=min(prep['states'])
    available=np.arange(first,len(frame))
    assert np.isfinite(r[available]).all() and np.isfinite(sigma[available]).all()
    epsilon=np.array([(r[i]-prep['states'][i]['mu'])/prep['states'][i]['sigma'] for i in available])
    center=float(epsilon.mean())
    epsilon=epsilon-center
    blocks=[np.arange(a,min(a+BLOCK,len(available))) for a in range(0,len(available),BLOCK)]
    maps=np.tile(np.arange(len(available)),(REPLICATES+1,1))
    returns=np.tile(r,(REPLICATES+1,1))
    for rep in range(1,REPLICATES+1):
        order=np.random.default_rng(SEED+110000+rep).permutation(len(blocks))
        ids=np.concatenate([blocks[b] for b in order])
        assert np.array_equal(np.sort(ids),np.arange(len(available)))
        maps[rep]=ids
        returns[rep,available]=sigma[available]*epsilon[ids]
    np.savez_compressed(FOUT/'counterfactual-worlds.npz',returns_log=returns,permutation_maps=maps,
        available_origin_indices=available,center=np.array(center),centered_prequential_standardized_innovations=epsilon,
        sigma=sigma,block_lengths=np.array([len(b) for b in blocks]),seeds=np.array([0,*[SEED+110000+r for r in range(1,REPLICATES+1)]]))
    return returns,dict(first_prequential_index=first,first_prequential_day=frame.index[first],randomized_sessions=len(available),
        preserved_warmup_sessions=first,innovation_center=center,block_lengths=[len(b) for b in blocks])


def world_frame(frame,r,observed=False):
    if observed:return frame.copy()
    f=frame.copy()
    # A coherent counterfactual candle tape. Prior gap plus half the return
    # innovation preserves the original day's log-excursion geometry. This
    # affects only training OHLC donors; no future donor is ever eligible.
    old=frame.daily_log.to_numpy(float)
    gap=frame.overnight_log.to_numpy(float)+.5*(r-old)
    previous=np.empty(len(f));previous[0]=float(frame.close.iloc[0])
    close=np.empty(len(f));close[0]=float(frame.close.iloc[0])
    for j in range(1,len(f)):
        previous[j]=close[j-1];close[j]=previous[j]*np.exp(r[j])
    op=previous*np.exp(gap)
    cash=r-gap
    upper=np.maximum(0,np.log(frame.high.to_numpy()/frame.open.to_numpy())-np.maximum(frame.regular_log.to_numpy(),0))
    lower=np.maximum(0,np.minimum(frame.regular_log.to_numpy(),0)-np.log(frame.low.to_numpy()/frame.open.to_numpy()))
    hi=np.maximum(op,close)*np.exp(upper);lo=np.minimum(op,close)*np.exp(-lower)
    f['daily_log']=r;f['previous_close']=previous;f['close']=close;f['open']=op;f['high']=hi;f['low']=lo
    f['overnight_log']=gap;f['regular_log']=cash;f['prior_daily_return']=pd.Series(r).shift().to_numpy()
    # Rolling predictors/response normalization belong to this world's own
    # history. Only the original GJR calibration/initial state is conditioned
    # on; reusing its original trailing feature would change the model units.
    f['trailing_sigma']=pd.Series(r).shift().rolling(21,min_periods=15).std().to_numpy()
    f['log_trailing_sigma']=np.log(f.trailing_sigma.clip(lower=.002))
    return f


def refit_world(frame,prep,origins,shift=0):
    r=frame.daily_log.to_numpy(float);sigma=frame.trailing_sigma.to_numpy(float)
    x=frame[FIELDS].to_numpy(float).copy()
    if shift:
        x[:,:4]=pd.DataFrame(x[:,:4]).shift(shift).to_numpy()
    baseline=np.full(len(frame),np.nan);fitted={};all_ridge={}
    wanted=set(origins)
    for i,original in sorted(prep['states'].items()):
        tr=np.asarray(original['training'],int)
        assert (tr<i).all() and int(frame.mature_ns.iloc[tr].max())<int(frame.snapshot_ns.iloc[i])
        m=ridge_fit(x[tr],r[tr]/sigma[tr])
        current_sigma=float(max(.002,sigma[i]))
        mu=float(np.clip(apply(m,x[i])*current_sigma,-.004,.004))
        baseline[i]=mu
        # Coefficients/medians/std for all daily baselines allow an exact refit
        # audit, not only a saved final probability or selected model name.
        all_ridge[i]=dict(ridge=m,mu=mu,training=tr,sigma=current_sigma)
        if i not in wanted:continue
        eligible=tr[tr<i-1]
        transition=fit_state_transition(x,r,np.maximum(sigma,.002),baseline,eligible)
        assert (np.asarray(transition['training'])+1<i).all()
        fitted[i]=dict(ridge=m,mu=mu,sigma=current_sigma,transition=transition,feature_row=x[i].copy(),training=tr,
            latest_mature_ns=original['latest_mature_ns'])
    return fitted,baseline,all_ridge,x


def make_state(prep,override,i):
    # The shared process/gas/empirical members are retained because simulate
    # has a common API. These six controls only consume GJR/Student or the
    # refitted paired residual law; no original daily regression is reused.
    return prep['states'][i]|override[i]


def endpoint_score(log_support,actual):
    a=np.expm1(log_support.astype(float));ordered=np.sort(a);n=len(a)
    p=float(np.mean(a>0));b=(p-(actual>0))**2
    pair=float(np.dot(2*np.arange(1,n+1)-n-1,ordered)/(n*n))
    crps=float(np.mean(abs(a-actual))-pair)
    q10,q90=np.quantile(a,[.1,.9],method='inverted_cdf')
    return dict(p=p,brier=b,crps=crps,mean=float(a.mean()),std=float(a.std()),
        correct=int((p>=.5)==(actual>0)),cover80=int(q10<=actual<=q90),width80=float(q90-q10))


def selector(cases,table):
    """Selection only sees already matured predictions in this same world."""
    bymodel={m:cases[cases.model.eq(m)].set_index('day').reindex(table.day) for m in MODELS}
    losses=np.column_stack([bymodel[m].brier.to_numpy() for m in CANDIDATES])
    out=[]
    for j,r in enumerate(table.itertuples()):
        ix=np.flatnonzero((table.mature_ns.to_numpy()<int(r.issue_ns))&(np.arange(len(table))<j))[-126:]
        choice=int(np.argmin(losses[ix].mean(axis=0))) if len(ix)>=30 else 0
        model=CANDIDATES[choice];selected=bymodel[model].iloc[j]
        out.append(dict(day=r.day,selected_model=model,selection_n=len(ix),last_selection_maturity=int(table.mature_ns.iloc[ix].max()) if len(ix) else 0,
            brier=float(selected.brier),crps=float(selected.crps),p=float(selected.p),actual=float(selected.actual),law=selected.law,
            support_sha256=selected.support_sha256))
    return pd.DataFrame(out)


def invariance_tests(frame,prep,table,origins):
    tests=[]
    fitted,baseline,allridge,x=refit_world(frame,prep,origins)
    maxbeta=max(float(np.max(abs(v['ridge']['beta']-prep['states'][i]['ridge']['beta']))) for i,v in allridge.items())
    maxmu=max(abs(v['mu']-prep['states'][i]['mu']) for i,v in allridge.items())
    maxA=max(float(np.max(abs(v['transition']['A']-prep['states'][i]['transition']['A']))) for i,v in fitted.items())
    tests.append(dict(test='observed_daily_and_VAR_independent_refit',passed=max(maxbeta,maxmu,maxA)<1e-14,
        max_beta_error=maxbeta,max_mu_error=maxmu,max_A_error=maxA,daily_refits=len(allridge),monthly_VAR_refits=len(fitted)))
    for i in origins[[0,len(origins)//2,-1]]:
        i=int(i);st=make_state(prep,fitted,i);random=common_random(i,N)
        tr=np.asarray(st['training']);xdup=np.c_[x,x[:,0]]
        dup=ridge_fit(xdup[tr],frame.daily_log.to_numpy()[tr]/frame.trailing_sigma.to_numpy()[tr])
        error=float(np.max(abs(apply(st['ridge'],x[:i+1])-apply(dup,xdup[:i+1]))))
        dstate=st|dict(ridge=dup,feature_row=xdup[i])
        poisoned=frame.copy()
        for column in ['open','high','low','close','daily_log','overnight_log','regular_log','trailing_sigma']:
            poisoned.loc[poisoned.index[i:],column]=999. if column in ['open','high','low','close'] else .123
        xp=x.copy();xp[i:]=1234567.;rp=poisoned.daily_log.to_numpy()
        poisonfit=ridge_fit(xp[tr],rp[tr]/poisoned.trailing_sigma.to_numpy()[tr])
        ptr=fit_state_transition(xp,rp,np.maximum(poisoned.trailing_sigma.to_numpy(),.002),baseline,tr[tr<i-1])
        Aequal=np.array_equal(ptr['A'],st['transition']['A']) and np.array_equal(ptr['residuals'],st['transition']['residuals'])
        beta_equal=np.array_equal(poisonfit['beta'],st['ridge']['beta'])
        for model in [CONTROL,'ridge_gjr_student','state_fitted_var_gjr','state_reversed_gjr']:
            original,rec=simulate(st,frame,i,model,N,random=random)
            duplicate,drec=simulate(dstate,frame,i,model,N,random=random)
            future,prec=simulate(st,poisoned,i,model,N,random=random)
            sample=endpoint_score(original[:,20,3],float(table.actual.iloc[np.flatnonzero(origins==i)[0]]))
            law=Law.build(np.expm1(original[:,20,3].astype(float)))
            law_error=max(abs(law.crps(float(table.actual.iloc[np.flatnonzero(origins==i)[0]]))-sample['crps']),abs(law.positive()-sample['p']))
            tests.append(dict(test='exact_copy_and_future_information',day=frame.index[i],model=model,
                passed=bool(error==0 and np.array_equal(original,duplicate) and np.array_equal(original,future) and Aequal and beta_equal and law_error<1e-14),
                duplicate_prediction_max_error=error,duplicate_law_hash_equal=rec['path_sha256']==drec['path_sha256'],
                future_law_hash_equal=rec['path_sha256']==prec['path_sha256'],future_VAR_fit_equal=Aequal,
                future_ridge_fit_equal=beta_equal,law_score_max_error=law_error,path_sha256=rec['path_sha256']))
    save('falsification/invariance-tests.json',tests)
    assert all(t['passed'] for t in tests),tests
    return tests


def run_world(rep,frame,prep,table,origins,r):
    world=world_frame(frame,r,observed=rep==0)
    fitted,baseline,allridge,x=refit_world(world,prep,origins)
    delayed,dbaseline,dallridge,dx=refit_world(world,prep,origins,shift=5)
    joblib.dump(dict(replicate=rep,daily_refits=allridge,shift5_daily_refits=dallridge,monthly_states=fitted,shift5_monthly_states=delayed,
        baseline=baseline,shift5_baseline=dbaseline,fields=FIELDS,conditioning='Shared GJR risk state from archived preparation.joblib; original exogenous state tape; own-world causal trailing21SD/lag-return predictors and regression normalization.'),FOUT/f'worlds/fits-{rep:02}.joblib',compress=3)
    supports=np.empty((len(origins),len(MODELS),N),np.float32);rows=[];recipes=[]
    for j,i in enumerate(origins):
        i=int(i);random=common_random(i,N);actual=float(np.expm1(np.sum(r[i:i+21])))
        original=table.iloc[j]
        if rep==0:assert abs(actual-float(original.actual))<2e-8
        for k,model in enumerate(MODELS):
            shifted=model==SHIFT
            state=make_state(prep,delayed if shifted else fitted,i)
            path,recipe=simulate(state,world,i,'state_fitted_var_gjr' if shifted else model,N,random=random)
            endpoint=path[:,20,3];supports[j,k]=endpoint
            digest=hashlib.sha256(endpoint.tobytes()).hexdigest()
            rows.append(dict(replicate=rep,day=original.day,target=original.target,cohort=original.cohort,horizon=21,clock='native_0910',
                origin_index=i,issue_ns=int(original.issue_ns),mature_ns=int(original.mature_ns),actual=actual,model=model,law=j*len(MODELS)+k,
                support_sha256=digest,**endpoint_score(endpoint,actual)))
            recipes.append(dict(replicate=rep,day=original.day,origin_index=i,model=model,simulation_model=recipe['model'],shifted_state_sessions=5 if shifted else 0,
                support_sha256=digest,**{key:value for key,value in recipe.items() if key not in ['current_feature_row','model','training_indices']}))
    cases=pd.DataFrame(rows);selected=selector(cases,table)
    selected['replicate']=rep
    cases.to_csv(FOUT/f'worlds/cases-{rep:02}.csv.gz',index=False)
    selected.to_csv(FOUT/f'worlds/selected-{rep:02}.csv.gz',index=False)
    np.savez_compressed(FOUT/f'worlds/support-{rep:02}.npz',days=table.day.to_numpy(dtype='U10'),models=np.array(MODELS),
        endpoint_log_close=supports,uniform_atom_weight=np.array(1/N),origin_indices=origins)
    with gzip.open(FOUT/f'worlds/recipes-{rep:02}.json.gz','wt',encoding='utf-8') as output:json.dump(recipes,output)
    agg=cases.groupby('model')[['brier','crps']].mean()
    row=dict(replicate=rep,origins=len(origins),selected_brier=float(selected.brier.mean()),selected_crps=float(selected.crps.mean()),
        zero_brier=float(agg.loc[CONTROL,'brier']),zero_crps=float(agg.loc[CONTROL,'crps']),
        selected_brier_gain=float(agg.loc[CONTROL,'brier']-selected.brier.mean()),selected_crps_gain=float(agg.loc[CONTROL,'crps']-selected.crps.mean()),
        best_brier_gain=float(agg.loc[CONTROL,'brier']-agg.loc[CANDIDATES,'brier'].min()),best_crps_gain=float(agg.loc[CONTROL,'crps']-agg.loc[CANDIDATES,'crps'].min()),
        best_brier_model=agg.loc[CANDIDATES,'brier'].idxmin(),best_crps_model=agg.loc[CANDIDATES,'crps'].idxmin(),
        shift5_brier=float(agg.loc[SHIFT,'brier']),shift5_crps=float(agg.loc[SHIFT,'crps']),selection_changes=int(selected.selected_model.ne(selected.selected_model.shift()).sum()-1))
    save(f'falsification/worlds/summary-{rep:02}.json',row)
    return row


def replay_one(frame,prep,table,origins,returns):
    checks=[]
    for rep in [0,1,39]:
        saved=joblib.load(FOUT/f'worlds/fits-{rep:02}.joblib')
        world=world_frame(frame,returns[rep],observed=rep==0)
        with np.load(FOUT/f'worlds/support-{rep:02}.npz',allow_pickle=False) as support:
            endpoints=support['endpoint_log_close']
        with gzip.open(FOUT/f'worlds/recipes-{rep:02}.json.gz','rt',encoding='utf-8') as source:recipes=json.load(source)
        for j in [0,len(origins)//2,len(origins)-1]:
            i=int(origins[j]);random=common_random(i,N)
            for k,model in enumerate(MODELS):
                state=make_state(prep,saved['shift5_monthly_states' if model==SHIFT else 'monthly_states'],i)
                path,recipe=simulate(state,world,i,'state_fitted_var_gjr' if model==SHIFT else model,N,random=random)
                exact=np.array_equal(path[:,20,3],endpoints[j,k]) and recipe['path_sha256']==recipes[j*len(MODELS)+k]['path_sha256']
                checks.append(dict(replicate=rep,day=table.day.iloc[j],model=model,exact=bool(exact),path_sha256=recipe['path_sha256']))
    save('falsification/exact-replay-tests.json',checks)
    assert all(t['exact'] for t in checks)
    return checks


def summarize(reg,tape_meta,tests,replays):
    summaries=pd.DataFrame([read(f'falsification/worlds/summary-{rep:02}.json') for rep in range(REPLICATES+1)])
    write('falsification/world-statistics.csv',summaries)
    observed=summaries.iloc[0];ranks=[]
    for metric in ['selected_brier_gain','selected_crps_gain','best_brier_gain','best_crps_gain']:
        count=int((summaries.iloc[1:][metric]>=observed[metric]).sum())
        ranks.append(dict(statistic=metric,observed=float(observed[metric]),null_count_at_least_observed=count,replicates=39,rank_fraction=(1+count)/40,
            null_mean=float(summaries.iloc[1:][metric].mean()),null_min=float(summaries.iloc[1:][metric].min()),null_max=float(summaries.iloc[1:][metric].max())))
    write('falsification/ranks.csv',pd.DataFrame(ranks))
    observed_cases=pd.read_csv(FOUT/'worlds/cases-00.csv.gz')
    observed_selected=pd.read_csv(FOUT/'worlds/selected-00.csv.gz')
    leaderboard=observed_cases.groupby(['cohort','model']).agg(n=('brier','size'),brier=('brier','mean'),crps=('crps','mean'),accuracy=('correct','mean'),cover80=('cover80','mean'),width80=('width80','mean')).reset_index()
    full=observed_cases.groupby('model').agg(n=('brier','size'),brier=('brier','mean'),crps=('crps','mean'),accuracy=('correct','mean'),cover80=('cover80','mean'),width80=('width80','mean')).reset_index();full.insert(0,'cohort','full')
    leaderboard=pd.concat([full,leaderboard],ignore_index=True);write('falsification/observed-leaderboard.csv',leaderboard)
    counts=observed_selected.selected_model.value_counts().to_dict()
    current={f:sha(SRC/f) for f in CORE};assert current==reg['source_hashes'],'Core source changed during H11'
    paths=sorted(p for p in FOUT.rglob('*') if p.is_file() and p.name not in ['receipt.json'])
    manifest=[dict(file=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
    save('falsification/receipt.json',dict(completed_at_utc=now(),registration_sha256=sha(FOUT/'registration.json'),source_hashes=current,
        null_tape=tape_meta,worlds=40,original_monthly_origins=217,models=MODELS,selection_candidates=CANDIDATES,
        endpoint_laws=40*217*len(MODELS),draws_per_law=N,simulated_daily_OHLC_paths=40*217*len(MODELS)*N,
        daily_ridge_refits_per_world=2*len(joblib.load(OUT/'models/preparation.joblib')['states']),monthly_VAR_refits_per_world=2*217,
        invariance_tests=len(tests),invariance_passed=all(t['passed'] for t in tests),exact_replays=len(replays),exact_replays_passed=all(t['exact'] for t in replays),
        observed_selection_counts=counts,ranks=ranks,artifacts=manifest))
    def md(table):
        names=list(table.columns);out=['| '+' | '.join(names)+' |','| '+' | '.join(['---']*len(names))+' |']
        for row in table.itertuples(index=False,name=None):out.append('| '+' | '.join(f'{v:.9f}' if isinstance(v,(float,np.floating)) else str(v) for v in row)+' |')
        return '\n'.join(out)
    content=f'''# V25 — Validation and falsification

H11 re-ran daily regression, state-transition fitting and causal model selection in the observed world and 39 fixed null worlds. All 217 original monthly origins remain on their exact original native 09:10 issues and target/maturity dates; each law uses 512 common-random 21-session recursive paths. The four selected candidates are Ridge/GJR Student, five-session half-life Ridge/GJR, fitted-state VAR/GJR and reversed-state VAR/GJR. A zero-drift GJR Student law is the comparator. A causally delayed five-session external-state VAR is an additional diagnostic excluded from the four-candidate search and its null maximum.

The initial full H11 run is withdrawn because its shared recursive generator used conditional GJR sigma where the fitted state regression required rolling21 sampleSD. It is preserved, including every law and source snapshot, under `falsification-first-pass/`. A corrected-core preflight exposed the same mismatch in the conditional-null adapter; its registration and observed-world checkpoint remain under `falsification-preflight-rolling-scale/`. The results below are the corrected rerun, with identical candidates, seeds, blocks, original origins, draws and selection rules. See [recorded engineering correction](engineering-amendments/recursive-correction.json).

## Observed-world results at the registered falsification budget

{md(full[['model','n','brier','crps','accuracy','cover80','width80']])}

The same-world causal Brier selector has Brier{observed.selected_brier:.9f}, CRPS{observed.selected_crps:.9f}; gains versus zero-drift are{observed.selected_brier_gain:.9f} Brier and{observed.selected_crps_gain:.9f} CRPS. A positive gain means improvement. Selection counts are{counts}; there are{int(observed.selection_changes)} changes. The selector uses at most126 earlier fully matured forecasts, requires30, and otherwise uses the predeclared Ridge/GJR fallback. Each origin's choice, exact training count and last eligible maturity are retained. This512-draw panel is separate from the primary1024-draw comparison; Monte Carlo budgets are not silently combined.

## Conditional block-refit reference

{md(pd.DataFrame(ranks)[['statistic','observed','null_count_at_least_observed','rank_fraction','null_mean','null_min','null_max']])}

There are39 null replicates, so the minimum possible one-sided rank fraction is.025. These are bounded-family conditional randomization references. They do not adjust for the cumulative V1–V25 research search, establish independent future performance, or create39 fresh histories. All history through2026-11-17 is research-exposed.

The null construction centers and reorders the complete available prequential standardized log-innovation tape in contiguous 21-session blocks without replacement. The randomized tape contains {tape_meta['randomized_sessions']} sessions from {tape_meta['first_prequential_day']}; the first {tape_meta['preserved_warmup_sessions']} unavailable-prequential-fit observations remain unchanged. Center removed is {tape_meta['innovation_center']:.12f}. Each world rebuilds every overlapping monthly target and endogenous lag-return input, recomputes its own causal rolling21 sampleSD/logSD features and daily regression normalization, refits daily Ridge coefficients/preprocessing under the original 252-session/maturity rules, re-estimates the state VAR at all 217 origins, and repeats past-only selection. Both return innovations and their pairing with following state innovations change. The original four exogenous-state tapes and GJR calibrations/initial variances remain conditioning variables; the original sigma tape scales only the offline return-world construction. The numeric VAR A matrix can therefore be identical across worlds even though it is recomputed: conditional on the same exogenous transitions, its data and regularization do not change; the jointly sampled return/state residual law does change. No realized future state is inserted into a recursive forecast. This experiment tests location/alignment and bounded selection conditional on the observed state/GJR-risk tapes; it does not test a full joint market null or GARCH parameter estimation.

## Information and duplication sentinels

{len(tests)} checks passed, including an independent observed-world reproduction of all daily Ridge fits and217 VAR fits, and full-law tests at the first/middle/last monthly origins for zero, fixed Ridge, fitted-state and reversed-state generators. Replacing every current/future raw return, candle and risk observation and future feature vector leaves past-only fits and complete generated OHLC hashes unchanged. Appending an exact duplicate feature leaves fitted predictions and complete law hashes byte-identical. The first observed check's maximum coefficient discrepancy is{tests[0]['max_beta_error']:.3g}, mean discrepancy{tests[0]['max_mu_error']:.3g}, and VAR discrepancy{tests[0]['max_A_error']:.3g}. The direct uniform-law CRPS/probability scorer agrees with the archived pure Law implementation within1e-14. An additional{len(replays)} selected observed/null/shifted-control full-OHLC laws were reconstructed from saved fits and source tapes with identical float32 endpoint arrays and full path hashes.

## Complete experiment custody

The archive retains52,080 monthly laws with exact512-atom endpoint support, uniform1/512 weights, probabilities, Brier, CRPS, issue/target/maturity clocks and selected identities. Full21-session OHLC supports for every law are losslessly reconstructible from the retained counterfactual tape, per-world exact daily/VAR fits, immutable primary risk preparation, fixed random seed, unchanged simulate function and each law's full-OHLC SHA256. Storing endpoint arrays directly avoids treating means, quantiles or probabilities as complete laws. Each replicate's exact daily coefficient/preprocessing state and all434 ordinary/shifted monthly VAR/residual states are retained. Source versions and input hashes were fixed before the run and rechecked after it.

Evidence: [registration](falsification/registration.json), [ranks](falsification/ranks.csv), [all world statistics](falsification/world-statistics.csv), [observed cohort leaderboard](falsification/observed-leaderboard.csv), [information/duplicate sentinels](falsification/invariance-tests.json), [full-law replay sentinels](falsification/exact-replay-tests.json), [full provenance and custody](falsification/receipt.json). Per-world endpoint supports, coefficient/VAR states, complete recipes, case scores and selector traces are under `falsification/worlds/`.
'''
    (OUT/'V25_VALIDATION_AND_FALSIFICATION.md').write_text(content,encoding='utf-8')
    return ranks


def main():
    FOUT.mkdir(parents=True,exist_ok=True);(FOUT/'worlds').mkdir(exist_ok=True)
    if (FOUT/'receipt.json').exists():raise RuntimeError('Preserve completed falsification experiment')
    frame,prep,table,origins=inputs()
    reg=registration(frame,prep,table,origins)
    if (FOUT/'registration.json').exists():
        old=read('falsification/registration.json')
        assert old['source_hashes']==reg['source_hashes'] and old['input_hashes']==reg['input_hashes']
        reg=old
    else:save('falsification/registration.json',reg)
    tests=invariance_tests(frame,prep,table,origins)
    returns,tape_meta=null_tapes(frame,prep)
    start=time.monotonic()
    for rep in range(REPLICATES+1):
        if (FOUT/f'worlds/summary-{rep:02}.json').exists():continue
        row=run_world(rep,frame,prep,table,origins,returns[rep])
        print(f"H11 world{rep:02}/39 complete; selected Brier gain={row['selected_brier_gain']:.9f}, CRPS gain={row['selected_crps_gain']:.9f}; elapsed{time.monotonic()-start:.1f}s",flush=True)
    replays=replay_one(frame,prep,table,origins,returns)
    ranks=summarize(reg,tape_meta,tests,replays)
    print('H11 complete:',json.dumps(ranks),flush=True)


if __name__=='__main__':main()
