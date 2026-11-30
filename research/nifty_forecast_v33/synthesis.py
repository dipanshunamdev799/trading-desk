"""Secondary summaries, final primary decision and source custody."""
from .evaluate import *

def secondary():
    files=[('secondary/remaining-and-nextsession.csv.gz',['clock','target','model']),('secondary/ablations-and-placebos.csv.gz',['target','model']),('secondary/options-increment.csv.gz',['target','model']),('secondary/broad-source-models.csv.gz',['target','model']),('secondary/domestic-single-scores.csv.gz',['target','model']),('secondary/gift7-behavior.csv',['target','model'])]
    for path,groups in files:
      t=read(OUT/path);a,b=summarize(t,groups);write('evaluation/'+Path(path).name.replace('.csv.gz','').replace('.csv','')+'-summary.csv',a)
    # Matched increments for secondary heads; no postselection claims or unregistered promotions.
    rows=[]
    parents={'remaining-and-nextsession':'control','ablations-and-placebos':'selected','options-increment':'price_IV_distance','broad-source-models':'control','domestic-single-scores':None,'gift7-behavior':'control'}
    for path,groups in files:
      t=read(OUT/path);label=Path(path).name.replace('.csv.gz','').replace('.csv','');parent=parents[label]
      if parent is None:continue
      for group,q in t.groupby([k for k in groups if k!='model']):
        if not isinstance(group,tuple):group=(group,)
        b=q[q.model.eq(parent)].set_index('day')
        for model,a in q.groupby('model'):
          if model==parent:continue
          a=a.set_index('day');ix=a.index.intersection(b.index)
          if not len(ix):continue
          aa=a.loc[ix];bb=b.loc[ix];metric='primary_loss' if 'primary_loss' in t else 'brier';d=bb[metric]-aa[metric];r=dict(study=label,**dict(zip([k for k in groups if k!='model'],group)),model=model,parent=parent,n=len(ix),gain=d.mean(),metric=metric,crps_gain=(bb.crps-aa.crps).mean() if 'crps' in t else np.nan)
          for k in [21,42]:r[f'lower{k}'],r[f'upper{k}']=block(d,k)
          rows.append(r)
    write('evaluation/secondary-matched.csv',pd.DataFrame(rows));s=read(OUT/'secondary/strike-controls-scores.csv');write('evaluation/strike-event-summary.csv',s.groupby(['kind','model']).agg(n=('brier','size'),brier=('brier','mean'),mean_distance=('logdistance','mean'),event_rate=('actual','mean')).reset_index())
    # Price/OI classifications use completed prior EOD and are descriptions, not identities or orderflow.
    x,y=data('0855');state=np.where(x.price_r1>=0,'price_up','price_down');oi=np.where(x.ordinary_oi_change>=0,'OI_up','OI_down');q=pd.DataFrame(dict(day=x.day,state=[a+'_'+b for a,b in zip(state,oi)],gap=np.expm1(y.gap),daily=np.expm1(y.daily),regular=np.expm1(y.regular),oi_available=x.ordinary_oi_change.notna()));q=q[q.day.gt(DEV_END)&q.oi_available];write('evaluation/futures-quadrants.csv',q.groupby('state').agg(n=('daily','size'),mean_daily=('daily','mean'),daily_up=('daily',lambda a:(a>0).mean()),regular_up=('regular',lambda a:(a>0).mean())).reset_index())
    print('Secondary summaries and exact matched contrasts completed',flush=True)

