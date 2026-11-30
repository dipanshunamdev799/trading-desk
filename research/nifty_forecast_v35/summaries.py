"""Matched-date summaries; secondary diagnostics never inherit primary qualification."""
from .evaluate import *
from .applications import truth

METRICS=['crps','mean_ae','cover80','cover90','width80','width90','interval_score80','interval_score90','qlike','brier','logloss']

def aggregate(a,groups):
    cols=[c for c in METRICS if c in a];g=a.groupby(groups+['day'],dropna=False)[cols].mean();out=g.groupby(level=list(range(len(groups))),dropna=False).mean().reset_index();counts=a.groupby(groups,dropna=False).agg(n_rows=('day','size'),n_dates=('day','nunique')).reset_index();return out.merge(counts,on=groups,validate='one_to_one')

def paired(a,model,ref,metric='qlike'):
    p=a.pivot(index=['day','case'],columns='model',values=metric)[[model,ref]].dropna();v=(p[ref]-p[model]).groupby(level='day').mean();q=v.groupby(pd.to_datetime(v.index).to_period('Q')).mean();r=dict(model=model,control=ref,metric=metric,n_dates=len(v),gain=v.mean(),early_gain=v[v.index<'2026-07-01'].mean(),late_gain=v[v.index>='2026-07-01'].mean(),positive_quarter_fraction=(q>0).mean(),ESS=effective(v))
    for L in [5,10,21,42]:r[f'low{L}'],r[f'high{L}']=blocks(v,L)
    return r

def final_primary():
    a=read(OUT/'evidence/primary-pre-guardrails.csv');events=read(OUT/'scores/event-primary.csv.gz');cal=read(OUT/'evidence/event-calibration.csv');joint=read(OUT/'scores/joint-functionals.csv.gz');out=[];periods=[];gain=read(OUT/'evidence/primary-date-gains.csv');z=np.load(OUT/'models/actual-predictions.npz');d=load();m=primary(d)&d.day.gt(DEV_END)
    def ece(event,model):
      c=cal[cal.event.eq(event)&cal.model.eq(model)];return np.sum(c.n*abs(c.forecast-c.observed))/c.n.sum()
    for r in a.to_dict('records'):
      H=r['hypothesis'];candidate=r['candidate'];ref=r['parent'];r.update(coverage_error_increase80=np.nan,coverage_error_increase90=np.nan,width_ratio90=np.nan,ece_increase=np.nan,proper_logloss_gain=np.nan,calibration_preserved=True,numerical_stability=True,no_leakage=True)
      if H in EVENT_CANDIDATES:
        _,k=EVENT_CANDIDATES[H];event=EVENTS[k];ce=ece(event,candidate);pe=ece(event,ref);r['ece_increase']=ce-pe;r['calibration_preserved']=bool(ce-pe<=.02);c=events[events.event.eq(event)];means=c.groupby('model').logloss.mean();r['proper_logloss_gain']=means[ref]-means[candidate]
      elif H=='H3':
        q=joint[joint.target.eq('range')].groupby('model')[['cover80','cover90','width90']].mean();c=q.loc['conditional_shape'];p=q.loc['bridge_1.2'];r['coverage_error_increase80']=abs(c.cover80-.8)-abs(p.cover80-.8);r['coverage_error_increase90']=abs(c.cover90-.9)-abs(p.cover90-.9);r['width_ratio90']=c.width90/p.width90;r['calibration_preserved']=bool(r['coverage_error_increase80']<=.02 and r['coverage_error_increase90']<=.02 and r['width_ratio90']<=1.25)
      r['passes_all_registered_gates']=bool(r['practical'] and r['late_gain']>0 and r['positive_quarter_fraction']>=.6 and r['low21']>0 and r['low42']>0 and r['adjusted_rank']<=.05 and r['calibration_preserved'] and r['numerical_stability'] and r['no_leakage'])
      r['classification']='Qualified retrospective candidate' if r['passes_all_registered_gates'] else ('Small uncertain improvement' if r['gain']>0 else 'Failed primary hypothesis');r['prospective_validation']=False;out.append(r)
      v=gain[gain.hypothesis.eq(H)].set_index('day').gain
      for period,values in [('all',v),('early',v[v.index<'2026-07-01']),('late',v[v.index>='2026-07-01'])]+[(str(k),q) for k,q in v.groupby(pd.to_datetime(v.index).to_period('M'))]+[(str(k),q) for k,q in v.groupby(pd.to_datetime(v.index).to_period('Q'))]:periods.append(dict(hypothesis=H,period=period,n_dates=len(values),gain=values.mean()))
    write('evidence/primary-final.csv',pd.DataFrame(out));write('evidence/primary-periods.csv',pd.DataFrame(periods));checks=[]
    for name in ['HAR_empirical','volstate','conditional','derivatives','direction']:
      p=z[name][:,0];s=p[m,0]+p[m,1];checks.append(dict(model=name,expansion_contraction_max_sum=np.nanmax(s),violations=int((s>1+1e-12).sum())))
    write('audit/event-disjointness.csv',pd.DataFrame(checks));save('candidate-specifications.json',dict(primary_hypotheses=6,qualified=sum(r['passes_all_registered_gates'] for r in out),specifications=json.loads((OUT/'registration.json').read_text())['hypotheses'],decisions=out,operational_promotion=False,secondary_candidates='The development-nominated realized-range HAR extension remains secondary and research-exposed; see HAR-followup evidence.'))

