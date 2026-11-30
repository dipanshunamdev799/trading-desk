"""Independent score checks, fixed-rule inference and complete comparison tables."""
import numpy as np,pandas as pd
from .study_20261130 import *
from .endpoint_20261130 import FAMILY,parent_data,probabilities
from research.nifty_forecast_v27.common import block_intervals


def summary(t,metrics):
    rows=[]
    for (h,name),g in t.groupby(['horizon','model']):
        row=dict(horizon=h,model=name,n=len(g),**g[metrics].mean().to_dict())
        if 'cohort' in g:
            for cohort in ['early','later']:
                z=g[g.cohort.eq(cohort)]
                row.update({k+'_'+cohort:float(z[k].mean()) for k in metrics});row['n_'+cohort]=len(z)
        rows.append(row)
    return pd.DataFrame(rows)


def paired(t,refs,metrics,domain):
    rows=[]
    for h,g in t.groupby('horizon'):
        for reference in refs:
            r=g[g.model.eq(reference)].set_index('day')
            if not len(r):continue
            for name,q in g.groupby('model'):
                if name==reference:continue
                q=q.set_index('day').reindex(r.index)
                for metric in metrics:
                    d=r[metric]-q[metric];finite=d.dropna()
                    if not len(finite):continue
                    row=dict(domain=domain,horizon=h,reference=reference,model=name,metric=metric,n=len(finite),gain=float(finite.mean()))
                    for block in [21,42]:
                        ci=block_intervals(finite.to_numpy(),block,SEED+h+block+len(name))
                        row[f'lower_b{block}']=ci['lower'];row[f'upper_b{block}']=ci['upper']
                    if 'cohort' in r:
                        row['early']=float(d[r.cohort.eq('early')].mean());row['later']=float(d[r.cohort.eq('later')].mean())
                    phase=[float(d.iloc[p::h].mean()) for p in range(int(h))]
                    row.update(phases_positive=sum(x>0 for x in phase),n_phases=int(h),phase_min=min(phase),phase_max=max(phase))
                    months=sorted(set(r.index.str[:7]));leave=[float(d[r.index.str[:7]!=mo].mean()) for mo in months]
                    row.update(leave_evaluation_month_out_min=min(leave),leave_evaluation_month_out_max=max(leave))
                    rows.append(row)
    return pd.DataFrame(rows)


