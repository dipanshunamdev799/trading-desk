"""Matched scores, date-clustered uncertainty, cohorts and disjoint phases."""
from .common import *
from .data import daily
from functools import lru_cache
from scipy.special import logit,expit
from scipy.optimize import minimize

@lru_cache(maxsize=128)
def draws(n,block):
    rng=np.random.default_rng(SEED+n*101+block);starts=rng.integers(0,n,(999,int(np.ceil(n/block))))
    return ((starts[:,:,None]+np.arange(block))%n).reshape(999,-1)[:,:n].astype(np.int16)
def interval(x,block):
    x=np.asarray(x,float);x=x[np.isfinite(x)]
    if len(x)<3:return [np.nan,np.nan]
    return np.quantile(np.mean(x[draws(len(x),block)],axis=1),[.025,.975])
def metrics(t):
    out=dict(n=len(t),active=int(t.active.sum()) if 'active' in t else len(t))
    for k in ['brier','crps','log_loss','correct','mae','median_ae','pinball','cover80','width80','p','mean','median','clock_p','clock_brier','clock_crps','rv_mae','rv_crps','variance_qlike','expand25_brier','contract20_brier','rv_cover80','rv_width80','range_crps','drawdown_crps','up_touch_brier','down_touch_brier','endpoint_crps','endpoint_brier','brier_error_mse','crps_error_mse','return_mse','qlike','mse']:
        if k in t:out[k]=t[k].mean()
    if 'p' in t and 'actual' in t:
        y=(t.actual.to_numpy()>0).astype(float);p=t.p.to_numpy();pred=p>=.5
        out['balanced_accuracy']=np.mean([np.mean(pred[y==j]==j) for j in [0,1] if (y==j).any()])
        ix=np.clip((p*5).astype(int),0,4);out['ECE5']=sum(np.sum(ix==j)*abs(p[ix==j].mean()-y[ix==j].mean()) for j in range(5) if (ix==j).any())/len(y)
        lp=logit(np.clip(p,1e-6,1-1e-6));A=np.c_[np.ones(len(y)),lp]
        fit=minimize(lambda b:np.sum(np.logaddexp(0,A@b)-y*(A@b))+1e-6*(b@b),[0,1],jac=lambda b:A.T@(expit(A@b)-y)+2e-6*b,method='BFGS')
        out.update(calibration_intercept=float(fit.x[0]),calibration_slope=float(fit.x[1]))
    return out

def contrasts(t,keys,model_col,parent,values,kind):
    rows=[];phases=[];pos={d:i for i,d in enumerate(daily().index)}
    for key,g in t.groupby(keys):
        key=key if isinstance(key,tuple) else (key,);meta=dict(zip(keys,key));base=g[g[model_col].eq(parent)].set_index('day')
        for name,c in g.groupby(model_col):
            if name==parent:continue
            z=c.set_index('day').join(base[values],rsuffix='_parent',how='inner').sort_index()
            for metric in values:
                diff=z[metric+'_parent']-z[metric]
                if not len(diff):continue
                row=dict(domain=kind,**meta,model=name,parent=parent,metric=metric,n=len(diff),gain=diff.mean(),parent_mean=z[metric+'_parent'].mean(),candidate_mean=z[metric].mean())
                for co in ['early','later']:
                    q=diff[z.cohort.eq(co)] if 'cohort' in z else pd.Series(dtype=float);row[co+'_n']=len(q);row[co+'_gain']=q.mean()
                for b in [21,42]:row[f'low{b}'],row[f'high{b}']=interval(diff,b)
                h=int(meta.get('horizon',5));pg=[]
                for phase in range(h):
                    v=diff[np.array([pos[d]%h==phase for d in z.index])]
                    if len(v):phases.append(dict(domain=kind,**meta,model=name,parent=parent,metric=metric,phase=phase,n=len(v),gain=v.mean()));pg.append(v.mean())
                row['positive_phase_fraction']=np.mean(np.array(pg)>0) if pg else np.nan;rows.append(row)
    return pd.DataFrame(rows),pd.DataFrame(phases)