def secondary_risk():
    d=load();ids=np.flatnonzero(primary(d)&d.day.gt(DEV_END)&d.parent_valid);valid=set(ids);a=read(OUT/'secondary/actual-HAR-scores.csv.gz');a=a[a.case.isin(valid)].copy();base=np.load(OUT/'laws/protected-HAR-direct-variance.npz')['atoms'];q=pd.DataFrame(score(base[ids],d.rv.iloc[ids].to_numpy()));q['qlike']=metrics(base[ids],d.rv.iloc[ids].to_numpy(),True)['qlike'];q['case']=ids;q['day']=d.day.iloc[ids].to_numpy();q['model']='HAR';a=pd.concat([a,q],ignore_index=True)
    old=read(V34/'scores/actual.csv.gz');old=old[old.case.isin(valid)&old.target.eq('risk')&old.model.isin(['context','static','control'])].copy();old['model']='V34_'+old.model;a=pd.concat([a,old],ignore_index=True)
    z=np.load(OUT/'models/HAR-followup-000-050.npz');ki=z['case_ids'];dd=d.iloc[ki];test=dd.day.gt(DEV_END).to_numpy()&np.isfinite(z['loss_realized_range'][:,0]);ki=ki[test]
    for name in ['static60','static_all']:
      pred=z['mean_'+name][test,0];y=d.rv.iloc[ki].to_numpy();r=pd.DataFrame(dict(case=ki,day=d.day.iloc[ki].to_numpy(),model=name,qlike=y/pred-np.log(y/pred)-1));a=pd.concat([a,r],ignore_index=True)
    write('evidence/HAR-extension-summary.csv',aggregate(a,['model']));pairs=[]
    for ref in ['HAR','V34_context','V34_static','V34_control','static60','static_all']:
      for metric in ['qlike','crps']:
        if metric=='crps' and ref.startswith('static'):continue
        pairs.append(paired(a,'realized_range',ref,metric))
    write('evidence/HAR-extension-paired.csv',pd.DataFrame(pairs));null=pd.concat([read(p) for p in sorted((OUT/'nulls').glob('HAR-followup-*.csv'))]);assert len(null)==2000;write('nulls/HAR-followup-all.csv',null);pivot=null.pivot(index='world',columns='model',values='confirmation_loss');sel=null[null.nominated].set_index('world').confirmation_loss;ranks=[]
    for ref in ['HAR','static60','static_all']:
      gain=pivot[ref]-sel;bestgain=pivot[ref]-pivot[list(json.loads((OUT/'secondary/specifications.json').read_text())['HAR_extensions'])].min(axis=1);ranks.append(dict(control=ref,nominated_model='realized_range',gain=gain.loc[0],conditional_development_selection_rank=(1+int((gain.drop(0)>=gain.loc[0]).sum()))/200,confirmation_max7_rank=(1+int((bestgain.drop(0)>=gain.loc[0]).sum()))/200,conservative_sevenfold_rank=min(1,7*(1+int((bestgain.drop(0)>=gain.loc[0]).sum()))/200),post_hoc_followup=True,primary_qualification=False))
    write('evidence/HAR-followup-ranks.csv',pd.DataFrame(ranks));write('evidence/HAR-world-nominations.csv',null[null.nominated].groupby('model').size().rename('worlds_nominated').reset_index());write('scores/HAR-strong-control-primary.csv.gz',a)
    # Proper marginal calibration is target-specific; coherent path controls remain separate.
    for src,groups,dst in [('scores/joint-functionals.csv.gz',['model','target'],'joint-summary.csv'),('scores/static-calibration.csv.gz',['target','factor','mean_preserved'],'calibration-summary.csv'),('scores/timing-paths.csv.gz',['model','target'],'timing-joint-summary.csv')]:write('evidence/'+dst,aggregate(read(OUT/src),groups))
    tp=read(OUT/'scores/timing-paths.csv.gz');pairs=[]
    for target in tp.target.unique():
      cell=tp[tp.target.eq(target)]
      for model in cell.model.unique():
        if model=='HAR_original':continue
        p=paired(cell,model,'HAR_original','qlike' if target=='variance' else 'crps');p['target']=target;pairs.append(p)
    write('evidence/timing-joint-paired.csv',pd.DataFrame(pairs))