def summarize():
    e=pd.read_csv(OUT/'endpoints/cases.csv.gz');m=pd.read_csv(OUT/'magnitude/cases.csv.gz');r=pd.read_csv(OUT/'risk/path-cases.csv.gz')
    ep=pd.read_csv(V26/'reproduction/endpoint-cases.csv.gz')
    for h,name in [(5,'V25_direct75_VAR25'),(21,'V24_StudentGJR_sign_path')]:
        z=ep[ep.horizon.eq(h)&ep.model.eq(name)].copy();z['model']='REF_'+name;e=pd.concat([e,z],ignore_index=True)
    for path,name,h in [(V26/'stack/cases.csv.gz','stack_risk_only',5),(V26/'scheduled/endpoint-cases.csv.gz','schedule_position_interaction',21)]:
        z=pd.read_csv(path);z=z[z.horizon.eq(h)&z.model.eq(name)].copy();z['model']='REF_'+name;e=pd.concat([e,z],ignore_index=True)
    mets=['brier','log_loss','crps','mae','squared_error','cover80','width80','mean','median','p']
    eb=summary(e,mets);eb['rmse']=np.sqrt(eb.squared_error);write('comparison/endpoint-metrics.csv',eb)
    write('comparison/endpoint-intervals.csv',paired(e,['parent','common_controls','REF_stack_risk_only','REF_schedule_position_interaction'],['brier','crps'],'endpoint'))
    mb=summary(m,mets);mb['rmse']=np.sqrt(mb.squared_error);write('comparison/magnitude-metrics.csv',mb)
    write('comparison/magnitude-intervals.csv',paired(m,['mag_parent','mag_bias'],['crps'],'magnitude'))
    rmets=['rv_mae','rv_se','rv_crps','variance_qlike','variance_qlike_ev','rv_cover80','rv_width80','expand25_brier','expand25_log_loss','expand50_brier','contract20_brier','high_state_brier','enter_high_brier',
           'endpoint_brier','endpoint_crps','endpoint_log_loss','range_crps','range_cover80','drawdown_crps','drawdown_cover80','up_touch_brier','down_touch_brier']
    rb=summary(r,rmets);rb['rv_rmse']=np.sqrt(rb.rv_se);write('comparison/risk-path-metrics.csv',rb)
    write('comparison/risk-path-intervals.csv',paired(r,['Gaussian_EGARCH','raw_IV','V27_persistent_HFHAR'],['rv_crps','variance_qlike','expand25_brier','endpoint_crps','range_crps','drawdown_crps'],'risk'))
    t=pd.read_csv(OUT/'mechanisms/transmission-cases.csv.gz');write('comparison/transmission-metrics.csv',summary(t,['squared_error']))
    write('comparison/transmission-intervals.csv',paired(t,['common_controls'],['squared_error'],'transmission'))
    l=pd.read_csv(OUT/'risk/lifetime-feature-cases.csv.gz')
    lb=l.groupby(['horizon','kind','model']).agg(n=('day','size'),qlike=('qlike','mean')).reset_index();write('comparison/information-lifetimes.csv',lb)
    lp=pd.read_csv(OUT/'risk/path-information-lifetimes.csv.gz')
    bands=[]
    for (day,name),g in lp[lp.kind.eq('cumulative')].groupby(['day','model']):
        prev_h=0;prev_f=prev_a=0.
        for row in g.sort_values('horizon').itertuples():
            h=row.horizon;f=(h*row.forecast_variance-prev_f)/(h-prev_h);a=(h*row.actual_variance-prev_a)/(h-prev_h);q=a/f
            bands.append(dict(day=day,model=name,first_session=prev_h+1,last_session=h,forecast_variance=f,actual_variance=a,qlike=q-np.log(q)-1))
            prev_h=h;prev_f=h*row.forecast_variance;prev_a=h*row.actual_variance
    write('risk/incremental-band-cases.csv.gz',pd.DataFrame(bands))
    write('comparison/incremental-bands.csv',pd.DataFrame(bands).groupby(['model','first_session','last_session']).agg(n=('day','size'),qlike=('qlike','mean')).reset_index())
    ev=pd.read_csv(OUT/'events/forecast-cases.csv.gz')
    es=ev.groupby(['horizon','model']).agg(n_announcements=('event_id','size'),n_dates=('day','nunique'),brier=('brier','mean'),crps=('crps','mean'),mae=('mae','mean'),cover80=('cover80','mean'),width80=('width80','mean')).reset_index()
    write('comparison/event-metrics.csv',es)
    # Dependence intervals use a single mean loss per market decision date.
    evd=ev.groupby(['day','horizon','model'])[['brier','crps']].mean().reset_index()
    write('comparison/event-intervals.csv',paired(evd,['reaction_only'],['brier','crps'],'event'))
    cs=pd.read_csv(OUT/'constituents/date-cases.csv');gain=(cs.baseline_squared_error-cs.squared_error).to_numpy()
    pci=[block_intervals(gain,b,SEED+b) for b in [21,42]]
    perms=np.array([json.loads(s) for s in cs.permutation_predictions]);null=np.mean((cs.active_actual.to_numpy()[:,None]-perms)**2,axis=0)
    save('comparison/constituent-summary.json',dict(dates=len(cs),baseline_mse=float(cs.baseline_squared_error.mean()),economic_mse=float(cs.squared_error.mean()),permutation_mse_mean=float(null.mean()),permutation_worlds=39,rank_fraction=float((1+np.sum(null<=cs.squared_error.mean()))/40),intervals=pci,stock_rows_not_independent=True))
    # First-stage/parameter/measurement states remain chronological under training-episode deletions.
    F=pd.read_csv(OUT/'database/features.csv',index_col=0);delete=[]
    for h in (5,21):
        ef,_=parent_data(h);truth=ef.actual.gt(0).to_numpy()
        for month in ['2026-01','2026-04']:
            pp,nn,_=probabilities(ef,F,'oil_fx_interaction',exclude_training_month=month)
            for day,p,n,y in zip(ef.day,pp,nn,truth):delete.append(dict(day=day,horizon=h,excluded_training_episode=month,p=p,brier=(p-y)**2,n_train=n))
    write('validation/training-episode-deletion-cases.csv.gz',pd.DataFrame(delete))
    save('validation/training-episode-definition.json',dict(months=['2026-01','2026-04'],scope='Drop any labeled parent training outcome whose day-to-target window overlaps the episode; refit correction head and its training-only scaler. Previously constructed market/statistical-innovation state history remains available. This is not deletion of the market from existence.',primary_model='oil_fx_interaction',original_cases_unchanged=True))
    print('Comparison metrics, intervals, phase/month and genuine training-label deletion refits saved',flush=True)


