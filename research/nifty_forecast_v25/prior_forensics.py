"""Recover actual previous mechanisms and independently rescore archived laws."""
import ast,gzip
from .common import *
from research.nifty_forecast_v24.laws import Law

def table(f,cols=None):
    if cols:f=f[cols]
    def value(x):
        if isinstance(x,float):return f'{x:.6f}'
        return str(x).replace('|',' / ')
    return '\n'.join(['| '+' | '.join(f.columns)+' |','| '+' | '.join('---' for _ in f.columns)+' |',*['| '+' | '.join(value(v) for v in r)+' |' for r in f.itertuples(index=False,name=None)]])

def quantified_logs(cases,atoms,pfield='p',smoothed=True):
    errors={k:0. for k in ['probability','brier','crps','mean']}
    for r in cases.itertuples(index=False):
        raw=atoms[int(r.law)].astype(float)
        # V16 archive explicitly excludes realized session-risk support from
        # the log-price-ratio conversion. Preserve that target's raw units.
        a=np.sort(raw if getattr(r,'target',None)=='session_risk' else np.expm1(raw));n=len(a)
        p=(np.count_nonzero(a>0)+.5)/(n+1) if smoothed else np.mean(a>0)
        loss=np.mean(abs(a-r.actual))-a@(2*np.arange(n)-n+1)/n**2
        for k,v in dict(probability=p-getattr(r,pfield),brier=(p-(r.actual>0))**2-r.brier,crps=loss-r.crps,mean=a.mean()-r.mean).items():errors[k]=max(errors[k],abs(float(v)))
    assert max(errors.values())<3e-7,errors
    return dict(cases=len(cases),maximum_errors=errors,precision='Archived log atoms are float32; score-generation used prequantization float64. Preserve recorded probability smoothing and acknowledge numerical tolerance, not bit-exact prequantization recovery.')

