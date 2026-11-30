from .common import *
from .summarize import ci

FAMILY={'H1':['future_scale'],'H2':['term_tilt'],'H3':['future_scale','first_only','fixed_decay','past_decay'],'H4':['implied_realized'],'H5':['asymmetry'],'H6':['conditional_shape','fixed_shape','random_shape']}

def main():
    scores=read_csv(OUT/'scores/future-C.csv.gz');scores=scores[scores.horizon.isin([5,21])];agg=read_csv(OUT/'comparison/C-complete.csv');contrasts=read_csv(OUT/'comparison/C-paired-intervals.csv');actual=contrasts[contrasts.metric.eq('rv_crps')];null=read_csv(OUT/'validation/conditional-refit-nulls.csv');ranks=[]
    base=agg[agg.model.eq('parent')].set_index(['parent','clock','horizon']).rv_crps.to_dict();null['gain']=[base[(r.parent,r.clock,r.horizon)]-r.rv_crps for r in null.itertuples()]
    for hyp,arms in FAMILY.items():
        a=actual[actual.model.isin(arms)];best=a.sort_values('gain',ascending=False).iloc[0];w=null[null.model.isin(arms)].groupby('world').gain.max();ranks.append(dict(hypothesis=hyp,metric='rv_crps',selected_parent=best.parent,selected_clock=best.clock,selected_horizon=best.horizon,selected_model=best.model,gain=best.gain,worlds=len(w),rank_fraction=(1+int((w>=best.gain).sum()))/100))
    global_rv=null.groupby('world').gain.max();best_rv=actual.sort_values('gain',ascending=False).iloc[0];ranks.append(dict(hypothesis='GLOBAL_RV',metric='rv_crps',selected_parent=best_rv.parent,selected_clock=best_rv.clock,selected_horizon=best_rv.horizon,selected_model=best_rv.model,gain=best_rv.gain,worlds=99,rank_fraction=(1+int((global_rv>=best_rv.gain).sum()))/100));worldmax=[global_rv/.0005]
    targetnull=read_csv(OUT/'validation/target-specific-nulls.csv');targetrows=[];case_rows=[];bands=read_csv(OUT/'scores/term-bands.csv.gz');m=read_csv(OUT/'database/daily.csv',index_col=0);pos=dict(zip(m.index,range(len(m))))
    for key,g in scores.groupby(['horizon','parent','clock']):
        h,parent,clock=key
        for model,t in g.groupby('model'):
            for q in t.itertuples():
                for metric,value in [('down_semivar_crps',q.downvar_crps),('up_semivar_crps',q.upvar_crps),('endpoint_crps',q.endpoint_crps)]:case_rows.append(dict(day=q.day,horizon=h,parent=parent,clock=clock,model=model,metric=metric,cohort=q.cohort,loss=value))
            b=bands[bands.parent.eq(parent)&bands.clock.eq(clock)&bands.model.eq(model)&bands.day.isin(t.day)&(bands['last']<=h)]
            for day,v in b.groupby('day'):case_rows.append(dict(day=day,horizon=h,parent=parent,clock=clock,model=model,metric='band_qlike',cohort=t[t.day.eq(day)].cohort.iloc[0],loss=float(np.sum(v.qlike*v.n_sessions/h))))
    cases=pd.DataFrame(case_rows);write('validation/target-specific-actual-cases.csv.gz',cases)
    for key,g in cases.groupby(['horizon','parent','clock','metric']):
        baseg=g[g.model.eq('parent')].set_index('day')
        for model,v in g.groupby('model'):
            if model=='parent':continue
            z=v.set_index('day').join(baseg[['loss']],rsuffix='_base');diff=z.loss_base-z.loss;r=dict(horizon=key[0],parent=key[1],clock=key[2],metric=key[3],model=model,n=len(z),gain=diff.mean(),later_gain=diff[z.cohort.eq('later')].mean(),parent_mean=z.loss_base.mean(),candidate_mean=z.loss.mean())
            for bl in [21,42]:r[f'low{bl}'],r[f'high{bl}']=ci(diff,bl)
            targetrows.append(r)
    targets=pd.DataFrame(targetrows);write('comparison/target-specific-intervals.csv',targets)
    for hyp,metrics,arms,scale in [('H2',['band_qlike'],FAMILY['H2'],.01),('H5',['down_semivar_crps','up_semivar_crps'],FAMILY['H5'],1e-5),('H6',['endpoint_crps'],FAMILY['H6'],.0001)]:
        a=targets[targets.metric.isin(metrics)&targets.model.isin(arms)];best=a.sort_values('gain',ascending=False).iloc[0];n=targetnull[targetnull.metric.isin(metrics)].copy();b=n[n.model.eq('parent')].set_index(['world','parent','clock','horizon','metric']).loss.to_dict();n=n[n.model.isin(arms)];n['gain']=[b[(r.world,r.parent,r.clock,r.horizon,r.metric)]-r.loss for r in n.itertuples()];w=n.groupby('world').gain.max();worldmax.append(w/scale);ranks.append(dict(hypothesis=hyp+'_target',metric=best.metric,selected_parent=best.parent,selected_clock=best.clock,selected_horizon=best.horizon,selected_model=best.model,gain=best.gain,worlds=len(w),rank_fraction=(1+int((w>=best.gain).sum()))/100))
    thresholds={'rv_crps':.0005,'band_qlike':.01,'down_semivar_crps':1e-5,'up_semivar_crps':1e-5,'endpoint_crps':.0001};observed=max(r['gain']/thresholds[r['metric']] for r in ranks);gw=pd.concat(worldmax,axis=1).max(axis=1);ranks.append(dict(hypothesis='GLOBAL_CONDITIONAL_SCORE_MAX',metric='practical_standardized_max',gain=observed,worlds=99,rank_fraction=(1+int((gw>=observed).sum()))/100))
    write('validation/reselection-ranks.csv',pd.DataFrame(ranks));rankmap={r['hypothesis']:r['rank_fraction'] for r in ranks};verdict=[];fresh=read_csv(OUT/'scores/completed-filter-control.csv')
    for q in actual.itertuples():
        hypo=next(k for k,v in FAMILY.items() if q.model in v);g=scores[scores.horizon.eq(q.horizon)&scores.parent.eq(q.parent)&scores.clock.eq(q.clock)];new=g[g.model.eq(q.model)].set_index('day');old=g[g.model.eq('parent')].set_index('day').reindex(new.index)
        lp=lambda t:np.mean(-np.log(np.clip(np.where(t.expand25_event.to_numpy()>0,t.expand25_p.to_numpy(),1-t.expand25_p.to_numpy()),1e-5,1)))
        strongparent='raw_IV' if q.horizon==5 else 'Gaussian_EGARCH';strong=scores[scores.horizon.eq(q.horizon)&scores.parent.eq(strongparent)&scores.clock.eq(q.clock)&scores.model.eq('parent')].set_index('day').reindex(new.index)
        if q.horizon==21 and q.clock=='1815':strong=fresh[fresh.horizon.eq(q.horizon)].set_index('day').reindex(new.index)
        diff=strong.rv_crps-new.rv_crps;stronglo21=ci(diff,21)[0];stronglo42=ci(diff,42)[0]
        checks=dict(aggregate=q.gain>0,practical=q.gain>=.0005,later=q.later_gain>0,block21=q.low21>0,block42=q.low42>0,phases=q.positive_phase_fraction>=.6,calibration=abs(new.rv_cover80.mean()-.8)<=abs(old.rv_cover80.mean()-.8)+.02 and lp(new)<=lp(old),distribution=new.endpoint_crps.mean()<=old.endpoint_crps.mean(),strong_parent=diff.mean()>=.0005 and stronglo21>0 and stronglo42>0,null=rankmap[hypo]<=.05,timing=True)
        verdict.append(dict(hypothesis=hypo,parent=q.parent,clock=q.clock,horizon=q.horizon,model=q.model,gain=q.gain,all_gates_pass=all(checks.values()),failed_gates=','.join(k for k,v in checks.items() if not v),**checks))
    v=pd.DataFrame(verdict);write('validation/fixed-rule-verdicts.csv',v)
    eligible=[]
    for (model,clock),g in v.groupby(['model','clock']):
        if len(g)==4 and g.all_gates_pass.all():eligible.append((model,clock,g.gain.mean()))
    selected=max(eligible,key=lambda x:x[2]) if eligible else None
    save('prospective/frozen-candidate.json',dict(created_utc=now(),status='FROZEN_RESEARCH_SPECIFICATION_ONLY' if selected else 'NO_CANDIDATE_QUALIFIES',selected=selected,rule='Exactlypreregisteredbothparents×bothhorizonsallgatesatoneclock; maximizeaverageC-RVCRPSgain; noissuance',training_cutoff='2026-11-17',research_code_hashes={p.name:sha(p) for p in (ROOT/'research/nifty_forecast_v30').glob('*.py')},parent_reference='ExactV26GaussianEGARCHandV28rawIVprefixreplays; targetCnextfullsessions;15:00or18:15',operational_issuance=False,remaining_2026_limit='Decemberhas31calendardays: eveniftradingoccurredeveryday, atmostonedisjoint21sessionwindowandsixdisjoint5sessionwindows. Ordinaryweekdaycountis23beforeexchangeholidaysorspecialsessions; actualNSEcalendarrequiresverification. Insufficientindependentmonthlyevidence.',postfreeze='Alreadyexaminedpostfreezeobservationsnotpristineholdout',no_2027_targets=True))
    print('RVandtarget-specificnullranks andcandidatefreezecomplete',len(v),'fullpasses',v.all_gates_pass.sum(),flush=True)

if __name__=='__main__':main()