def independent():
    from research.nifty_forecast_v27.review_20261130 import cdf_crps
    from research.nifty_forecast_v27.lab import case_frame
    checks=[]
    for receipt in RAW.rglob('*.receipt.json'):
        j=json.loads(receipt.read_text(encoding='utf-8-sig'));file=j.get('saved_file');digest=j.get('saved_sha256')
        if file and digest:checks.append(dict(file=file,sha_match=(RAW/file).is_file() and sha(RAW/file)==digest))
    assert all(c['sha_match'] for c in checks)
    write('verification/raw-source-hashes.csv',pd.DataFrame(checks))
    availability=pd.read_csv(OUT/'database/availability-casebook.csv.gz');ok=availability.eligible.astype(bool)
    assert (pd.to_datetime(availability.loc[ok,'available_utc'],utc=True)<=pd.to_datetime(availability.loc[ok,'cutoff_utc'],utc=True)).all()
    max_errors={};n=0
    for folder,scale in [('endpoints',False),('magnitude',True)]:
        t=pd.read_csv(OUT/f'{folder}/cases.csv.gz');z=np.load(OUT/f'{folder}/parent-laws.npz');aa,ww,oo=z['atoms'],z['weights'],z['offsets']
        for row in t.itertuples():
            k=int(row.parent_law);a=aa[oo[k]:oo[k+1]].copy();w=ww[oo[k]:oo[k+1]].copy();w=w/w.sum()
            if scale:a=np.where(a<0,a*row.k_negative,a*row.k_positive)
            elif row.kind=='log_location':a=np.expm1(np.log1p(a)+row.parameter)
            elif row.model!='parent':
                pos=a>0;neg=a<0;zero=float(w[a==0].sum());qp=float(w[pos].sum());qn=float(w[neg].sum())
                if qp:w[pos]*=row.parameter/qp
                if qn:w[neg]*=(1-zero-row.parameter)/qn
                w=w/w.sum()
            p=float(w[a>0].sum());mu=float(w@a);crps=cdf_crps(a,float(row.actual),w)
            for metric,value in [('p',p),('mean',mu),('crps',crps),('brier',(p-(row.actual>0))**2)]:
                error=abs(value-getattr(row,metric));max_errors[metric]=max(max_errors.get(metric,0.),error);assert error<1e-10,(folder,row.day,row.model,metric,error)
            n+=1
    risk=pd.read_csv(OUT/'risk/path-cases.csv.gz').set_index(['model','day','horizon']);z=np.load(OUT/'risk/rv-laws.npz');frames={h:case_frame(h).set_index('day') for h in (5,21)};rn=0
    for key,atoms in zip(z['keys'],z['values']):
        name,day,hh=str(key).split('|');h=int(hh);row=risk.loc[(name,day,h)];c=frames[h].loc[day]
        crps=cdf_crps(atoms,c.actual_cc);p=float(np.mean(atoms>=1.25*c.anchor));mean=float(np.mean(atoms));ql=(c.actual_cc/mean)**2;ql=ql-np.log(ql)-1
        for metric,value in [('rv_crps',crps),('expand25_p',p),('variance_qlike',ql)]:
            err=abs(value-row[metric]);max_errors[metric]=max(max_errors.get(metric,0.),err);assert err<1e-10,(key,metric,err)
        rn+=1
    # Correct V27 filtering/state mechanism explicitly resists future source perturbations.
    from research.nifty_forecast_v27.paths import har_state
    from research.nifty_forecast_v27.lab import data
    m=data();sent=[]
    for i in [220,330,420]:
        mm=m.copy();columns=['daily_sq','overnight_sq','rv_5m_ss','final_sq']
        for col in columns:mm.loc[mm.index[i]:,col]=mm.loc[mm.index[i]:,col]*100+1.
        delta=abs(har_state(m,i)-har_state(mm,i));assert delta==0;sent.append(dict(origin=m.index[i],state_change=delta))
    save('verification/independent-numerics.json',dict(checked_at_utc=now(),raw_source_files=len(checks),raw_hash_failures=0,availability_rows=int(ok.sum()),all_available_before_cutoff=True,endpoint_magnitude_laws=n,risk_laws=rn,max_abs_errors=max_errors,risk_future_source_sentinels=sent,meaning='Independent score/custody checks; no claim of independent market validation.'))
    print('Independent law arithmetic passed',n,'endpoint/magnitude;',rn,'risk laws',flush=True)


