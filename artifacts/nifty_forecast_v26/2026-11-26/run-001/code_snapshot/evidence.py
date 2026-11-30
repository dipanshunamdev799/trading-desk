"""Matched-origin evidence, dependent intervals and scale/shape diagnostics."""
from scipy.stats import spearmanr
from .common import *
from research.nifty_forecast_v25.evidence import summary,disjoint
from research.nifty_forecast_v24.evidence import block_intervals,reliability

def endpoint():
    frames=[]
    for file,prefix in [('primary/cases.csv.gz',''),('stack/cases.csv.gz',''),('reproduction/endpoint-cases.csv.gz',''),('scheduled/endpoint-cases.csv.gz','scheduled_')]:
        f=pd.read_csv(OUT/file);f['model']=prefix+f.model;f['source_casebook']=file;frames.append(f)
    neutral=pd.read_csv(V25/'reproduction/neutral-earlier-clock-cases.csv.gz');neutral['source_clock']=neutral.clock;neutral['clock']='native_0910';neutral['model']='neutral_0855_carried';frames.append(neutral)
    f=pd.concat(frames,ignore_index=True);rows=[];moments=[];bins=[];bounds=[];sensitivity=[]
    for (h,name),g in f.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')]),('original_disjoint',disjoint(g))]:
            if len(t):rows.append(dict(horizon=h,model=name,scope=scope,source_clock='08:55carried' if name.startswith('neutral') else 'native09:10',**summary(t)))
        moments.append(dict(horizon=h,model=name,mean_return=g['mean'].mean(),median_return=g['median'].mean(),median_mae=abs(g['median']-g.actual).mean(),mean_mae=g.mae.mean(),pit_mean=g.pit.mean()))
        _,rr=reliability(g,10);bins.extend([dict(horizon=h,model=name,**r) for r in rr])
    candidates=[n for n in f.model.unique() if n in frames[0].model.unique() or n.startswith(('stack_','scheduled_'))]
    observed=pd.read_csv(V25/'database/daily-observations.csv');pos={d:i for i,d in enumerate(observed.day)}
    episodes=pd.read_csv(V25/'analysis/extreme-episode-definitions.csv')
    for h,g in f.groupby('horizon'):
        refs=['V23_direction','V24_distribution','V25_direct75_VAR25'] if h==5 else ['V23_sign','V24_rolling','V24_StudentGJR_sign_path']
        for metric in ['brier','crps','log_loss','mae']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=[n for n in candidates if n in mat];dates=np.array(mat.index);position=np.array([pos[d] for d in dates])
            for reference in refs:
                delta=mat[reference].to_numpy()[:,None]-mat[names].to_numpy()
                for b in [21,42]:
                    ci=block_intervals(delta,b,SEED+h+b);ci['horizon']=h;ci['metric']=metric;ci['reference']=reference;ci['model']=names;bounds.append(ci)
                if metric not in ['brier','crps']:continue
                for j,name in enumerate(names):
                    diff=delta[:,j]
                    for phase in range(h):
                        keep=position%h==phase;sensitivity.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='disjoint_calendar_phase',omitted=str(phase),n=int(keep.sum()),gain=float(diff[keep].mean())))
                    for month in sorted(set(dates.astype('U7'))):
                        keep=dates.astype('U7')!=month;sensitivity.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='leave_month_out',omitted=month,n=int(keep.sum()),gain=float(diff[keep].mean())))
                    for e in episodes[episodes.horizon.eq(h)].itertuples():
                        start,end=pos[e.first_session],pos[e.last_session];keep=(position+h-1<start)|(position>end)
                        sensitivity.append(dict(horizon=h,model=name,reference=reference,metric=metric,test='remove_overlapping_extreme_episode',omitted=e.episode,n=int(keep.sum()),gain=float(diff[keep].mean())))
    write('analysis/endpoint-summary.csv',pd.DataFrame(rows));write('analysis/endpoint-return-moments.csv',pd.DataFrame(moments));write('analysis/endpoint-reliability.csv',pd.DataFrame(bins));write('analysis/endpoint-family-intervals.csv.gz',pd.concat(bounds,ignore_index=True));write('analysis/endpoint-stability.csv.gz',pd.DataFrame(sensitivity))
    print('Endpointparents,chronologicalstacks,calendarcontrols anddependentintervals complete.',flush=True)

