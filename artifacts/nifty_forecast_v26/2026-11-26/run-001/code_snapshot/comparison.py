"""Include forensic and volatility controls in the complete comparison boards."""
from .common import *
from .evidence import summary,disjoint,boards

def main():
    endpoint=pd.read_csv(OUT/'analysis/endpoint-summary.csv');extra=[];coverage=[]
    for file,prefix in [('ablations/cases.csv.gz','H03_'),('transitions/cases.csv.gz','H04_'),('transitions/factorial-cases.csv.gz','H04_')]:
        f=pd.read_csv(OUT/file);f['model']=prefix+f.model;extra.append(f);coverage.append(dict(source=file,rows=len(f)))
    f=pd.concat(extra,ignore_index=True);keys=['horizon','day','model']
    duplicates=f[f.duplicated(keys,keep=False)]
    for key,g in duplicates.groupby(keys):
        for field in ['p','crps','brier','mean']:assert g[field].max()-g[field].min()<1e-12,(key,field)
    f=f.drop_duplicates(keys);rows=[]
    for (h,name),g in f.groupby(['horizon','model']):
        if name in set(endpoint.model):continue
        for scope,t in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')]),('original_disjoint',disjoint(g))]:rows.append(dict(horizon=h,model=name,scope=scope,source_clock='native09:10',**summary(t)))
    write('analysis/endpoint-summary.csv',pd.concat([endpoint,pd.DataFrame(rows)],ignore_index=True));boards()
    path=pd.read_csv(OUT/'analysis/path-summary.csv');path=path[path.scope.eq('combined')]
    trans=pd.read_csv(OUT/'transitions/factorial-summary.csv');trans['model']='H04_'+trans.model;trans['n']=np.where(trans.horizon.eq(5),265,217);trans['forecast_type']='joint_path_risk'
    point=pd.read_csv(OUT/'reproduction/point-risk-summary.csv')
    ren={c:('rv_mae' if c=='mae' else 'variance_qlike' if c=='qlike' else c) for c in point};point=point.rename(columns=ren);point['model']='protected_point_'+point.model;point['forecast_type']='point_only_no_full_RV_law'
    levelcols=['horizon','model','n','forecast_type','rv_mae','rv_crps','variance_qlike','rv_cover80','rv_width80']
    path['forecast_type']='joint_path_risk';levels=pd.concat([path,trans,point],ignore_index=True)
    write('analysis/leaderboards/05-volatility-levels.csv',levels[[c for c in levelcols if c in levels]].sort_values(['horizon','rv_mae']))
    canonical=pd.read_csv(OUT/'transitions/canonical-summary.csv');canonical=canonical[canonical.scope.eq('combined')].copy();canonical['source_target']='canonical_V14';canonical['model']='H04_'+canonical.model
    marginal=pd.read_csv(OUT/'analysis/event-summary.csv');marginal=marginal[marginal.scope.eq('combined')&marginal.event.isin(['expand25','expand50','contract20','high_state','enter_high','persist_high'])].copy();marginal['source_target']='V26_marginal_252pool_initialpersist'
    pc=pd.read_csv(OUT/'reproduction/point-risk-cases.csv.gz');pr=[]
    for (h,name),g in pc.groupby(['horizon','model']):
        pr.append(dict(horizon=h,model='protected_point_'+name,event='expand25',n=len(g),event_rate=g.actual_expand.mean(),mean_probability=g.p.mean(),brier=g.brier.mean(),log_loss=g.log_loss.mean(),source_target='canonical_prior_point_expand25_0855_carried'))
    write('analysis/leaderboards/06-volatility-transitions.csv',pd.concat([canonical,marginal,pd.DataFrame(pr)],ignore_index=True))
    barriers=[];joint=pd.read_csv(OUT/'primary/path-cases.csv.gz')
    for (h,name),g in joint.groupby(['horizon','model']):
        for event in ['up_touch','down_touch']:barriers.append(dict(horizon=h,model=name,event=event,n=len(g),brier=g[event+'_brier'].mean(),log_loss=g[event+'_log_loss'].mean(),source_target='coherent_path_projection'))
    old=pd.read_csv(OUT/'analysis/leaderboards/10-barrier-probabilities.csv');old['source_target']='separate_marginal_Bernoulli'
    write('analysis/leaderboards/10-barrier-probabilities.csv',pd.concat([old,pd.DataFrame(barriers)],ignore_index=True))
    save('analysis/complete-comparison-sources.json',dict(recorded_at_utc=now(),added_casebooks=coverage,unique_added_endpoint_cases=len(f),endpoint_extra_family_scope='H03/H04controlendpointmetricsretained;mainendpointfamilyintervalscoverregisteredprimary/stack/schedulepanel. H03/H04ownriskfamilieshaveindependentpairedintervals inablations/transitions. No singleCI isclaimedtocoverallmechanisms/metrics/versions.',target_separation='CanonicalV14highregime andV26newhighregime keptdistinct;point-onlyriskdoesnotsupplyfullcontinuousRVlaw. Marginalandcoherentbarrierprobabilitieslabeled.'))
    print('CompleteboardsincludeH03/H04endpointcontrols,Gaussian/factorialrisk,canonicalevents,protectedpointsandjointbarriers.',flush=True)
if __name__=='__main__':main()