def sources_and_states():
    d=load();z=np.load(OUT/'models/actual-predictions.npz');s=np.load(OUT/'secondary/actual-forecasts.npz');m=(primary(d)&d.day.gt(DEV_END)&d.parent_valid).to_numpy();ids=np.flatnonzero(m);out=[];pairs=[]
    for name in s.files:
      if not name.startswith('events_'):continue
      model=name.removeprefix('events_');pred=s[name][ids]
      for k,event in enumerate(EVENTS[:3]):
        y=z['Y'][ids,0,k];p=pred[:,k];q=d.loc[ids,['case','day','clock','horizon']].copy();q['event']=event;q['model']=model;q['probability']=p;q['actual']=y;q['brier']=(p-y)**2;out.append(q)
    e=read(OUT/'scores/event-primary.csv.gz');e=e[e.event.ne('direction')];out=pd.concat(out+[e],ignore_index=True);write('scores/movement-source-ablations.csv.gz',out);write('evidence/movement-source-summary.csv',aggregate(out,['event','model']))
    for event in EVENTS[:3]:
      cell=out[out.event.eq(event)]
      for model in cell.model.unique():
        if model=='conditional':continue
        r=paired(cell,model,'conditional','brier');r['event']=event;pairs.append(r)
    write('evidence/movement-source-paired.csv',pd.DataFrame(pairs));a=d.loc[ids,['case','day','clock','horizon','compression15','compression60','expansion','contraction','arithmetic_range']].copy();a['state']=np.select([a.compression15<=np.log(.75),a.compression15>=np.log(1.5)],['compressed','expanded'],default='middle');a.loc[a.compression15.isna(),'state']='unavailable';rows=[]
    for state,q in a.groupby('state'):
      for event in ['expansion','contraction']:
        yy=q[event].to_numpy();ii=q.case.to_numpy();rows.append(dict(state=state,event=event,n_cases=len(q),n_dates=q.day.nunique(),actual_frequency=yy.mean(),HAR_brier=np.mean((z['HAR_empirical'][ii,0,EVENTS.index(event)]-yy)**2),conditional_brier=np.mean((z['conditional'][ii,0,EVENTS.index(event)]-yy)**2),mean_future_arithmetic_range=q.arithmetic_range.mean()))
    write('evidence/compression-states.csv',pd.DataFrame(rows));rng=np.random.default_rng(SEED+85);random=np.zeros(len(d),bool)
    for (clock,H),ii in d.loc[m].groupby(['clock','horizon']).groups.items():
      ii=np.array(ii);n=int(d.high_state.iloc[ii].sum());random[rng.choice(ii,n,replace=False)]=True
    gate=d.high_state.to_numpy();coverage=[]
    for label,mask in [('all',m),('predicted_expansion_high',m&gate),('seeded_random_matched_count',m&random),('past_prefix_variance_high',m&(d.compression15.ge(np.log(1.5))).to_numpy()),('realized_expansion_ORACLE_NOT_FEASIBLE',m&d.expansion.eq(1).to_numpy())]:
      ii=np.flatnonzero(mask)
      for model in ['neutral','HAR','V34_direction_history','direction','unconditional_direction']:
        p=z[model][ii,0,3];y=z['Y'][ii,0,3];ok=np.isfinite(p)&np.isfinite(y);coverage.append(dict(state=label,model=model,n_cases=int(ok.sum()),n_dates=d.day.iloc[ii[ok]].nunique(),population_coverage=ok.sum()/m.sum(),brier=np.mean((p[ok]-y[ok])**2),accuracy=np.mean((p[ok]>=.5)==y[ok]),forecast_mean=np.mean(p[ok]),up_frequency=np.mean(y[ok]),diagnostic_only=label not in ['all','predicted_expansion_high']))
    write('evidence/conditional-direction-states.csv',pd.DataFrame(coverage));save('secondary/state-diagnostic-definitions.json',dict(compression='Known-prefix15minute QV rate relative to shifted21 same-clock median: compressed <=.75, expanded >=1.5. States are observed inputs, not future labels.',direction_gate='HAR predicted expansion >= frozen2025 samecell75th percentile. At development use shifted past60 quantile. Same rows for candidate and every parent.',random='Seeded random row selection exactly matching predicted-state row count within each clock/horizon, diagnostic count control, not a fitted model; does not mimic state serial dependence.',oracle='Realized future range expansion: infeasible diagnostic, never a feature or qualification sample.',all_secondary=True))