def paths():
    main=pd.read_csv(OUT/'primary/path-cases.csv.gz');old=pd.read_csv(OUT/'reproduction/path-cases.csv.gz');abl=pd.read_csv(OUT/'ablations/cases.csv.gz')
    aliases={'range_normalized':'normalized_range','variance_concentration':'variance_hhi','expansion':'expand25','contraction':'contract20'}
    def align(t):
        ren={}
        for c in t:
            for before,after in aliases.items():
                if c==before or c.startswith(before+'_'):ren[c]=after+c[len(before):]
        return t.rename(columns=ren)
    old=align(old);abl=align(abl);all_=pd.concat([main,old,abl],ignore_index=True)
    rows=[];intervals=[]
    primarymetrics=['range_crps','normalized_range_crps','efficiency_crps','variance_hhi_crps','rv_mae','rv_crps','expand25_brier','drawdown_crps','joint_variogram']
    metrics=[c for c in all_ if c.endswith(('_crps','_mae','_cover80','_width80','_brier','_log_loss')) or c in ['variance_qlike','joint_variogram']]
    for (h,name),g in all_.groupby(['horizon','model']):
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:
            row=dict(horizon=h,model=name,scope=scope,n=len(t));row.update({k:float(t[k].mean()) for k in metrics if t[k].notna().any()});rows.append(row)
    for h,g in all_.groupby('horizon'):
        for metric in primarymetrics:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index()
            names=[n for n in main.model.unique() if n in mat and mat[n].notna().all()]
            references=['unconditional_joint','volatility_joint','V24_india_independent_days_v23_shape','V25_state_fitted_var_gjr','V24_constant_vol_diffusion_unchanged']
            for reference in references:
                if reference not in mat or mat[reference].isna().any():continue
                keep=[n for n in names if n!=reference]
                for b in [21,42]:
                    ci=block_intervals(mat[reference].to_numpy()[:,None]-mat[keep].to_numpy(),b,SEED+h+b);ci['model']=keep;ci['horizon']=h;ci['metric']=metric;ci['reference']=reference;intervals.append(ci)
    write('analysis/path-summary.csv',pd.DataFrame(rows));write('analysis/path-family-intervals.csv.gz',pd.concat(intervals,ignore_index=True))
    # Current and future RV remain outcomes in these descriptive strata only.
    conditioned=[]
    for h,g in main.groupby('horizon'):
        base=g[g.model.eq('volatility_joint')].set_index('day');cut=np.quantile(base.rv_actual,[1/3,2/3]);labels=np.digitize(base.rv_actual,cut)
        for metric in ['normalized_range_crps','efficiency_crps','variance_hhi_crps']:
            for model,t in g.groupby('model'):
                t=t.set_index('day').reindex(base.index)
                for k in range(3):
                    yes=labels==k;conditioned.append(dict(horizon=h,model=model,metric=metric,realized_risk_bin=k,n=int(yes.sum()),gain_vs_volatility=float((base[metric]-t[metric])[yes].mean())))
    write('analysis/realized-risk-conditioned-shape.csv',pd.DataFrame(conditioned))
    labels=pd.read_csv(OUT/'database/all-observed-geometry-labels.csv.gz');association=[]
    for h,g in labels.groupby('horizon'):
        for name in ['efficiency','normalized_range','normalized_drawdown','variance_hhi','largest_variance_share','direction_change_fraction','excursion_imbalance']:
            a=g[['rv',name]].dropna();rho=float(spearmanr(a.rv,a[name]).statistic);association.append(dict(horizon=h,geometry=name,n=len(a),spearman_future_rv=rho,classification='descriptivejointoutcomes,noforecastorcausalclaim'))
    write('analysis/scale-shape-associations.csv',pd.DataFrame(association))
    print('Jointpath,scale-freegeometry andmatchedpriorrisk comparisons complete.',flush=True)