def null_verdicts():
    e=pd.read_csv(OUT/'comparison/endpoint-metrics.csv');ei=pd.read_csv(OUT/'comparison/endpoint-intervals.csv');r=pd.read_csv(OUT/'comparison/risk-path-metrics.csv')
    null=pd.read_csv(OUT/'validation/economic-refit-nulls.csv');risknull=pd.read_csv(OUT/'validation/risk-state-nulls.csv');ranks=[]
    for h in (5,21):
        obs=e[e.horizon.eq(h)&e.model.isin(FAMILY)].set_index('model').brier;best=obs.idxmin();n=null[null.horizon.eq(h)].groupby('seed').brier.min()
        ranks.append(dict(domain='economic_sign',horizon=h,selected_model=best,observed=float(obs.min()),null_selected_mean=float(n.mean()),nulls_as_good=int((n<=obs.min()).sum()),rank_fraction=float((1+(n<=obs.min()).sum())/40)))
        family=['TRANS_HF_rho05','TRANS_HF_rho08','TRANS_GIFT_rho05'];o=r[r.horizon.eq(h)&r.model.isin(family)].set_index('model').rv_crps;n=risknull[risknull.horizon.eq(h)].groupby('seed').rv_crps.min()
        ranks.append(dict(domain='fixed_transient',horizon=h,selected_model=o.idxmin(),observed=float(o.min()),null_selected_mean=float(n.mean()),nulls_as_good=int((n<=o.min()).sum()),rank_fraction=float((1+(n<=o.min()).sum())/40)))
    write('validation/reselection-ranks.csv',pd.DataFrame(ranks))
    # No data-derived thresholds: use the immutable registration's literal practical/uncertainty rules.
    verdict=[]
    for h in (5,21):
        ref=e[e.horizon.eq(h)&e.model.eq('parent')].iloc[0]
        for name in FAMILY+['location_economic','location_bias']:
            metric='crps' if name.startswith('location_') else 'brier';threshold=.0001 if metric=='crps' else .002
            ob=e[e.horizon.eq(h)&e.model.eq(name)].iloc[0];ci=ei[ei.horizon.eq(h)&ei.reference.eq('parent')&ei.model.eq(name)&ei.metric.eq(metric)].iloc[0]
            gain=float(ref[metric]-ob[metric]);rank=next(x['rank_fraction'] for x in ranks if x['domain']=='economic_sign' and x['horizon']==h)
            support=gain>=threshold and ci.lower_b21>0 and ci.lower_b42>0 and ci.later>0 and rank<=.05
            # An intercept-only result cannot be evidence of new cross-asset information.
            if name=='location_bias':support=False
            verdict.append(dict(horizon=h,model=name,metric=metric,gain=gain,minimum_practical_gain=threshold,verdict='SUPPORTED EXPOSED CANDIDATE' if support else 'PARTIAL / below predeclared gates' if gain>0 else 'NOT SUPPORTED',rank_fraction=rank,lower_b21=ci.lower_b21,lower_b42=ci.lower_b42,later_gain=ci.later))
    write('validation/fixed-rule-endpoint-verdicts.csv',pd.DataFrame(verdict))
    print('Fixed-rule verdicts written; protocol unchanged',flush=True)


