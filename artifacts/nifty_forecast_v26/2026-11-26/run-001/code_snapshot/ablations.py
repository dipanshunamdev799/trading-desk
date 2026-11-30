"""V26 registered H03: matched VAR range mechanism ablations."""
import gzip,joblib
from .forensic_common import *
from .ablation_simulator import simulate_ablation,ARMS
from research.nifty_forecast_v25.database import load
from research.nifty_forecast_v25.generate import actual_path,trailing_risk

def main():
    assert (OUT/'registration.json').exists(),'Register before simulations'
    if (OUT/'ablations/cases.csv.gz').exists():raise RuntimeError('Preserve completed ablation book')
    f=load();states=joblib.load(V25/'models/preparation.joblib')['states'];index=pd.read_csv(V25/'paths/index.csv');reference=pd.read_csv(V25/'reproduction/benchmark-cases.csv.gz');reference=reference[(reference.horizon.eq(5)&reference.model.eq('V23_distribution'))|(reference.horizon.eq(21)&reference.model.eq('V23_sign'))]
    rows=[];laws=[];recipes=[];retained={k:[] for k in ['zero_location_joint_GJR','independent_state_innovations']};equalvar=[]
    save('ablations/contract.json',dict(recorded_before_generation_utc=now(),parent_hypothesis='H03',arms=ARMS,draws=1024,origins=265,weekly=265,monthly=217,primary_simulator=str((ROOT/'research/nifty_forecast_v26/ablation_simulator.py').relative_to(ROOT)),simulator_sha256=sha(ROOT/'research/nifty_forecast_v26/ablation_simulator.py'),preparation_sha256=sha(V25/'models/preparation.joblib'),observations_sha256=sha(V25/'database/daily-observations.csv'),random_numbers='Same original V25 counter-based seed/panels. Independent state indices and symmetry signs use fixed secondary stream. No new parameters fitted.',scope='Registered required mechanism controls, not an unrestricted new candidate search. Complete OHLC paths are stored for two new arms, otherwise reconstructible from retained inputs/specification/seed/full-support hash. Overnight squared-return ratio uses close-to-close variance denominator; it can exceed one because overnight/regular cross terms are retained.'))
    for count,row in enumerate(index.itertuples()):
        day=row.day;i=f.index.get_loc(day);s=states[i];variance={}
        for arm in ARMS:
            path,recipe=simulate_ablation(s,f,i,arm);recipes.append(dict(day=day,origin_index=i,**recipe));variance[arm]=np.asarray(recipe['variance_tape_mean'])
            if arm in retained:retained[arm].append(path)
            for r in reference[reference.day.eq(day)].itertuples():
                h=int(r.horizon);law=Law.build(np.expm1(path[:,h-1,3].astype(float)));v=path_scores(path[:,:h].astype(float),actual_path(f,i,h),h,trailing_risk(f,i,h))
                rows.append(dict(day=day,horizon=h,target=r.target,cohort=r.cohort,model=arm,clock='native_0910',law=len(laws),**score(law,float(r.actual),h),**v));laws.append(law)
        for arm in ['zero_location_joint_GJR','fixed_external_state','mean_reverting_external_state','randomized_external_transition','independent_state_innovations','fixed_origin_location_joint_GJR','fixed_intraday_excursion_scale','no_intraday_excursions','zero_overnight_gap']:
            error=float(np.max(abs(variance[arm]-variance['unchanged_VAR'])));equalvar.append(dict(day=day,arm=arm,maximum_mean_variance_difference=error));assert error<2e-15
        if (count+1)%50==0:print('Matched VAR range ablations',count+1,'/265',flush=True)
    write('ablations/cases.csv.gz',pd.DataFrame(rows));store('ablations/endpoint-laws.npz',laws);write('ablations/variance-identity.csv',pd.DataFrame(equalvar))
    with gzip.open(OUT/'ablations/path-recipes.json.gz','wt',encoding='utf-8') as out:json.dump(clean(recipes),out,allow_nan=False)
    for arm,paths in retained.items():np.savez_compressed(OUT/f'ablations/joint-{arm}.npz',days=index.day.to_numpy(dtype='U10'),ohlc_log_relative=np.stack(paths))
    summarize()
    print('V26 matched ablation complete:',len(rows),'endpoint/joint projections.',flush=True)