def event_evidence():
    f=pd.read_csv(OUT/'events/cases.csv.gz');rows=[];bounds=[];cal=[]
    extra=pd.read_csv(OUT/'initial-recovery/cases.csv.gz');extra['model']='initial_'+extra.model
    for source,data in [('marginal',f),('initial_completeness',extra)]:
        for (h,event,name),g in data.groupby(['horizon','event','model']):
            for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')])]:
                if not len(t):continue
                rows.append(dict(source=source,horizon=h,event=event,model=name,scope=scope,n=len(t),brier=t.brier.mean(),log_loss=t.log_loss.mean(),mean_probability=t.p.mean(),event_rate=t.actual.mean()))
        for (h,event),g in data.groupby(['horizon','event']):
            mat=g.pivot(index='day',columns='model',values='brier').sort_index();reference='frequency' if source=='marginal' else 'initial_unconditional';names=[n for n in mat if n!=reference]
            for b in [21,42]:
                ci=block_intervals(mat[reference].to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+h+b);ci['model']=names;ci['horizon']=h;ci['event']=event;ci['reference']=reference;ci['source']=source;bounds.append(ci)
    write('analysis/event-summary.csv',pd.DataFrame(rows));write('analysis/event-family-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    # Jointpath high-entry/persistence include known-state gates. Publish their
    # actual risk-set populations separately rather than reward known zeros.
    p=pd.read_csv(OUT/'primary/path-cases.csv.gz');risk=[]
    for event in ['enter_high','persist_high']:
        for (h,name),g in p[p[event+'_eligible']].groupby(['horizon','model']):risk.append(dict(horizon=h,model=name,event=event,n=len(g),brier=g[event+'_brier'].mean(),log_loss=g[event+'_log_loss'].mean(),mean_probability=g[event+'_p'].mean(),event_rate=g[event+'_event'].mean()))
    write('analysis/eligible-high-regime-events.csv',pd.DataFrame(risk))
    print('Persistence,transitions,initialrecovery andrisksetcalibration complete.',flush=True)

def boards():
    end=pd.read_csv(OUT/'analysis/endpoint-summary.csv');end=end[end.scope.eq('combined')];path=pd.read_csv(OUT/'analysis/path-summary.csv');path=path[path.scope.eq('combined')];ev=pd.read_csv(OUT/'analysis/event-summary.csv');ev=ev[ev.scope.eq('combined')]
    outputs={'01-weekly-direction':end[end.horizon.eq(5)].sort_values('brier'),'02-monthly-direction':end[end.horizon.eq(21)].sort_values('brier'),'03-weekly-distributions':end[end.horizon.eq(5)].sort_values('crps'),'04-monthly-distributions':end[end.horizon.eq(21)].sort_values('crps'),'05-volatility-levels':path.sort_values(['horizon','rv_mae']),'06-volatility-transitions':ev[ev.event.isin(['expand25','expand50','contract20','high_state','enter_high','persist_high'])],'07-trading-ranges':path.sort_values(['horizon','range_crps']),'08-directional-persistence':ev[~ev.event.isin(['expand25','expand50','contract20','high_state','enter_high','persist_high'])],'09-drawdown-recovery':path[['horizon','model','n',*[c for c in path if c.startswith(('drawdown_','recovery_'))]]],'10-barrier-probabilities':ev[ev.event.isin(['up_touch','down_touch'])],'11-scale-independent-geometry':path[['horizon','model','n',*[c for c in path if c.startswith(('normalized_','efficiency_','variance_hhi_','direction_change_'))]]],'12-joint-market-paths':path[['horizon','model','n','joint_variogram','range_crps','rv_mae','drawdown_crps','normalized_range_crps','efficiency_crps']]}
    for name,f in outputs.items():write('analysis/leaderboards/'+name+'.csv',f)
    save('analysis/contract.json',dict(recorded_at_utc=now(),leaderboards=list(outputs),intervals='999sharedcircular21/42-originblocks;centeredstandardizedmax-family95intervals separatelymetric/horizon/reference. Exposedhistory,notindependentvalidationorcumulativeV1–V26 adjustment.',clock='Exactnative09:10parents; neutral08:55lawexplicitlycarriedforward. Oldpathunchangedsupportsretaininherited08:55sourceclock;09:10signweightsareseparateinformation.',events='V26high-regimequantilepool252eligiblepaths andinitially-highpersistgating differfromoriginalV14canonicalevent. CanonicalH04studyistransitions/canonical-transition-cases.csv.gz. Entry/persistenceeligible-risksetcounts separate.',strata='FutureRVstrataarefull-evaluationdiagnostics,notoriginfeatures,causaleffectsorindependentvalidation. Outcome-definedepisodeexclusionsreusefrozenV25datesandremovealloverlappingtargetwindows.'))

def incremental():
    f=pd.read_csv(OUT/'events/cases.csv.gz');bounds=[]
    for (h,event),g in f.groupby(['horizon','event']):
        for metric in ['brier','log_loss']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=['momentum','joint']
            for b in [21,42]:
                ci=block_intervals(mat.volatility.to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+h+b);ci['model']=names;ci['horizon']=h;ci['event']=event;ci['metric']=metric;ci['reference']='volatility';bounds.append(ci)
    write('analysis/event-volatility-incremental-intervals.csv.gz',pd.concat(bounds,ignore_index=True))
    f=pd.read_csv(OUT/'stack/cases.csv.gz');bounds=[]
    for h,g in f.groupby('horizon'):
        for metric in ['brier','crps']:
            mat=g.pivot(index='day',columns='model',values=metric).sort_index();names=['stack_geometry','stack_geometry_magnitude']
            for b in [21,42]:
                ci=block_intervals(mat.stack_risk_only.to_numpy()[:,None]-mat[names].to_numpy(),b,SEED+h+b);ci['model']=names;ci['horizon']=h;ci['metric']=metric;ci['reference']='stack_risk_only';bounds.append(ci)
    write('analysis/stack-risk-incremental-intervals.csv',pd.concat(bounds,ignore_index=True))
    print('Incremental eventgeometryvsvolatility andendpointvsrisk-only bounds complete.',flush=True)

def main():endpoint();paths();event_evidence();boards();incremental()
if __name__=='__main__':main()