def extra():
    r=pd.read_csv(OUT/'risk/path-cases.csv.gz');e=pd.read_csv(OUT/'endpoints/cases.csv.gz')
    write('comparison/decay-only-ablation-intervals.csv',paired(r[r.model.isin(['CONSTANT_multiplier_HF','TRANS_HF_rho05','TRANS_HF_rho08','FIXED_first_session_HF'])],['CONSTANT_multiplier_HF'],['rv_crps','variance_qlike','endpoint_crps'],'decay_only'))
    metrics=[c for c in r if c.endswith(('_brier','_log_loss')) or c in ['rv_mae','rv_crps','rv_se','variance_qlike','variance_qlike_ev','rv_cover80','rv_width80']]
    board=summary(r,metrics);board['rv_rmse']=np.sqrt(board.rv_se);write('comparison/complete-risk-distribution-metrics.csv',board)
    bins=[]
    for domain,t,pcol,ycol in [('endpoint',e,'p','actual'),('expansion',r,'expand25_p','expand25_event')]:
        for (h,name),g in t.groupby(['horizon','model']):
            y=g[ycol].gt(0).astype(int)
            ix=np.minimum((g[pcol]*5).astype(int),4)
            for k,rows in g.groupby(ix):
                bins.append(dict(domain=domain,horizon=h,model=name,bin=int(k),n=len(rows),mean_probability=float(rows[pcol].mean()),observed_frequency=float(y.loc[rows.index].mean())))
    write('comparison/calibration-bins.csv',pd.DataFrame(bins))
    save('verification/engineering-amendments.json',dict(scope='Implementation corrections before corresponding result file was completed; no scored model discarded or selected by the corrections.',items=[
        'Pandas3 Series datetime uses .dt.as_unit(ns); applied before feature table or forecasts existed.',
        'Path scoring dictionaries explicitly merge overlapping RV metric keys; no risk experiment scores had been saved at failure.',
        'CSV-serialized HF starting states did not guarantee bitwise original path reproduction. Recomputed the original full-precision HAR/GIFT states from unchanged source before running the path experiment; all1325reference path hashes then matched.'
    ],primary_verdict_rule_changed=False))


def auxiliary_intervals():
    t=pd.read_csv(OUT/'mechanisms/raw-and-sector-cases.csv.gz');rows=[]
    for (mechanism,target_name),g in t.groupby(['mechanism','target']):
        q=g.rename(columns={'design':'model'})
        s=paired(q,['own_common'],['squared_error'],'auxiliary_sector')
        s['mechanism']=mechanism;s['target']=target_name;rows.append(s)
    write('comparison/raw-and-sector-intervals.csv',pd.concat(rows,ignore_index=True))
    l=pd.read_csv(OUT/'risk/lifetime-feature-cases.csv.gz');rows=[]
    for kind,g in l.groupby('kind'):
        s=paired(g,['parent','iv'],['qlike'],'auxiliary_lifetime');s['kind']=kind;rows.append(s)
    write('comparison/information-lifetime-intervals.csv',pd.concat(rows,ignore_index=True))
    print('Auxiliary sector and lifetime matched block intervals saved',flush=True)


if __name__=='__main__':
    import sys
    {'summary':summarize,'independent':independent,'verdicts':null_verdicts,'extra':extra,'auxiliary-intervals':auxiliary_intervals}[sys.argv[1]]()