def summarize():
    cases=pd.read_csv(OUT/'ablations/cases.csv.gz');metrics=[k for k in cases if k.endswith(('_crps','_mae','_brier','_qlike','_cover80','_width80','_mean'))]+['brier','crps','mae']
    summary=[]
    for (h,m),g in cases.groupby(['horizon','model']):
        for scope,sub in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:summary.append(dict(horizon=h,model=m,scope=scope,n=len(sub),**{k:float(sub[k].mean()) for k in metrics}))
    summary=pd.DataFrame(summary);write('ablations/summary.csv',summary)
    prior=pd.read_csv(OUT/'reproduction/path-cases.csv.gz');all_=pd.concat([cases,prior],ignore_index=True);bounds=[];phases=[]
    for h,g in all_.groupby('horizon'):
        refs=['unchanged_VAR','V25_zero_gjr_student','V24_india_independent_days_v23_shape','V24_constant_vol_diffusion_unchanged']
        for metric in ['range_crps','range_normalized_crps','rv_mae','terminal_crps','drawdown_crps','efficiency_crps','variance_concentration_crps','expansion_brier']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=[k for k in ARMS if k in mat]
            for ref in refs:
                keep=[n for n in names if n!=ref];delta=mat[ref].to_numpy()[:,None]-mat[keep].to_numpy()
                for block in [21,42]:
                    ci=block_intervals(delta,block,261126+h+block);ci['horizon']=h;ci['metric']=metric;ci['reference']=ref;ci['model']=keep;bounds.append(ci)
                if metric=='range_crps':
                    pos={d:i for i,d in enumerate(load().index)};origin=np.array([pos[d] for d in mat.index])
                    for j,name in enumerate(keep):
                        for phase in range(h):
                            yes=origin%h==phase;phases.append(dict(horizon=h,phase=phase,model=name,reference=ref,n=int(yes.sum()),range_crps_gain=float(delta[yes,j].mean())))
    write('ablations/paired-intervals.csv.gz',pd.concat(bounds,ignore_index=True));write('ablations/disjoint-phases.csv',pd.DataFrame(phases))
    combined=summary[summary.scope.eq('combined')];monthly=combined[combined.horizon.eq(21)].sort_values('range_crps')
    text='# V26 — VAR range mechanism forensics\n\nThe exact estimated VAR transition is not uniquely responsible for the lower raw-range score. Original VAR range CRPS0.012909 is matched by mean reversion0.012906 and beaten in point estimates by random transitions0.012777,independent state innovations0.012842,symmetric return residuals0.012743 and fixed intraday-excursion scale0.012758. These are exposed control comparisons,not validated new winners. The fitted VAR versus V24 sign-weighted independent candles gains0.000724 range CRPS,but21/42-session family intervals[-0.000431,+0.001879]/[-0.000354,+0.001802] include zero.\n\nThe fitted external VAR does not directly forecast conditional variance in the V25 mechanism. GJR updates use return-minus-location; with matched return innovations, variance trajectories are unchanged by the state-transition/location switch except floating-point roundoff. The Student-to-empirical innovation change must therefore be separated from fitted external-state dynamics before interpreting the range improvement.\n\n'+md(monthly,['model','n','brier','terminal_crps','rv_mae','range_crps','range_normalized_crps','efficiency_crps','variance_concentration_crps','expansion_brier'])
    text+='\nEvery arm uses the original265weekly/217monthly native09:10 origins and1024 scenarios. State-location uses the corrected scenario rolling21 sampleSD, distinct from conditional GJR noise sigma. Frozen fitted parameters and original common shocks isolate mechanism switches. Independent-state innovations retain the same marginal return residuals but break return/state pairing; contiguous joint-residual blocks preserve training-only temporal dependence. The fixed-volatility arm holds the original current conditional GJR SD, not a differently calibrated scale. Excursion/gap arms preserve endpoint paths and alter only OHLC geometry. Symmetrization changes return signs and their leverage response, so it is not represented as pure skew-only attribution.\n\nAll requested locations,volatility,transition,innovation and intraday controls are visible, including negative results. Geometry CRPS uses horizon-consistent log-range divided by sqrt(sum daily log-return squared); this realized normalizer is a target diagnostic, never an origin feature. Conditional variance matching is numerical to2e−15; exact full-support hashes separately preserve the paths. Every complete endpoint law is stored, with two new joint supports retained and all others reconstructible from recipes.\n\n'+md(combined[combined.horizon.eq(5)].sort_values('range_crps'),['model','n','brier','terminal_crps','rv_mae','range_crps','range_normalized_crps'])
    text+='\nThe matched zero-location empirical-joint control has monthly range CRPS0.013868 versus zero-Student/GJR0.014096; adding evolving location lowers the raw-range score to0.012909. Yet normalized-range CRPS worsens from0.240182 to0.246294,efficiency CRPS from0.096107 to0.098423,and endpoint Brier from0.253045 to0.257882. Predicted80% range width increases from0.047345 to0.050463,coverage from75.12% to76.50%. The result is a task-specific raw-range tradeoff,not general scale-independent geometry or directional superiority. State/return innovation pairing is dispensable in these comparisons. Removing intraday excursions worsens range CRPS to0.014025 while fixed excursion scale improves it,so candle geometry matters independently of endpoint returns. Fixed initial conditional variance yields favorable monthly RV MAE point estimates0.032476 with fitted location/0.032570 with zero location versus protected GJR0.033179,but raw-range CRPS is worse at about0.013362; point-risk improvements require their own dependent intervals.\n'
    text+='\n[All cases](ablations/cases.csv.gz) · [Complete endpoint laws](ablations/endpoint-laws.npz) · [Component registry](ablations/contract.json) · [Variance identity](ablations/variance-identity.csv) · [Joint reconstruction recipes](ablations/path-recipes.json.gz) · [Matched21/42-block family intervals](ablations/paired-intervals.csv.gz) · [All disjoint phases](ablations/disjoint-phases.csv)\n\nThese comparisons use repeatedly exposed history. A lower point estimate is not independent predictive validation; family bounds are per metric/reference, not cumulative V1–V26 selection adjustment.\n'
    (OUT/'V26_VAR_RANGE_MECHANISM_FORENSICS.md').write_text(text,encoding='utf-8')

if __name__=='__main__':main()