def decisions():
    a=read(OUT/'evaluation/paired-comparisons.csv');ranks=read(OUT/'nulls/selection-ranks.csv');rows=[]
    for (clock,key,model),g in a.groupby(['clock','target','model']):
      control=g[g.parent.eq('control')].iloc[0];p=ranks[(ranks.clock==clock)&(ranks.target==key)&(ranks.model==model)].iloc[0];strong=bool(g.basic_pass.all());base=bool(control.basic_pass);risk=key.startswith('log') or key=='suffix_logrv';proper=True
      if risk:
        # Primary risk point screens cannot qualify without proper-law CRPS on the same matched source/target.
        strong_crps=(g.crps_gain>0).all() # proper-score confirmation against EVERY eligible matched parent
        proper=bool(strong_crps and control.crps_gain>0)
      ok=strong and base and p.family_max_p<=.05 and proper
      status='Strong retrospective evidence' if ok else ('Promising retrospective evidence' if base and control.gain>=control.threshold and p.family_max_p<=.10 else ('Small uncertain improvement' if control.gain>0 else 'Failed hypothesis'))
      rows.append(dict(clock=clock,target=key,model=model,gain_vs_control=control.gain,practical_threshold=control.threshold,later_gain=control.later_gain,lower21=control.lower21,lower42=control.lower42,paired_parent_count=len(g),beat_every_eligible_parent_with_basic_gates=strong,proper_law_confirmation=proper,family_max_p=p.family_max_p,status=status,qualifies=ok))
    out=pd.DataFrame(rows);write('evaluation/candidate-gates.csv',out);save('candidate.json',dict(utc=now(),qualification='CANDIDATE_FOR_SEPARATE_PROSPECTIVE_PROTOCOL' if out.qualifies.any() else 'NO_CANDIDATE_QUALIFIES',qualified=out[out.qualifies].to_dict('records'),primary_cells=len(out),qualified_cells=int(out.qualifies.sum()),conditions='All strong baseline comparisons; practical,later,21/42block,quarterstability,calibration,width,fullregisteredselectionnull and properrisklaw checks. Historical only; no newprospectivedata, operationalforecast or promotion.',weekly_monthly='All protected references retained. V32 calibration corrections remain unqualified.',no_new_operations=True))
    print('Final primary gate decision',int(out.qualifies.sum()),'of',len(out),flush=True)

def custody():
    inv=read(OUT/'audit/predecessor-before.csv');legacy=read(OUT/'audit/legacy-V1-V2-before.csv');rows=[]
    for r in pd.concat([inv[['path','sha256','bytes']],legacy],ignore_index=True).itertuples():
      p=ROOT/r.path;rows.append(dict(path=r.path,exists=p.is_file(),unchanged=p.is_file() and sha(p)==r.sha256))
    f=pd.DataFrame(rows);write('audit/predecessor-after.csv',f);assert f.unchanged.all()
    sources=[prior(25)/'database/daily-observations.csv',prior(26)/'database/intraday-minute-quotes.npz',prior(27)/'database/daily-realized-measures.csv',prior(16)/'sources/normalized/gift-bars.csv.gz',prior(11)/'official-index-closes.csv',prior(12)/'sources/nifty-udiff.csv.gz',prior(19)/'positioning-daily-features.csv.gz',prior(19)/'nifty-futures.csv.gz',prior(20)/'asof-features.csv.gz',prior(18)/'event-aggregate-features.csv.gz',prior(17)/'intraday-feature-panel.csv.gz',prior(22)/'international-daily-book.csv.gz',ROOT/'artifacts/nifty_forecast_v28/2026-11-26/run-001/database/cross-asset-daily.csv',prior(25)/'database/dated-constituent-contribution-proxies.csv.gz']
    write('source-lineage.csv',pd.DataFrame([dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p),mode='Read-only authentic frozen predecessor; source-vintage limitations retained') for p in sources]))
    post=read(prior(28)/'database/post-freeze-inventory.csv');write('database/post-freeze-inventory.csv',post)
    save('audit/custody.json',dict(utc=now(),predecessors_checked=len(f),unchanged=int(f.unchanged.sum()),credential_reads=0,network_acquisitions=0,orders=0,trades=0,new_operational_forecasts=0,scheduler_modifications=0,note='Frozen predecessor custody only. Existing scheduled processes may independently update their own runtime; V33 does not execute or modify them.'))
    print('Predecessor custody',len(f),'unchanged',flush=True)
if __name__=='__main__':
    import sys;dict(secondary=secondary,decisions=decisions,custody=custody)[sys.argv[1]]()

