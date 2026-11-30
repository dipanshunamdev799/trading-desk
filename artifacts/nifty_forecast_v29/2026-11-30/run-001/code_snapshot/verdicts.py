"""Apply the registered all-gates rule and retain conditional reselection ranks."""
from .common import *
from .summarize import interval
from .data import daily

def cs(x):
    try:return f'{int(x):04d}'
    except (ValueError,TypeError):return str(x)
def read(n):return read_csv(OUT/n)

def main():
    endpoint=read('comparison/endpoint-intervals.csv');risk=read('comparison/risk-intervals.csv');rel=read('comparison/reliability-intervals.csv');sel=read('comparison/selective-metrics.csv');cases=read('endpoints/cases.csv.gz');revs=[];phase=[];pos=dict(zip(daily().index,range(466)))
    for h in [5,21]:
        old='preauction_0855'
        for clock in LATE:
            parent=cases[cases.horizon.eq(h)&cases.clock.eq(old)&cases.model.eq('no_update' if old=='preauction_0855' else 'clock_update')].set_index('day')
            for model in ['clock_update','incremental_revision']:
                v=cases[cases.horizon.eq(h)&cases.clock.eq(clock)&cases.model.eq(model)].set_index('day').join(parent[['brier','crps']],rsuffix='_parent',how='inner')
                for metric in ['brier','crps']:
                    diff=v[metric+'_parent']-v[metric];r=dict(hypothesis='H04',horizon=h,clock=clock,model=model,metric=metric,n=len(v),gain=diff.mean(),parent_mean=v[metric+'_parent'].mean(),later_gain=diff[v.cohort.eq('later')].mean())
                    for b in [21,42]:r[f'low{b}'],r[f'high{b}']=interval(diff,b)
                    pg=[]
                    for p in range(h):
                        q=diff[[pos[d]%h==p for d in v.index]]
                        if len(q):pg.append(q.mean());phase.append(dict(horizon=h,clock=clock,model=model,metric=metric,phase=p,n=len(q),gain=q.mean()))
                    r['positive_phase_fraction']=np.mean(np.array(pg)>0);revs.append(r)
            old=clock
    rev=pd.DataFrame(revs);write('comparison/adjacent-revision-intervals.csv',rev);write('comparison/adjacent-revision-phases.csv',pd.DataFrame(phase))
    # Every selected gain is measured in units of its prewritten practical threshold.
    actual={};worlds={}
    newarms=['clock_update','price_only','bias','location','incremental_revision','delay5','historical','neutral']
    a=endpoint[endpoint.metric.eq('brier')&endpoint.clock.isin(LATE)&endpoint.model.isin(newarms)].copy();a['standardized_gain']=a.gain/.002;actual['H01']=a
    n=read('validation/clock-refit-nulls.csv');n['standardized_gain']=n.gain/.002;worlds['H01']=n
    a=rev[rev.metric.eq('brier')].copy();a['standardized_gain']=a.gain/.002;actual['H04']=a
    # Rebase null revision comparisons to previousclock, using the same dates already matched in clock nulls.
    rr=[]
    for (world,h),g in n.groupby(['world','horizon']):
        old=None
        for clock in LATE:
            g0=g[g.clock.eq(clock)]
            if old is None:parent=float(g0.parent_brier.iloc[0])
            else:parent=old
            for model in ['clock_update','incremental_revision']:
                q=g0[g0.arm.eq(model)].iloc[0];rr.append(dict(world=world,horizon=h,clock=clock,arm=model,gain=parent-q.brier,standardized_gain=(parent-q.brier)/.002))
            old=float(g0[g0.arm.eq('clock_update')].brier.iloc[0])
    worlds['H04']=pd.DataFrame(rr);write('validation/adjacent-revision-null-gains.csv',worlds['H04'])
    a=rel[rel.metric.eq('brier_error_mse')].copy();a['standardized_gain']=a.gain/(.05*a.parent_mean);actual['H05']=a
    n=read('validation/reliability-refit-nulls.csv');n['standardized_gain']=n.gain/(.05*n.parent_mse);worlds['H05']=n
    a=endpoint[endpoint.metric.eq('brier')&endpoint.model.isin(['equal_family_pool','median_family_pool','chronological_pool'])].copy();a['standardized_gain']=a.gain/.002;actual['H06']=a
    n=read('validation/pooling-refit-nulls.csv');n['standardized_gain']=n.gain/.002;worlds['H06']=n
    a=sel[sel.criterion.eq('conditional_error')&sel.cohort.eq('combined')].copy();a['gain']=a.brier_gain_vs_all;a['standardized_gain']=a.gain/.002;a['model']='conditional_error';actual['H07']=a
    n=read('validation/selective-refit-nulls.csv');n['standardized_gain']=n.gain/.002;worlds['H07']=n
    a=risk[risk.metric.eq('rv_crps')&risk.model.eq('prefix_bridge')].copy();a['standardized_gain']=a.gain/.0005;actual['H08']=a
    n=read('validation/risk-conditional-nulls.csv');n['standardized_gain']=n.gain/.0005;worlds['H08']=n
    a=read('comparison/opening-intervals.csv');a['standardized_gain']=a.gain/(.05*a.parent_mse);a['model']=a.signal;a['horizon']=1;actual['H02']=a
    n=read('validation/opening-refit-nulls.csv');n['standardized_gain']=n.gain/(.05*n.parent_mse);worlds['H02']=n
    ll=read('comparison/lifetime-intervals.csv');ll=ll[ll.horizon.isin([5,21])&ll.kind.isin(['cumulative','excluding_first'])]
    n=read('validation/lifetime-refit-nulls.csv')
    for label,metric,threshold,gaincol in [('H03_direction','brier',.002,'brier_gain'),('H03_risk','qlike',.01,'qlike_gain')]:
        a=ll[ll.metric.eq(metric)].copy();a['standardized_gain']=a.gain/threshold;actual[label]=a
        w=n.copy();w['standardized_gain']=w[gaincol]/threshold;worlds[label]=w
    ranks=[];wm=[]
    for hyp,a in actual.items():
        top=a.sort_values('standardized_gain',ascending=False).iloc[0];w=worlds[hyp].groupby('world').standardized_gain.max();assert len(w)==99
        rank=(1+int((w>=top.standardized_gain).sum()))/100
        ranks.append(dict(hypothesis=hyp,selected_horizon=top.get('horizon',np.nan),selected_clock=top.get('clock',''),selected_model=top.get('model',top.get('signal','')),selected_kind=top.get('kind',top.get('target_kind','')),observed_standardized_gain=top.standardized_gain,null_mean_selected_gain=w.mean(),nulls_as_good=int((w>=top.standardized_gain).sum()),worlds=99,rank_fraction=rank))
        wm.append(w.rename(hyp))
    global_world=pd.concat(wm,axis=1);observed=max(r['observed_standardized_gain'] for r in ranks);ranks.append(dict(hypothesis='GLOBAL_CONDITIONAL_MAX',observed_standardized_gain=observed,null_mean_selected_gain=global_world.max(axis=1).mean(),nulls_as_good=int((global_world.max(axis=1)>=observed).sum()),worlds=99,rank_fraction=(1+int((global_world.max(axis=1)>=observed).sum()))/100))
    write('validation/reselection-ranks.csv',pd.DataFrame(ranks));write('validation/joint-selected-null-gains.csv',global_world.reset_index())
    # Fixed gates reported per primary candidate, not only for the winner.
    rows=[];rmap={x['hypothesis']:x['rank_fraction'] for x in ranks};strong=read('comparison/strong-endpoint-reference-deltas.csv');em=read('comparison/endpoint-metrics.csv');rc=read('risk/cases.csv.gz');controls=read('reliability/simple-error-controls.csv');selection_cases=read('selective/cases.csv.gz');oldv23=read_csv(V23/'v23-return-cases.csv.gz')
    for hyp in ['H01','H02','H03_direction','H03_risk','H04','H05','H06','H07','H08']:
        for _,q in actual[hyp].iterrows():
            h=int(q.get('horizon',1));clock=cs(q.get('clock',''));model=str(q.get('model',q.get('signal','conditional_error')));gain=float(q.gain)
            threshold=.002 if hyp in ['H01','H03_direction','H04','H06','H07'] else (.0005 if hyp=='H08' else (.01 if hyp=='H03_risk' else .05*float(q.get('parent_mean',q.get('parent_mse',1)))))
            checks=dict(aggregate=gain>0,practical=gain>=threshold,block21=float(q.get('low21',np.nan))>0,block42=float(q.get('low42',np.nan))>0,later=float(q.get('later_gain',np.nan))>0,phases=float(q.get('positive_phase_fraction',0))>=.6,null=rmap[hyp]<=.05,timing=True)
            if hyp in ['H01','H06']:
                subset=em[em.horizon.eq(h)&em.clock.map(cs).eq(clock)&em.scope.eq('own_population')&em.cohort.eq('combined')];c=subset[subset.model.eq(model)];p=subset[subset.model.eq('no_update')]
                checks['calibration']=bool(len(c) and len(p) and c.log_loss.iloc[0]<=p.log_loss.iloc[0] and c.ECE5.iloc[0]<=p.ECE5.iloc[0]);checks['distribution']=bool(len(c) and len(p) and c.crps.iloc[0]<=p.crps.iloc[0])
                s=strong[strong.horizon.eq(h)&strong.clock.map(cs).eq(clock)&strong.model.eq(model)];checks['strong_parent']=bool(len(s) and s.brier_gain.min()>0 and s.crps_gain.min()>0)
                if hyp=='H06':
                    archive=oldv23[oldv23.horizon.eq(h)&oldv23.clock.eq('preauction_0855')];oldmetric=archive.groupby('model')[['brier','crps']].mean()
                    checks['strong_parent']=bool(len(c) and c.brier.iloc[0]<oldmetric.brier.min() and c.crps.iloc[0]<oldmetric.crps.min())
            elif hyp=='H08':
                g=rc[rc.horizon.eq(h)&rc.clock.map(cs).eq(clock)];c=g[g.model.eq('prefix_bridge')].set_index('day');p=g[g.model.eq('Gaussian_no_update')].set_index('day').reindex(c.index)
                checks['calibration']=bool(c.expand25_brier.mean()<=p.expand25_brier.mean() and abs(c.rv_cover80.mean()-.8)<=abs(p.rv_cover80.mean()-.8));checks['distribution']=bool(c.endpoint_crps.mean()<=p.endpoint_crps.mean())
                s=read('comparison/strong-risk-reference-deltas.csv');v=s[s.horizon.eq(h)&s.clock.map(cs).eq(clock)&s.metric.eq('rv_crps')&s.reference.eq('raw_IV' if h==5 else 'Gaussian_EGARCH')];checks['strong_parent']=bool(len(v) and v.gain.iloc[0]>=.0005 and v.low21.iloc[0]>0 and v.low42.iloc[0]>0)
            elif hyp=='H05':
                c=controls[controls.horizon.eq(h)&controls.clock.map(cs).eq(clock)];candidate=float(q.parent_mean-q.gain);checks['strong_parent']=bool(len(c) and candidate<min(c.uncertainty_mse.mean(),c.matured_mean_mse.mean()));checks['distribution']=bool(rel[rel.horizon.eq(h)&rel.clock.map(cs).eq(clock)&rel.metric.eq('crps_error_mse')].gain.min()>=0);checks['calibration']=True
            elif hyp=='H07':
                coverage=q.nominal_coverage;l=sel[sel.horizon.eq(h)&sel.clock.map(cs).eq(clock)&sel.criterion.eq('conditional_error')&sel.nominal_coverage.eq(coverage)&sel.cohort.eq('later')];checks['later']=bool(len(l) and l.brier_gain_vs_all.iloc[0]>0)
                allcases=selection_cases[selection_cases.horizon.eq(h)&selection_cases.clock.map(cs).eq(clock)&selection_cases.criterion.eq('conditional_error')&selection_cases.nominal_coverage.eq(coverage)];kept=allcases[allcases.retained]
                pg=[]
                for pp in range(h):
                    ss=allcases[[pos[d]%h==pp for d in allcases.day]];kk=ss[ss.retained]
                    if len(ss) and len(kk):pg.append(ss.brier.mean()-kk.brier.mean())
                checks['phases']=bool(len(pg) and np.mean(np.array(pg)>0)>=.6);checks['distribution']=bool(len(kept) and kept.crps.mean()<=allcases.crps.mean());checks['calibration']=bool(len(kept) and kept.log_loss.mean()<=allcases.log_loss.mean() and abs(kept.cover80.mean()-.8)<=abs(allcases.cover80.mean()-.8))
                cc=selection_cases[selection_cases.horizon.eq(h)&selection_cases.clock.map(cs).eq(clock)&selection_cases.criterion.eq('confidence_only')&selection_cases.nominal_coverage.eq(coverage)];cc=cc[cc.retained]
                reference=cases[cases.horizon.eq(h)&cases.clock.map(cs).eq(clock)&cases.model.eq('native_reference' if clock in LATE else 'no_update')].set_index('day').reindex(kept.day)
                checks['strong_parent']=bool(len(cc) and len(reference) and kept.brier.mean()<cc.brier.mean() and kept.brier.mean()<reference.brier.mean())
            elif hyp=='H04':
                v=cases[cases.horizon.eq(h)&cases.clock.map(cs).eq(clock)&cases.model.eq(model)].set_index('day');ci=LATE.index(clock);prior='preauction_0855' if ci==0 else LATE[ci-1];old=cases[cases.horizon.eq(h)&cases.clock.map(cs).eq(prior)&cases.model.eq('no_update' if ci==0 else 'clock_update')].set_index('day').reindex(v.index)
                checks['calibration']=bool(v.log_loss.mean()<=old.log_loss.mean());checks['distribution']=bool(v.crps.mean()<=old.crps.mean());ref=cases[cases.horizon.eq(h)&cases.clock.map(cs).eq(clock)&cases.model.eq('native_reference')].set_index('day').reindex(v.index);checks['strong_parent']=bool(v.brier.mean()<ref.brier.mean() and v.crps.mean()<ref.crps.mean())
            else:
                # These are auxiliary claims, without a fully protected calibrated joint-law comparison.
                checks['calibration']=False;checks['distribution']=False;checks['strong_parent']=False
            passed=all(checks.values());rows.append(dict(hypothesis=hyp,horizon=h,clock=clock,model=model,kind=q.get('kind',q.get('target_kind','')),nominal_coverage=q.get('nominal_coverage',np.nan),gain=gain,practical_threshold=threshold,conditional_null_rank=rmap[hyp],all_gates_pass=passed,failed_gates=','.join(k for k,v in checks.items() if not v),verdict='POTENTIALLY_PROMISING_EXPOSED_RESEARCH_ONLY' if passed else 'NO PROMOTION — EXPLORATORY ONLY',**checks))
    write('validation/fixed-rule-verdicts.csv',pd.DataFrame(rows))
    save('validation/null-definition.json',dict(worlds_per_family=99,blocks='Alternating21/42sessionblocks; sameworld/datepermutationacrossrelatedclocks/horizons',refit=['clockheads','adjacentincrementalheads','reliabilityerrorheads','selectionthresholds','constrainedpoolweights','openingregressions','primarylifetimeheads'],fixed_upstream='Archivedparents, originalavailability/maturity, Gaussianfit/commoninnovations; riskprototypehasnofittednewparameters',shorter_horizons='1/2/3/10/15 andmanyincrementalbandsareexploratorycurves; primary lifetime reselectionnullcovers5/21 cumulative/excludingfirst only',limitations='Conditionalnonstationarynull ranks, notexactrandomizationpvalues. Missingmonthlydonor datesretainselfresidual. DoesnotcorrectcumulativeV1–V29exposure.',global_max='Standardizedbyregisteredpracticaleffectthreshold;conditionalcross-trackdiagnostic,notaprovenuniversalFWERtest',rules='Noall-gatespassmeansnopromotion. Userforbidsdeploymentevenifanexposedresearchcandidatepasses.',calibration_gate='Nonworsening logloss/ECEforendpoint; expansionBrier and80%coverageerrorforRV; strongsimpleerrorcontrolforreliability',engineering='ExtraalgebraicBriercontroladdsafalsificationbaselineonly; itdoesnotmodifyregisteredforecastsorparameters'))
    print('Null ranks and fixed all-gates verdicts saved',len(rows),flush=True)

if __name__=='__main__':main()