def main():
    rows=[];coverage=[]
    relevant={9:['models.py','run_models.py'],14:['generation.py','volatility.py','data.py','path_score.py','common.py'],15:['sequential.py','fitting.py','scores.py','mechanisms.py','comparisons.py'],16:['paths.py','model.py','session_models.py','absorption.py'],17:['weekly.py','residual.py','paths.py','network.py'],20:['joint.py','modeling.py','panel.py']}
    for version,names in relevant.items():
        for name in names:
            p=ROOT/f'research/nifty_forecast_v{version}'/name
            if not p.exists():continue
            body=p.read_text(encoding='utf-8');tree=ast.parse(body)
            coverage.append(dict(version=version,path=str(p.relative_to(ROOT)),sha256=sha(p),characters=len(body),definitions=[dict(name=n.name,line=n.lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.ClassDef))]))
    save('prior-audit/source-implementation-map.json',coverage)
    models=['P_COMPACT','T_EW90','T_EW45','T_KALMAN','T_KALMAN_SLOW','T_STATIC_BLEND','T_CHANGE_WINDOW','T_RECENT126','T_VOL_EXPERT','T_TREND_EXPERT','T_BREADTH_EXPERT']
    v9=root_for(9);f=pd.read_csv(v9/'all-predictions.csv');f=f[f.model.isin(models)]
    write('prior-audit/v9-adaptive-case-scores.csv.gz',f)
    summary=f.groupby(['horizon','model'],as_index=False).agg(n=('origin','size'),brier=('brier','mean'),crps=('crps','mean'));write('prior-audit/v9-adaptive-summary.csv',summary)
    ref=f.set_index(['horizon','model','origin']);maximum=0.;count=0
    with (v9/'expert-laws.jsonl').open() as source:
        for line in source:
            r=json.loads(line)
            if r['model'] not in models:continue
            law=Law.build(r['atoms'],r['weights']);wanted=ref.loc[r['horizon'],r['model'],r['origin']]
            error=max(abs(law.positive()-wanted.p),abs(law.crps(wanted.realized_return)-wanted.crps))
            assert error<2e-9;maximum=max(maximum,error);count+=1
    rows.append(dict(version=9,kind='compact-parent archived complete laws; adaptive laws require refit below',cases=count,maximum_score_error=maximum))
    from research.nifty_forecast_v9.run_models import inputs,fit_variant,ADAPT
    from research.nifty_forecast_v9.models import info
    from research.nifty_forecast_v9.common import matrix
    import joblib
    frames,_=inputs();ledger=read('adapt-ledger.json',v9);refits=[];adaptive_laws=[];adaptive_cases=[]
    for entry in ledger:
        if entry['model'] not in models or entry['status']!='ok':continue
        name=entry['model'];h=entry['horizon'];y=matrix(f'labels-{h}.csv');s=ADAPT[name]
        path=v9/entry['model_file'];cached=joblib.load(path)
        assert y.loc[cached['tr'],'endpoint'].max()<entry['cutoff']
        m,m0,res,ds=fit_variant(s,frames[s['frame']],y,pd.Index(cached['tr']),pd.Index(cached['ii']),pd.Index(cached['vv']),pd.Index(cached['q']))
        old_names,old_b,old_intercept=info(cached['fit']);names,b,intercept=info(m)
        assert names==old_names
        beta_error=float(max(np.max(abs(np.asarray(b)-old_b)),abs(intercept-old_intercept)))
        assert beta_error<2e-9,(name,beta_error)
        maxscore=0.
        for day,d in zip(cached['q'],ds):
            wanted=ref.loc[h,name,day];law=Law.build(d.a,d.w)
            error=max(abs(law.positive()-wanted.p),abs(law.crps(wanted.realized_return)-wanted.crps))
            assert error<2e-9,(name,day,error)
            maxscore=max(maxscore,error)
            adaptive_cases.append(dict(horizon=h,day=day,model=name,cohort=entry['cohort'],target=str(wanted.endpoint),law=len(adaptive_laws),actual=float(wanted.realized_return),p=law.positive(),brier=(law.positive()-(wanted.realized_return>0))**2,crps=law.crps(wanted.realized_return)))
            adaptive_laws.append(law)
        refits.append(dict(model=name,horizon=h,fold=entry['fold'],training=len(cached['tr']),queries=len(ds),maximum_coefficient_error=beta_error,maximum_score_error=maxscore,original_state=str(path.relative_to(ROOT)),original_state_sha256=sha(path)))
    write('prior-audit/v9-adaptive-refit-replay.csv',pd.DataFrame(refits));write('prior-audit/v9-adaptive-replayed-cases.csv.gz',pd.DataFrame(adaptive_cases))
    np.savez_compressed(OUT/'prior-audit/v9-adaptive-replayed-laws.npz',atoms=np.concatenate([d.atoms for d in adaptive_laws]),weights=np.concatenate([d.weights for d in adaptive_laws]),offsets=np.r_[0,np.cumsum([len(d.atoms) for d in adaptive_laws])])
    rows.append(dict(version=9,kind='EW/Kalman/adaptive actual historical outer+inner refits and regenerated complete laws',cases=len(adaptive_cases),fitted_folds=len(refits),maximum_coefficient_error=max(r['maximum_coefficient_error'] for r in refits),maximum_score_error=max(r['maximum_score_error'] for r in refits)))
    v16=root_for(16);f=pd.read_csv(v16/'decay-0855-scores.csv.gz')
    with np.load(v16/'decay-0855-laws.npz',allow_pickle=False) as z:r=quantified_logs(f,z['atoms'],'p_up',True)
    rows.append(dict(version=16,kind='08:55 gap/regular/remaining-session laws',**r))
    write('prior-audit/v16-session-replayed-summary.csv',f.groupby(['cutoff','target','model'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean')))
    v17=root_for(17);f=pd.read_csv(v17/'original-clock-forecasts.csv.gz')
    with np.load(v17/'original-clock-laws.npz',allow_pickle=False) as z:r=quantified_logs(f,z['atoms'],'p',True)
    rows.append(dict(version=17,kind='two-clock original endpoint and component/residual laws',**r))
    write('prior-audit/v17-original-replayed-summary.csv',f.groupby(['horizon','cutoff','model'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean')))
    v20=root_for(20);f=pd.read_csv(v20/'temporal-cases.csv.gz')
    with np.load(v20/'component-law-archive.npz',allow_pickle=False) as z:
        components=z['log_return_components'];w=z['weights']
    case=f[f.model.isin(['unconditioned_joint','joint_multioutput','low_rank_joint','horizon_specific_components','conditional_history_components','independent_components_control'])]
    errors={k:0. for k in ['probability','brier','crps','mean']}
    for r in case.itertuples(index=False):
        law=Law.build(np.expm1(components[int(r.law)].astype(float).sum(axis=1)),w)
        for k,v in dict(probability=law.positive()-r.p,brier=(law.positive()-(r.actual>0))**2-r.brier,crps=law.crps(r.actual)-r.crps,mean=law.moments()[0]-r.mean).items():errors[k]=max(errors[k],abs(float(v)))
    assert max(errors.values())<3e-7,errors
    rows.append(dict(version=20,kind='monthly four-segment coherent law reconstruction',cases=len(case),maximum_errors=errors,precision='float32 component archive; prequantization score tolerance explicit'))
    s20=f.groupby(['model','cutoff'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'));write('prior-audit/v20-decomposition-replayed-summary.csv',s20)
    v14=root_for(14);process=pd.read_csv(v14/'process-risk-predictions.csv');targets={h:pd.read_csv(v14/f'targets-{h}.csv',index_col=0) for h in [5,21]}
    risks=[]
    for (h,m),g in process.groupby(['horizon','model']):
        y=targets[h].reindex(g.origin);mask=y.cohort.notna().to_numpy();g=g[mask];y=y.iloc[np.flatnonzero(mask)]
        if not len(g):continue
        a=y.volatility.to_numpy();p=g.prediction.to_numpy();rat=(a/p)**2
        risks.append(dict(horizon=h,model=m,n=len(g),mae=float(np.mean(abs(a-p))),qlike=float(np.mean(rat-np.log(rat)-1))))
    write('prior-audit/v14-dynamic-risk-recomputed.csv',pd.DataFrame(risks))
    v15=root_for(15);f=pd.read_csv(v15/'checkpoint-leaderboard.csv');f=f[f.checkpoint.eq(0)];write('prior-audit/v15-issue-models.csv',f)
    # Reaggregate per-origin endpoint forecasts, preserving original checkpoint identity.
    cols=['horizon','origin','checkpoint','model','brier','endpoint_crps','remaining_brier','remaining_return_crps']
    accum=[]
    for chunk in pd.read_csv(v15/'sequential-scores.csv.gz',usecols=cols,chunksize=50000):
        q=chunk[chunk.checkpoint.eq(0)]
        if len(q):accum.append(q)
    sf=pd.concat(accum,ignore_index=True)
    actual=sf.groupby(['horizon','model'],as_index=False).agg(n=('origin','size'),brier=('brier','mean'),endpoint_crps=('endpoint_crps','mean'),remaining_brier=('remaining_brier','mean'),remaining_return_crps=('remaining_return_crps','mean'))
    expected=f.set_index(['horizon','model']);maxerror=0.
    for r in actual.itertuples(index=False):
        e=expected.loc[r.horizon,r.model]
        maxerror=max(maxerror,abs(r.brier-e.brier),abs(r.endpoint_crps-e.endpoint_crps))
    assert maxerror<2e-12
    rows.append(dict(version=15,kind='issue-only aggregation from sequential case forecasts',cases=len(sf),maximum_score_error=maxerror))
    write('prior-audit/v15-issue-recomputed.csv',actual)
    for v,files in {14:['V14_STOCHASTIC_AND_ASYMMETRIC_VOLATILITY.md','V14_TREND_PERSISTENCE_AND_PATH_DIRECTION.md','V14_FINAL_RESEARCH_CONCLUSIONS.md'],15:['V15_FINAL_RESEARCH_CONCLUSIONS.md'],16:['V16_OVERNIGHT_AND_INTRADAY_RETURN_DECOMPOSITION.md','V16_MULTISCALE_DIRECTIONAL_FORECASTING.md'],17:['V17_RESIDUAL_RETURN_FORECASTING.md','V17_WEEKLY_AND_MONTHLY_FORECASTING.md'],20:['V20_TEMPORAL_RETURN_DECOMPOSITION.md']}.items():
        for n in files:
            p=root_for(v)/n;body=p.read_text(encoding='utf-8')
            coverage.append(dict(version=v,path=str(p.relative_to(ROOT)),sha256=sha(p),characters=len(body),kind='reviewed source report'))
    save('prior-audit/replay-receipt.json',dict(recorded_at_utc=now(),replays=rows,source_and_report_files=coverage,limitations='Previous versions use different clocks and probability smoothing. Float32 archives cannot reproduce unretained float64 precast atoms bit-for-bit. Recomputed stored-law errors are retained explicitly. No old writers were invoked.'))
    mechanisms=[
        dict(version=9,mechanism='EW Ridge and coefficient Kalman',actual='Half-lives90/45; Ridge100; Kalman noise-scaled coefficient random walk process .00025/k or .00004/k; covariance noise/40, intercept noise/10; all targets endpoint-matured.',new_claim_forbidden='Recency weighting, Kalman filter, rolling126 fit or gated experts alone are not novel.',v25_increment='One-day conditional-distribution likelihood and prequential daily innovations, with equivalent direct-horizon comparator.'),
        dict(version=14,mechanism='Original-issue recursive daily paths',actual='21 daily steps; fixed trend decay .83/.90, lag coefficient .40*clip(sample AR,±.32), weekly-supervised Ridge225 location then /5*.45; GJR/Gaussian/Student/skew/empirical innovations; filtered log-vol and two-state simulations.',new_claim_forbidden='Compounding daily simulations, Student/GJR, empirical innovation pools or fixed drift decay are not new.',v25_increment='Fit daily target laws, compare label horizons, estimate/filter state persistence from training only; likelihood-score recursion distinct from fixed decay.'),
        dict(version=15,mechanism='Fixed-endpoint post-issue state updates',actual='Known prefix updates anchor/particle/GJR state. Innovation filter base/60 variance and obs/270 process; .97 prior pull; CUSUM .45/2.75, shock2.15, repeat>.65, corroborating breadth/finance; bounded .17 continuation or−.085 reversal impulse.',new_claim_forbidden='Observed-prefix assimilation cannot be credited to original-cutoff future-state prediction.',v25_increment='At original cut, all subsequent observations must be simulated, integrated, frozen explicitly or excluded. Daily GAS requires a declared likelihood and score.'),
        dict(version=16,mechanism='Gap + regular + remaining4/20 decomposition',actual='08:55 separate matured component labels, coherent historical residual blocks and future financial/global blocks; rank2 multitask outcomes; GIFT first gap.',new_claim_forbidden='Session separation, joint residual rows and state layers already tested.',v25_increment='More frequent one-day labels and innovation residual database; score gap-adjusted regular return separately.'),
        dict(version=17,mechanism='Session residual and rank2 multi-task heads',actual='Prior-evening/preauction and eight postopen clocks; targets gap, initialRTH,1/3/5/21; last140 fully matured21session labels for shared rank2; structural+stock residual overlays.',new_claim_forbidden='Larger stock/breadth panels and multitask shared heads alone are old.',v25_increment='Date-balanced training with horizon-specific maturity and causal daily parameter estimation, compared on original populations.'),
        dict(version=20,mechanism='Four-block monthly decomposition',actual='1–5,6–10,11–15,16–21; shared/multioutput Ridge170, reduced rank2 Ridge180, specialized165; residual row vectors and independent-column control; half-nearest conditional libraries.',new_claim_forbidden='Recombining segment returns or conditioning historical vectors is not new daily process learning.',v25_increment='Estimate one-session mechanism and propagate uncertainty through simulated state transitions, against zero-drift GJR and direct laws.'),
        dict(version=24,mechanism='Probability shape/calibration search',actual='59 laws;24 shape maps; at most126 matured forecasts/min30; four-shape39null worlds; complete-law sign projection.',new_claim_forbidden='Another selected retrospective shape or calibrated terminal sign correction is not a new daily-learning hypothesis.',v25_increment='Actual daily-label/refit/recursive-generation nulls must cover the new family, not reuse old shape null ranks.')]
    save('prior-audit/mechanism-identity-registry.json',mechanisms)
    rep=read('reproduction/receipt.json');bench=pd.read_csv(OUT/'reproduction/benchmark-leaderboard.csv');negative=pd.read_csv(OUT/'reproduction/v24-negative-controls.csv')
    body=f'''# V25 — Reproduction and prior-model forensics

V25 retains the established five- and21-session populations and independently verifies the V24 archive before constructing a daily-learning claim. All history through November17,2026 remains research-exposed. The central architectural distinction is learning the one-session conditional distribution and prequential innovations, then propagating that learned process at the original forecast origin. Recursive daily compounding, GJR, empirical innovations, fixed drift decay, session decomposition and adaptive coefficients already exist in the research record.

## V24 exact archive recovery

Checked {rep['custody_records']} file/code/manifest records and read all23 reports, index, configurations and Python modules. The four V24 case books contain {sum(v['laws'] for v in rep['law_replays']):,} laws: primary28,438, benchmark5,832, secondary six-horizon5,208 and additional falsification2,170. Exact normalized weights, sign mass, arithmetic means, Brier and CRPS were independently replayed. Full arrays and original law indices are retained in V24; V25 exports a compact complete-law comparison set with explicit source keys and hashes.

{table(bench,['horizon','model','source_model','clock','n','brier','crps'])}

The V24 Student-t/GJR sign-weighted path endpoint is **separate** from the direct endpoint laws:217 monthly native09:10 laws have CRPS {rep['separate_path_endpoint_crps']:.9f}, not the0.022751 direct-parent sign-law CRPS. Its entire saved path support/weights remain at their immutable V24 source. V25 exports the endpoint marginal separately and never credits one model with another model's risk scores. Likewise monthly volatility MAE0.033179 belongs to the protected GJR point-risk forecast, while expansion Brier0.172872 is the separate V14 EGARCH-t reference reported in V15; those numbers must not be combined as one model.

## V24 negative mechanisms and direct null replay

All primary case scores were rescored, including unsuccessful intercept/slope/conditional/shape-feature calibration, random/persistent corrections, uncertainty averaging and corrected delay warm-up. Monthly intercept calibration remains Brier0.223708 versus parent0.223819, shape0.210496; full low-dimensional conditional calibration is0.229959. Five-issue-delayed shape is0.212425, random-past correction0.219333, persistent random0.230262. Numerical amendments and all original pre-amendment outputs remain intact.

Independently re-executed the actual observed world plus all39 blocked-return shape/sign null worlds, not just their summary table. All {rep['null_refits']['probabilities']:,} probabilities, Brier scores, selected shapes and every saved intercept/slope coefficient were checked. The maximum probability replay error is {rep['null_refits']['maximum_probability_error']:.3g}. The original rank fractions remain0.675 for best shape and0.600 for past-only shape reselection: these do not support the discovery and are not cumulative-search p-values. They also do not test V25 daily-learning recursion; V25 needs its own matched mechanism null.

## What has already failed

V9's EW Ridge, random-walk coefficient Kalman, change-window adaptation and gated experts already fit matured endpoint targets. The archive retains compact-parent laws but not the adaptive-family laws. V25 therefore actually refits250 historical outer/inner fold pairs from the original saved training/validation/query splits and regenerates4,820 adaptive endpoint laws; maximum coefficient error is below1e-16 and maximum probability/CRPS error below8e-16. EW half-lives were90 and45; Kalman coefficient process multipliers were0.00025 and0.00004; an expanding/126-row blend used50% short-fit mass, and a feature shift above0.75 activated60% short-fit mass instead of15%. The results remain poor, especially monthly; selecting one improved value against a poor compact parent does not establish useful direction.

{table(summary,['horizon','model','n','brier','crps'])}

V14's original-issue simulator already draws21 daily OHLC increments with common shocks, Gaussian/Student/skew-t/GJR/IV/empirical innovations, filtered latent volatility and sign/variance Markov transitions. Trend persistence used a fixed0.83 decay plus a shrunk observed AR coefficient; another control decayed drift0.90 per step. Its structural location was learned from matured weekly labels and divided across future sessions, which differs from estimating the daily target itself. The volatility families, including likelihood-fitted GJR, EGARCH and Kalman log-vol, remain mandatory old controls. V15 then updated fixed original endpoints after actual prefix observations: its innovation filter, CUSUM trigger, shock continuation/reversal, particle reweighting and GJR restart are not new V25 inventions. At original issue V15 full weekly Brier0.247450 underperformed V14's0.228529; monthly heavy-tail0.247524 underperformed0.245042; a delayed/noisy placebo at0.246351 beat the best substantive new weekly arm. Mechanical endpoint improvement after observing most of a path does not establish skill forecasting its remaining return.

V16 separated the first gap, regular-session return and remaining4/20 sessions, preserving joint historical residual blocks and simulating future financial/global blocks. Its weekly decomposed Brier0.246549 and GIFT-decomposed0.242618 both trailed V14's0.228529; monthly decomposition0.269590 and GIFT-decomposition0.273803 trailed V14's0.245042. GIFT's strong first opening-gap target cannot be reassigned to the unknown regular-session innovation. V17 added same-clock stock/breadth residuals and rank-two shared heads. At preauction its component-plus-residual monthly Brier0.300952/CRPS0.028698 failed against the structural0.302805/0.028519 in joint probability/distribution terms, and the native V14 stock overlay worsened monthly Brier to0.255805 from0.245042. These are source-clock-specific studies, not interchangeable native benchmark laws.

V20's monthly four-segment experiment already forecasts sessions1–5,6–10,11–15,16–21 jointly, uses chronological component errors, and preserves whole-row residual dependence. Its multi-output, reduced-rank, specialized and conditional-history constructions failed even against a simple neutral endpoint. A deliberate independent-column control was retained instead of assuming row dependence helps.

{table(s20,['model','cutoff','n','brier','crps'])}

## Reproduction precision and novelty boundary

V9 complete-law scores, V16's63,236 preauction session laws, V17's8,676 original-clock laws and V20's1,302 four-component laws are independently rescored from stored supports. V16/V17 and V20 component arrays are float32 while the original scorer often used float64 before archival: measured differences are recorded explicitly in the replay receipt rather than called byte-exact regeneration of unavailable precast atoms. Older session scorers used finite-sample sign smoothing; V25 preserves those definitions for reproduction and keeps them distinct from exact unsmoothed law probabilities. V15 issue-only scores are reaggregated from its per-origin sequential archive, preventing post-issue progress from contaminating original forecasts.

A defensible V25 increment is a genuinely prequential daily innovation library, a specified daily predictive likelihood with score-driven parameter updates, label-horizon-controlled daily-versus-direct estimation, and training-only state-transition estimation with future unknown features simulated or excluded. Every candidate still needs matched zero-drift/GJR, fixed-state and historical-innovation controls. The old V17 neutral law is exported separately at its true08:55 clock; any09:10 comparison must explicitly carry that earlier law forward unchanged. V24's50%-sign control on asymmetric parent magnitudes is a different object. More daily rows cannot create additional independent monthly test episodes, and parameter or simulation draws cannot remove the cumulative V1–V25 research exposure.

[Benchmark laws](reproduction/benchmark-laws.npz) · [Benchmark case keys](reproduction/benchmark-cases.csv.gz) · [Separate path endpoint laws](reproduction/path-endpoint-reference-laws.npz) · [V24 law and null replay](reproduction/receipt.json) · [V24 full custody](reproduction/v24-custody.csv) · [Prior implementation recipes](prior-audit/mechanism-identity-registry.json) · [Prior score replay and precision](prior-audit/replay-receipt.json)
'''
    (OUT/'V25_REPRODUCTION_AND_PRIOR_MODEL_FORENSICS.md').write_text(body,encoding='utf-8')

if __name__=='__main__':main()