def main():
    d=read_csv(OUT/'endpoints/cases.csv.gz');rows=[];matched=[];bins=[]
    for h in [5,21]:
        q=d[d.horizon.eq(h)]
        sets=[set(q[q.clock.eq(c)&q.model.eq('no_update')].day) for c in ['preauction_0855',*LATE]];common=set.intersection(*sets)
        all6=common&set(q[q.clock.eq('previous_1700')].day)
        matched.append(dict(horizon=h,five_cash_clocks=len(common),six_clocks=len(all6),original=265 if h==5 else 217))
        for scope,days in [('own_population',set(q.day)),('matched_five',common),('matched_six',all6)]:
            for (clock,model),g in q[q.day.isin(days)].groupby(['clock','model']):
                for co,v in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')]),('active',g[g.active.gt(0)])]:
                    if len(v):rows.append(dict(horizon=h,clock=clock,model=model,scope=scope,cohort=co,**metrics(v)))
        q=q[q.day.isin(common)]
        for (clock,model),g in q.groupby(['clock','model']):
            ix=np.clip((g.p.to_numpy()*10).astype(int),0,9)
            for b in range(10):
                v=g.iloc[np.flatnonzero(ix==b)]
                if len(v):bins.append(dict(horizon=h,clock=clock,model=model,bin=b,n=len(v),probability=v.p.mean(),frequency=v.actual.gt(0).mean(),brier=v.brier.mean()))
    write('comparison/endpoint-metrics.csv',pd.DataFrame(rows));write('comparison/matched-populations.csv',pd.DataFrame(matched));write('comparison/reliability-diagrams.csv',pd.DataFrame(bins))
    c,p=contrasts(d[d.clock.isin(['preauction_0855',*LATE])],['horizon','clock'],'model','no_update',['brier','crps','log_loss'],'endpoint');write('comparison/endpoint-intervals.csv',c);write('comparison/endpoint-phases.csv',p)
    # All contemporary protected endpoint references remain separate and matched by day/horizon.
    protected=[]
    sources=[(V26/'stack/cases.csv.gz','stack_risk_only','V26_weekly_risk_stack'),(V26/'scheduled/endpoint-cases.csv.gz','schedule_position_interaction','V26_schedule_position'),(V26/'reproduction/endpoint-cases.csv.gz','V25_direct75_VAR25','V25_direct_VAR')]
    for path,model,label in sources:
        a=read_csv(path);a=a[a.model.eq(model)].copy();a['reference_name']=label;protected.append(a)
    protected=pd.concat(protected,ignore_index=True);write('audit/protected-reference-cases.csv.gz',protected)
    s=[]
    for (h,clock,model),g in d[d.clock.isin(LATE)].groupby(['horizon','clock','model']):
        for (hh,name),b in protected[protected.horizon.eq(h)].groupby(['horizon','reference_name']):
            z=g.set_index('day').join(b.set_index('day')[['brier','crps']],rsuffix='_parent',how='inner')
            if len(z):s.append(dict(horizon=h,clock=clock,model=model,reference=name,n=len(z),brier_gain=(z.brier_parent-z.brier).mean(),crps_gain=(z.crps_parent-z.crps).mean()))
    write('comparison/strong-endpoint-reference-deltas.csv',pd.DataFrame(s))
    risk=read_csv(OUT/'risk/cases.csv.gz');write('comparison/risk-metrics.csv',risk.groupby(['horizon','clock','model']).apply(lambda v:pd.Series(metrics(v)),include_groups=False).reset_index())
    c,p=contrasts(risk,['horizon','clock'],'model','Gaussian_no_update',['rv_crps','rv_mae','variance_qlike','expand25_brier','range_crps','drawdown_crps'],'risk');write('comparison/risk-intervals.csv',c);write('comparison/risk-phases.csv',p)
    prior=read_csv(V28/'risk/path-cases.csv.gz');prior=prior[prior.model.isin(['Gaussian_EGARCH','raw_IV','Student6_EGARCH','Student6_GJR'])];write('audit/protected-risk-references.csv',prior.groupby(['horizon','model']).apply(lambda v:pd.Series(metrics(v)),include_groups=False).reset_index())
    r=[]
    for (h,clock),g in risk[risk.model.eq('prefix_bridge')].groupby(['horizon','clock']):
        for model,b in prior[prior.horizon.eq(h)].groupby('model'):
            z=g.set_index('day').join(b.set_index('day')[['rv_crps','variance_qlike','rv_mae']],rsuffix='_parent',how='inner')
            for met in ['rv_crps','variance_qlike','rv_mae']:
                diff=z[met+'_parent']-z[met];lo21,hi21=interval(diff,21);lo42,hi42=interval(diff,42);r.append(dict(horizon=h,clock=clock,reference=model,metric=met,n=len(z),gain=diff.mean(),low21=lo21,high21=hi21,low42=lo42,high42=hi42))
    write('comparison/strong-risk-reference-deltas.csv',pd.DataFrame(r))
    l=read_csv(OUT/'lifetimes/cases.csv.gz');write('comparison/lifetime-metrics.csv',l.groupby(['horizon','clock','kind','signal']).agg(n=('day','size'),brier=('brier','mean'),qlike=('qlike','mean'),return_mse=('return_mse','mean')).reset_index())
    c,p=contrasts(l,['horizon','clock','kind'],'signal','baseline',['brier','qlike','return_mse'],'lifetime');write('comparison/lifetime-intervals.csv',c);write('comparison/lifetime-phases.csv',p)
    op=read_csv(OUT/'opening/continuation-cases.csv.gz');write('comparison/opening-metrics.csv',op.groupby(['clock','target_kind','signal','state']).agg(n=('day','size'),mse=('mse','mean'),parent_mse=('parent_mse','mean'),actual_mean=('actual','mean'),forecast_mean=('forecast','mean')).reset_index())
    orows=[]
    for key,g in op.groupby(['clock','target_kind','signal']):
        diff=g.parent_mse-g.mse;q=dict(zip(['clock','target_kind','signal'],key));q.update(n=len(g),gain=diff.mean(),parent_mse=g.parent_mse.mean(),candidate_mse=g.mse.mean(),early_gain=diff[g.cohort.eq('early')].mean(),later_gain=diff[g.cohort.eq('later')].mean())
        for b in [21,42]:q[f'low{b}'],q[f'high{b}']=interval(diff,b)
        orows.append(q)
    write('comparison/opening-intervals.csv',pd.DataFrame(orows))
    rel=read_csv(OUT/'reliability/cases.csv.gz');write('comparison/reliability-metrics.csv',rel.groupby(['horizon','clock','model']).apply(lambda v:pd.Series(metrics(v)),include_groups=False).reset_index())
    c,p=contrasts(rel,['horizon','clock'],'model','confidence_width',['brier_error_mse','crps_error_mse'],'reliability');write('comparison/reliability-intervals.csv',c);write('comparison/reliability-phases.csv',p)
    bins=read_csv(OUT/'reliability/conditional-casebook.csv.gz');write('comparison/conditional-reliability.csv',bins.groupby(['horizon','clock','variable','bin']).agg(n=('day','size'),p=('p','mean'),frequency=('actual_up','mean'),brier=('brier','mean'),crps=('crps','mean'),log_loss=('log_loss','mean'),cover80=('cover80','mean')).reset_index())
    sel=read_csv(OUT/'selective/cases.csv.gz');srows=[]
    for key,g in sel.groupby(['horizon','clock','criterion','nominal_coverage']):
        for co,q in [('combined',g),('early',g[g.cohort.eq('early')]),('later',g[g.cohort.eq('later')]),('threshold_active',g[g.active])]:
            if not len(q):continue
            retained=q[q.retained];row=dict(zip(['horizon','clock','criterion','nominal_coverage'],key));row.update(cohort=co,total=len(q),retained=len(retained),actual_coverage=len(retained)/len(q),active_thresholds=int(q.active.sum()),**{k:retained[k].mean() for k in ['brier','crps','log_loss','correct','cover80','width80']});row['brier_gain_vs_all']=q.brier.mean()-retained.brier.mean()
            if co=='combined':
                losses=q.brier.to_numpy();keep=q.retained.to_numpy(float)
                for b in [21,42]:
                    ix=draws(len(q),b);den=keep[ix].sum(axis=1);value=losses[ix].mean(axis=1)-(losses[ix]*keep[ix]).sum(axis=1)/np.maximum(den,1);row[f'low{b}'],row[f'high{b}']=np.quantile(value,[.025,.975])
            srows.append(row)
    write('comparison/selective-metrics.csv',pd.DataFrame(srows))
    revisions=read_csv(OUT/'revisions/cases.csv.gz');rs=[]
    for key,g in revisions.groupby(['horizon','clock','magnitude_bin']):
        row=dict(zip(['horizon','clock','magnitude_bin'],key));row.update(n=len(g),delta_p=g.delta_p.mean(),mean_absolute_revision=abs(g.delta_p).mean(),brier_gain=g.brier_gain.mean(),crps_gain=g.crps_gain.mean(),reward=g.reward.mean(),penalty=g.revision_penalty.mean(),calibration_slope=float(np.sum(g.delta_p*(g.actual-g.prior_p))/max(np.sum(g.delta_p**2),1e-12)),identity_max_error=float(abs(g.brier_gain-g.reward+g.revision_penalty).max()))
        for b in [21,42]:row[f'low{b}'],row[f'high{b}']=interval(g.brier_gain,b)
        rs.append(row)
    write('comparison/revision-metrics.csv',pd.DataFrame(rs))
    rem=read_csv(OUT/'remaining/cases.csv.gz');write('comparison/fixed-remaining-horizon-metrics.csv',rem.groupby(['horizon','clock','kind']).apply(lambda v:pd.Series(metrics(v)),include_groups=False).reset_index())
    print('Complete scores, matched populations, phases and21/42 intervals saved',flush=True)

if __name__=='__main__':main()
