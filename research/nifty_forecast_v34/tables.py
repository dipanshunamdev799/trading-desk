"""Inspectable report tables; date aggregation precedes every inferential summary."""
from .evidence import *

def paired_events(a,eventcol,modelcol='model',metric='brier',controls=('history',)):
    rows=[]
    for event,q in a.groupby(eventcol):
      grain=['day','case']+(['side'] if 'side' in q else []);p=q.pivot_table(index=grain,columns=modelcol,values=metric,aggfunc='mean')
      for model in p:
        for base in controls:
          if base not in p or model==base:continue
          v=(p[base]-p[model]).dropna().groupby(level='day').mean()
          if not len(v):continue
          r=dict(event=event,model=model,control=base,n_dates=len(v),gain=v.mean(),early_gain=v.loc[v.index<'2026-07-01'].mean(),late_gain=v.loc[v.index>='2026-07-01'].mean(),ESS=effective(v))
          for L in [5,10,21,42]:lo,hi=blocks(v,L);r[f'low{L}']=lo;r[f'high{L}']=hi
          rows.append(r)
    return pd.DataFrame(rows)

def run():
    d=frame();raw=read(OUT/'scores/actual.csv.gz');simple=read(OUT/'scores/simple.csv.gz');a=pd.concat([raw,simple],ignore_index=True);a=a[a.day.gt(DEV_END)&~a.special];ids=set(d.loc[primary(d)&d.day.gt(DEV_END),'case']);p=a[a.case.isin(ids)];fields=['brier','correct','qlike','crps','mean_ae','logloss','cover80','cover90','width90'];overall=p.groupby(['target','model','day'])[fields].mean().groupby(['target','model']).mean().reset_index();write('evidence/overall-primary-models.csv',overall)
    h=p.groupby(['target','horizon','model','day'])[fields].mean().groupby(['target','horizon','model']).mean().reset_index();write('evidence/common-clock-horizons.csv',h);more=a.groupby(['target','clock','horizon','model'])[fields].mean().reset_index();write('evidence/all-clock-leaderboard.csv',more)
    # Feature-population support is measured before any imputation.
    f=read(OUT/'database/features.csv.gz');quality=[]
    for group,cols in GROUPS.items():
      for col in cols:
        if col not in f:quality.append(dict(group=group,feature=col,rows=0,dates=0,confirmation_dates=0));continue
        yes=f[col].notna();quality.append(dict(group=group,feature=col,rows=int(yes.sum()),dates=f.loc[yes,'day'].nunique(),confirmation_dates=f.loc[yes&f.day.gt(DEV_END),'day'].nunique()))
    write('evidence/source-feature-support.csv',pd.DataFrame(quality))
    # Opening surprise regimes are defined from information available at the decision.
    regimes=[]
    for c in ['0925','1020']:
      for H in [15,30,60,0]:
        s=d[d.day.gt(DEV_END)&~d.special&d.clock.eq(c)&d.horizon.eq(H)];order={day:i for i,day in enumerate(sorted(d.day.unique()))}
        for name,condition in [('positive_tail',s.surprise_z>.75),('negative_tail',s.surprise_z<-.75),('central',abs(s.surprise_z)<=.75)]:
          q=s[condition];seq=np.array([order[v] for v in q.day]);regimes.append(dict(clock=c,horizon=H,regime=name,n_dates=q.day.nunique(),episodes=int((np.diff(seq)>1).sum()+bool(len(seq))),up_fraction=(q.fixed_log>0).mean(),return_bps=np.expm1(q.fixed_log).mean()*10000,mean_absolute_bps=abs(np.expm1(q.fixed_log)).mean()*10000,mean_future_qv=q.rv.mean()))
    write('evidence/opening-surprise-regimes.csv',pd.DataFrame(regimes))
    conditions={
      'all':np.ones(len(d),bool),'positive_surprise':d.surprise_z.gt(.75),'negative_surprise':d.surprise_z.lt(-.75),'small_surprise':d.surprise_z.abs().le(.75),'aligned_trend':d.trend_agreement.abs().ge(.6),'mixed_trend':d.trend_agreement.abs().le(.2),'prefix_up':d.prefix_return.gt(0),'prefix_down':d.prefix_return.le(0),'FII_long':d.FII_index_futures_own_ratio.gt(0),'European_completed_day':d.global_current_germany.notna()};cond=[]
    for kind in ['return','risk']:
      metric='brier' if kind=='return' else 'qlike';pp=p[p.target.eq(kind)].pivot(index='case',columns='model',values=metric)
      for name,sel in conditions.items():
        cases=d.loc[sel&primary(d)&d.day.gt(DEV_END),'case'];cases=pp.index.intersection(cases)
        if not len(cases):continue
        days=d.day.iloc[cases]
        for model in GROUPS:
          v=pd.Series((pp.loc[cases,'control']-pp.loc[cases,model]).to_numpy(),index=days).groupby(level=0).mean();cond.append(dict(target=kind,condition=name,model=model,n_dates=len(v),n_cases=len(cases),gain=v.mean(),late_gain=v.loc[v.index>='2026-07-01'].mean(),status='Exploratory conditional description; no subgroup selection-adjusted inference'))
    write('evidence/conditional-source-results.csv',pd.DataFrame(cond))
    behavior=read(OUT/'secondary/classifications.csv.gz');bs=behavior.groupby(['event','model','day'])[['brier','logloss','actual','probability']].mean().groupby(['event','model']).mean().reset_index();write('evidence/behavior-classifier-summary.csv',bs);write('evidence/behavior-paired-uncertainty.csv',paired_events(behavior,'event',controls=('history','logit_base','tree_base')))
    path=read(OUT/'paths/scores.csv.gz');events=read(OUT/'paths/events.csv.gz');ps=path.groupby(['target','model','day'])[[c for c in fields if c in path]].mean().groupby(['target','model']).mean().reset_index();write('evidence/path-score-summary.csv',ps);ev=events.groupby(['event','model','day'])[['brier','actual','probability']].mean().groupby(['event','model']).mean().reset_index();write('evidence/path-events-summary.csv',ev);write('evidence/path-event-uncertainty.csv',paired_events(events[~events.event.str.startswith('known_level_')],'event',controls=('historical_paths','HAR_paths')))
    strike=read(OUT/'secondary/intraday-strike-scores.csv.gz');s=strike.groupby(['kind','model','day'])[['brier','logloss','actual','probability']].mean().groupby(['kind','model']).mean().reset_index();write('evidence/intraday-strike-summary.csv',s);write('evidence/intraday-strike-uncertainty.csv',paired_events(strike.rename(columns={'kind':'event'}),'event',controls=('distance_HAR_IV',)))
    sec=read(OUT/'secondary/controls.csv.gz');struct=read(OUT/'secondary/structural-controls.csv.gz');additional=read(OUT/'secondary/ADX-structure-scores.csv.gz');s=pd.concat([sec,struct,additional],ignore_index=True);summary=s.groupby(['target','model','day'])[fields].mean().groupby(['target','model']).mean().reset_index();write('evidence/secondary-control-summary.csv',summary)
    complete=read(OUT/'evidence/complete-model-comparison.csv');new=additional.groupby(['target','clock','horizon','model']).agg(n_dates=('day','nunique'),brier=('brier','mean'),accuracy=('correct','mean'),qlike=('qlike','mean'),crps=('crps','mean'),mae=('mean_ae','mean'),cover80=('cover80','mean'),cover90=('cover90','mean'),width90=('width90','mean'),logloss=('logloss','mean')).reset_index();write('evidence/complete-model-comparison.csv',pd.concat([complete[~complete.model.isin(additional.model.unique())],new],ignore_index=True))
    mag=[]
    for (kind,model),q in p[p.target.eq('return')].groupby(['target','model']):
      for t in [25,50,75]:
        vv=q.groupby('day')[f'magnitude{t}_brier'].mean();mag.append(dict(model=model,threshold=t/10000,n_dates=len(vv),brier=vv.mean()))
    write('evidence/return-law-magnitude.csv',pd.DataFrame(mag));sh=read(OUT/'decomposition/Shapley.csv');s=[]
    for component,q in sh.groupby('component'):
      v=q.Brier_skill_contribution.to_numpy();lo,hi=blocks(v,21);s.append(dict(component=component,Brier_contribution=v.mean(),accuracy_contribution=q.accuracy_contribution.mean(),low21=lo,high21=hi))
    write('decomposition/component-summary.csv',pd.DataFrame(s))
    dr=read(OUT/'secondary/daily-risk.csv');ds=dr.groupby('model')[['qlike','protected_HAR_qlike','crps','cover80','cover90']].mean().reset_index();write('evidence/daily-risk-summary.csv',ds)
    # Quantitative support and reproducible count of all retained primary laws.
    counts=[]
    for pth in sorted((OUT/'laws/actual').glob('*.json')):
      r=json.loads(pth.read_text());counts.append(dict(file=pth.relative_to(OUT).as_posix(),target=r['target'],model=r['model'],laws=sum(len(q['case_ids']) for q in r['records']),atoms_per_law=160))
    write('evidence/primary-law-inventory.csv',pd.DataFrame(counts));save('evidence/population.json',dict(sessions=d.day.nunique(),development_dates=d.loc[d.day.le(DEV_END),'day'].nunique(),confirmation_dates=d.loc[d.day.gt(DEV_END),'day'].nunique(),clock_rows=len(f),features=len(f.columns),intervals=len(d),primary_eligible_cases=int(primary(d).sum()),primary_confirmation_cases=len(ids),primary_confirmation_dates=d.loc[d.case.isin(ids),'day'].nunique(),original_daily_confirmation=217,new_primary_cells=416,new_daily_candidate=1,actual_primary_and_control_law_rows=len(raw),simple_law_rows=len(simple),explicit_recipe_laws=sum(q['laws'] for q in counts),implicit_HAR_parent_fallback_rows=len(raw)-sum(q['laws'] for q in counts),actual_recipe_atoms=sum(q['laws']*160 for q in counts),joint_laws=10368,joint_scenario_atoms=1327104,secondary_classifier_rows=len(behavior),secondary_strike_rows=len(strike),no_prospective_holdout=True))
    print('All report tables built from stored scores',flush=True)
if __name__=='__main__':run()
