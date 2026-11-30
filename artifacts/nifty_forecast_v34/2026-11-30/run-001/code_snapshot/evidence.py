"""Paired date inference, selection maximums and conservative final classification."""
from .scoring import *

def blocks(v,L,seed=0,B=1000):
    v=np.asarray(v,float);v=v[np.isfinite(v)];n=len(v);rng=np.random.default_rng(SEED+seed+L);starts=rng.integers(0,n,size=(B,int(np.ceil(n/L))));ix=((starts[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n];b=v[ix].mean(axis=1);return np.quantile(b,[.025,.975])
def effective(v):
    v=np.asarray(v,float);v=v-v.mean();den=v@v
    if den<1e-20:return float(len(v))
    ac=[]
    for k in range(1,min(22,len(v)//3)):
      a=float(v[:-k]@v[k:]/den)
      if a<=0:break
      ac.append(a)
    return float(len(v)/(1+2*sum(ac)))
def dateavg(a):return a.groupby('day',sort=True).mean(numeric_only=True)

def nulls():
    assert (OUT/'nulls/family-allocation-registration.json').exists()
    d=frame();mask=primary(d).to_numpy();actual=np.load(OUT/'models/actual-losses.npz');records=[];check=[];worldids=[]
    for p in sorted((OUT/'models').glob('worlds-*-losses.npz')):
      z=np.load(p);ids=z['case_ids'];dd=d.iloc[ids];worldids.extend(z['worlds'].tolist())
      for kind in ['return','risk']:
        for c in PRIMARY_CLOCKS:
          for h in PRIMARY_H:
            sel=dd.clock.eq(c)&dd.horizon.eq(h);dev=sel&dd.day.le(DEV_END);conf=sel&dd.day.gt(DEV_END);scale=np.nanmean(z[kind+'_'+('control' if kind=='return' else 'HAR')][dev],axis=0);threshold=np.maximum(.0025,.01*scale) if kind=='return' else np.maximum(.01,.02*scale)
            for model in list(GROUPS)+['combination']:
              base=z[kind+'_control'][conf];values=z[kind+'_'+model][conf];gain=np.nanmean(base-values,axis=0)
              for w,world in enumerate(z['worlds']):records.append(dict(world=int(world),target=kind,clock=c,horizon=h,model=model,gain=gain[w],threshold=threshold[w],statistic=gain[w]/threshold[w]))
        if 0 in z['worlds']:
          w=int(np.flatnonzero(z['worlds']==0)[0])
          for k in z.files:
            if k.startswith(kind+'_'):
              err=np.nanmax(abs(z[k][:,w]-actual[k][ids,0]));check.append(dict(model=k,world0_max_loss_error=err));assert err<1e-10,(k,err)
    assert sorted(worldids)==list(range(100)),worldids
    g=pd.DataFrame(records);write('nulls/intraday-world-gains.csv.gz',g);maximum=g.groupby('world').statistic.max();write('nulls/intraday-maximum.csv',maximum.reset_index());write('audit/null-world0-rebuild.csv',pd.DataFrame(check));out=[]
    for r in g[g.world.eq(0)].itertuples():
      raw=(1+int((maximum.loc[maximum.index!=0]>=r.statistic).sum()))/100;out.append(dict(target=r.target,clock=r.clock,horizon=r.horizon,model=r.model,null_statistic=r.statistic,within_family_max_p=raw,adjusted_p=min(1,2*raw)))
    write('nulls/intraday-pvalues.csv',pd.DataFrame(out));daily=read(OUT/'nulls/daily-components.csv.gz');dg=daily.groupby('world').gain.mean();p=(1+int((dg.loc[dg.index!=0]>=dg.loc[0]).sum()))/100;save('nulls/summary.json',dict(worlds=99,intraday_cells=416,minimum_rank_p=.01,minimum_union_bound_p=.02,world0_max_loss_error=max(q['world0_max_loss_error'] for q in check),daily_gain=float(dg.loc[0]),daily_within_family_p=p,daily_adjusted_p=min(1,2*p),null_scope='Conditional outcome-world inference; inherited raw sources, availability transformations and protected parents fixed. Nested penalties, risk lag states, prequential residual parents, source screening and combinations refitted.',allocation='Conservative two-family union bound registered before any p-values. Secondary fits cannot inherit these ranks.'))
    print('99 null worlds and all416 primary ranks collected',flush=True)

def paired():
    d=frame();a=read(OUT/'scores/actual.csv.gz');b=read(OUT/'scores/simple.csv.gz');secondary=read(OUT/'secondary/controls.csv.gz');struct=read(OUT/'secondary/structural-controls.csv.gz');extra=read(OUT/'secondary/ADX-structure-scores.csv.gz');all_=pd.concat([a,b,secondary[secondary.target.isin(['return','risk'])],struct,extra],ignore_index=True);all_=all_[all_.day.gt(DEV_END)&~all_.special];pvals=read(OUT/'nulls/intraday-pvalues.csv').set_index(['target','clock','horizon','model']);reg=json.loads((OUT/'candidate-registration.json').read_text());rows=[];periods=[];unc=[];cal=[]
    dev_crps=a[a.model.eq('control')&a.day.le(DEV_END)].groupby(['target','clock','horizon']).crps.mean().to_dict()
    # One proper score per date/cell, same eligible dates for every comparator.
    for kind in ['return','risk']:
      metric='brier' if kind=='return' else 'qlike';aa=all_[all_.target.eq(kind)]
      for (c,h),cell in aa.groupby(['clock','horizon']):
        pivot=cell.pivot(index='day',columns='model',values=metric);cp=cell.pivot(index='day',columns='model',values='crps');ctrl=cell[cell.model.eq('control')].set_index('day');simplemodels=['history','neutral','gap_conditional','momentum','reversal','control'] if kind=='return' else ['HAR','static','TOD','prefix_rate','ATR','IV','control'];eligible=[k for k in simplemodels if k in pivot];common=pivot[eligible].dropna().index
        if len(common)<40:continue
        basemeans=pivot.loc[common,eligible].mean();strong=basemeans.idxmin()
        for model in list(GROUPS)+['combination']:
          if model not in pivot:continue
          specific=[model+'_delay1',model+'_past_random']
          if model=='structure':specific+=['structure_distance_only','structure_random_levels','calendar_week_structure']
          if model=='domestic':specific+=['domestic_raw_contemporary','domestic_previous_daily']
          if model.startswith('memory_'):specific+=['memory_window1','memory_window5','memory_window21']
          if model=='combination':specific += [kind+'_remove_'+g for g in reg['nominated'][kind]]
          available=eligible+[k for k in specific if k in pivot];days=pivot[available+[model]].dropna().index;strong=pivot.loc[days,available].mean().idxmin();q=cell[cell.model.eq(model)].set_index('day').loc[days];base=cell[cell.model.eq(strong)].set_index('day').loc[days];v=pivot.loc[days,strong]-pivot.loc[days,model];parent=pivot.loc[days,'control']-pivot.loc[days,model];th=reg['thresholds'].get(f'{kind}_{c}_{h}',.0025 if kind=='return' else .01);isprimary=(c in PRIMARY_CLOCKS and h in PRIMARY_H);pv=pvals.loc[(kind,c,h,model)] if isprimary else None;lo={}
          for L in [5,10,21,42]:
            bounds=blocks(v,L);lo[L]=bounds[0];unc.append(dict(target=kind,clock=c,horizon=h,model=model,control=strong,L=L,draws=1000,gain=v.mean(),low=bounds[0],high=bounds[1],dates=len(days),ESS=effective(v)))
          late=v.loc[v.index>='2026-07-01'];quarters=v.groupby(pd.to_datetime(v.index).to_period('Q')).mean();positivequarters=float((quarters>0).mean());gaincrps=float((cp.loc[days,strong]-cp.loc[days,model]).mean());ce80=abs(q.cover80.mean()-.8)-abs(base.cover80.mean()-.8);ce90=abs(q.cover90.mean()-.9)-abs(base.cover90.mean()-.9);width=float(q.width90.mean()/base.width90.mean());devcrps=dev_crps.get((kind,c,h),np.nan);crpsth=max(1e-5,.02*devcrps) if kind=='return' else 0.;proper=bool(gaincrps>=crpsth and ce80<=.02 and ce90<=.02 and width<=1.25);practical=bool(v.mean()>=th);strongok=bool(practical and late.mean()>0 and positivequarters>=.6 and proper and lo[21]>0 and lo[42]>0 and pv is not None and pv.adjusted_p<=.05)
          if strongok:classification='Strong retrospective evidence'
          elif practical and late.mean()>0 and positivequarters>=.6 and proper and max(lo[21],lo[42])>0:classification='Promising retrospective evidence'
          elif v.mean()>0 and parent.mean()>0:classification='Small uncertain improvement'
          else:classification='Failed hypothesis'
          if not isprimary and classification in ['Strong retrospective evidence','Promising retrospective evidence']:classification='Small uncertain improvement'
          rows.append(dict(target=kind,clock=c,horizon=h,model=model,n_dates=len(days),ESS=effective(v),primary=isprimary,strongest_control=strong,candidate_loss=float(q[metric].mean()),control_loss=float(base[metric].mean()),gain=float(v.mean()),raw_parent_gain=float(parent.mean()),practical_threshold=th,practical=practical,later_gain=float(late.mean()),positive_quarter_fraction=positivequarters,crps_gain=gaincrps,crps_practical_threshold=crpsth,coverage_error_increase80=ce80,coverage_error_increase90=ce90,width_ratio90=width,calibration_ok=proper,low21=lo[21],low42=lo[42],adjusted_p=float(pv.adjusted_p) if pv is not None else np.nan,classification=classification))
          for period,values in [('all',v),('early',v.loc[v.index<'2026-07-01']),('late',late)]+[(str(k),qq) for k,qq in v.groupby(pd.to_datetime(v.index).to_period('M'))]+[(str(k),qq) for k,qq in v.groupby(pd.to_datetime(v.index).to_period('Q'))]:periods.append(dict(target=kind,clock=c,horizon=h,model=model,control=strong,period=period,n_dates=len(values),gain=values.mean()))
        # Calibration points for all registered models and simple comparators.
        if kind=='return':
          for model,q in cell.groupby('model'):
            for k,qb in q.groupby(pd.cut(q.p_up,np.linspace(0,1,11),include_lowest=True),observed=True):cal.append(dict(target=kind,clock=c,horizon=h,model=model,bin=str(k),n=len(qb),forecast=qb.p_up.mean(),observed=(qb.actual>0).mean()))
    results=pd.DataFrame(rows);write('evidence/primary-and-secondary-cells.csv',results);write('evidence/block-uncertainty.csv',pd.DataFrame(unc));write('evidence/periods.csv.gz',pd.DataFrame(periods));write('evidence/calibration.csv',pd.DataFrame(cal));summary=all_.groupby(['target','clock','horizon','model']).agg(n_dates=('day','nunique'),brier=('brier','mean'),accuracy=('correct','mean'),qlike=('qlike','mean'),crps=('crps','mean'),mae=('mean_ae','mean'),cover80=('cover80','mean'),cover90=('cover90','mean'),width90=('width90','mean'),logloss=('logloss','mean')).reset_index();write('evidence/complete-model-comparison.csv',summary);print('Paired strong-control and block evidence completed',flush=True)

def daily():
    a=read(OUT/'decomposition/scores.csv');p=a.pivot(index='day',columns='model',values='brier');acc=a.pivot(index='day',columns='model',values='correct');out=[]
    for name in p:
      for base in ['A0_neutral','A4_gap_historical_RTH','A5_gap_conditioned_RTH','A6_exact_V33']:
        v=p[base]-p[name];q=dict(model=name,control=base,dates=len(v),gain=v.mean(),accuracy_difference=(acc[name]-acc[base]).mean(),early_gain=v.loc[v.index<'2026-07-01'].mean(),late_gain=v.loc[v.index>='2026-07-01'].mean(),ESS=effective(v))
        for L in [5,10,21,42]:lo,hi=blocks(v,L);q[f'low{L}']=lo;q[f'high{L}']=hi
        out.append(q)
    write('decomposition/paired-evidence.csv',pd.DataFrame(out));summ=[]
    for group,dd in [('all217',a),('observed_GIFT',a[a.observed_GIFT])]:
      for model,qq in dd.groupby('model'):
        row=dict(support=group,model=model,n=len(qq));row.update(qq.select_dtypes(include='number').mean().to_dict());summ.append(row)
    write('decomposition/summary.csv',pd.DataFrame(summ));q=acc[['A4_gap_historical_RTH','A6_exact_V33']];save('decomposition/attribution.json',dict(V33_correct=int(q.A6_exact_V33.sum()),gap_baseline_correct=int(q.A4_gap_historical_RTH.sum()),both_correct=int(((q.A6_exact_V33==1)&(q.A4_gap_historical_RTH==1)).sum()),V33_only_correct=int(((q.A6_exact_V33==1)&(q.A4_gap_historical_RTH==0)).sum()),gap_only_correct=int(((q.A6_exact_V33==0)&(q.A4_gap_historical_RTH==1)).sum()),accuracy_lift_retained=(q.A4_gap_historical_RTH.mean()-.5)/(q.A6_exact_V33.mean()-.5),Brier_skill_retained=(.25-p.A4_gap_historical_RTH.mean())/(.25-p.A6_exact_V33.mean()),interpretation='Descriptive retention relative to a specified neutral and A4 baseline, not a causal fraction of correct predictions attributable to GIFT. Shared correct classifications are not a causal attribution.'))

if __name__=='__main__':
    import sys
    {'nulls':nulls,'paired':paired,'daily':daily}[sys.argv[1]]()