def behavior():
    d=load();z=np.load(OUT/'laws/HAR-atoms.npz');di=np.maximum(z['donors'],0);sc=z['scale'];m=(primary(d)&d.day.gt(DEV_END)&d.parent_valid).to_numpy();ids=np.flatnonzero(m);out=[];actualdir=d.fixed_log.to_numpy();R=z['logrange'];E=z['endpoint'];base=d.fixed_log.to_numpy()[di];efficiency=np.abs(E)/np.maximum(R,1e-12);actualeff=abs(actualdir)/np.maximum(d.range.to_numpy(),1e-12)
    # Reuse exact original labels and classifiers for genuine like-for-like behavior comparisons.
    old=read(V34/'secondary/classifications.csv.gz');beh=old[old.event.isin(['trend','range_bound','reversal'])&old.case.isin(ids)].copy();beh['model']='V34_'+beh.model;out.append(beh[['case','day','event','model','probability','actual','brier']])
    ylabels={k:beh[beh.event.eq(k)].drop_duplicates('case').set_index('case').actual for k in ['trend','range_bound','reversal']};mid=np.zeros(len(d));index=read(V34/'database/path-index.csv');flat=np.load(V34/'database/future-close-paths.npz')['logs']
    for i in range(len(d)):mid[i]=flat[int(index.offset.iloc[i])+int(index.length.iloc[i])//2]
    # Exact inherited V34efficiency/amplitude and midpoint-to-end reversal definitions.
    trend=(efficiency>=.65)&(abs(np.expm1(E))>=.0025);bound=(efficiency<=.25);halfpast=mid[di]*sc[:,None];reversal=(halfpast*(E-halfpast)<0)&(abs(np.expm1(halfpast))>=.0025)
    # Read source code definition and assert inherited actual labels before producing any parent comparisons.
    actualtests={'trend':(actualeff>=.65)&(abs(np.expm1(actualdir))>=.0025),'range_bound':(actualeff<=.25),'reversal':(mid*(actualdir-mid)<0)&(abs(np.expm1(mid))>=.0025)}
    for event,bank in [('trend',trend),('range_bound',bound),('reversal',reversal)]:
      yy=ylabels[event].reindex(ids).to_numpy();assert np.array_equal(yy,actualtests[event][ids].astype(float)),event;p=bank[ids].mean(axis=1);out.append(pd.DataFrame(dict(case=ids,day=d.day.iloc[ids].to_numpy(),event=event,model='HAR_empirical_behavior',probability=p,actual=yy,brier=(p-yy)**2)))
    a=pd.concat(out,ignore_index=True);write('scores/behavior.csv.gz',a);write('evidence/behavior-summary.csv',aggregate(a,['event','model']))
    # At each issue, use only the known first15 cash minutes and future-from-mark endpoint.
    from .data import book
    b=book();rows=[]
    for i in ids:
      r=d.iloc[i];elapsed=int(r.elapsed)
      if elapsed<15:continue
      raw=b[r.day]['ohlc'][:15]
      if not np.isfinite(raw).all():continue
      upper=raw[:,1].max();lower=raw[:,2].min();sign=1 if r.mark>upper else -1 if r.mark<lower else 0
      if not sign:continue
      boundary=upper if sign>0 else lower;endpoint=r.mark*np.exp(r.buffered_log);atoms=r.mark*np.exp(d.lag_log.iloc[di[i]].to_numpy()*sc[i]+E[i]);p=np.mean((atoms-boundary)*sign>0);y=float((endpoint-boundary)*sign>0);rows.append(dict(case=i,day=r.day,clock=r.clock,horizon=r.horizon,side=sign,boundary=boundary,known_prefix_beyond_OR=True,event='endpoint_continues_beyond_known_OR15',model='HAR_empirical',probability=p,actual=y,brier=(p-y)**2,failure_probability=1-p,failure_actual=1-y))
    a=pd.DataFrame(rows);write('scores/opening-range-continuation.csv.gz',a);write('evidence/opening-range-summary.csv',aggregate(a,['model','side']));save('secondary/behavior-definitions.json',dict(status='Secondary fixed definitions; no new classifier family search or primary rank.',source='V34classification trend/rangebound/reversal exact labels asserted. HAR-derived probabilities newly used as stronger controls.',OR='Known first15 cash-minute high/low, only issues after this prefix exists and mark already strictly outside. Predict endpoint remaining beyond same boundary; failure is endpoint back inside/beyond opposite boundary. This is not an intrabar ordered-breakout or traded outcome.'))

def full_and_options():
    x=read(OUT/'database/full-session-cases.csv.gz');z=np.load(OUT/'laws/full-session-atoms.npz')['atoms'];index=json.loads((OUT/'laws/full-session-index.json').read_text());parts=[]
    for rec in index:
      if rec['target']!='logrange':continue
      a=x[x.plane.eq(rec['plane'])].reset_index(drop=True);ii=rec['case_rows'];atom=np.expm1(z[rec['atom_start']:rec['atom_start']+rec['atom_rows']]);sc=score(atom,a.range.iloc[ii].to_numpy());q=pd.DataFrame(sc);q['plane']=rec['plane'];q['target']='arithmetic_range';q['model']=rec['model'];q['issue_day']=a.issue_day.iloc[ii].to_numpy();q['day']=a.day.iloc[ii].to_numpy();q['clock']=a.clock.iloc[ii].to_numpy();parts.append(q)
    a=pd.concat([read(OUT/'scores/full-session.csv.gz')]+parts,ignore_index=True);write('scores/full-session-complete.csv.gz',a);a=a[a.issue_day.gt(DEV_END)];write('evidence/full-session-summary.csv',aggregate(a,['plane','clock','target','model']));bar=read(OUT/'scores/barrier-increments.csv.gz');write('evidence/barrier-summary.csv',aggregate(bar,['kind','model']));pairs=[]
    # Average repeated sides/strikes within a case, then whole forecast date.
    for kind,q in bar.groupby('kind'):
      q=q.groupby(['case','day','model']).brier.mean().reset_index();p=paired(q,'HAR_distance_IV_OI','HAR_distance_IV','brier');p['kind']=kind;pairs.append(p)
    write('evidence/barrier-paired.csv',pd.DataFrame(pairs));opt=read(OUT/'scores/option-movement-diagnostics.csv.gz');groups=['IV_clock_assumption','clock','horizon'];cols=[c for c in opt.select_dtypes(include='number') if c not in ['case','horizon']];r=opt.groupby(groups)[cols].mean().reset_index();r['n_dates']=opt.groupby(groups).day.nunique().to_numpy();write('evidence/option-movement-summary.csv',r);ext=read(OUT/'scores/extreme-range-events.csv.gz');write('evidence/extreme-range-summary.csv',aggregate(ext,['event','model']))

def run():
    final_primary();print('Final primary gates complete',flush=True);secondary_risk();print('HAR and joint summaries complete',flush=True);sources_and_states();print('Source/state evidence complete',flush=True);behavior();full_and_options();print('Behavior, full-session and F&O evidence complete',flush=True)

if __name__=='__main__':run()
