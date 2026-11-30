"""Source-level technical poison and data/support sensitivity diagnostics."""
from .database import technical
from .evaluate import *

def main():
    m=read(prior(25)/'database/daily-observations.csv',index_col=0);hf=read(prior(27)/'database/daily-realized-measures.csv',index_col=0);f=technical(m,hf);checks=[]
    for i in [80,180,260,360,450]:
      mm=m.copy();hh=hf.copy()
      for c in ['open','high','low','close']:mm.loc[mm.index[i]:,c]*=1000
      hh.loc[hh.index[i]:,'rv_5m_ss']*=1e6;ff=technical(mm,hh);delta=np.abs(f.iloc[i-1].to_numpy()-ff.iloc[i-1].to_numpy());err=float(np.nanmax(delta));assert err==0;checks.append(dict(i=i,forecast_day=m.index[i],last_eligible_price_day=m.index[i-1],raw_future_OHLC_HF_poison_error=err))
    write('audit/raw-technical-source-poison.csv',pd.DataFrame(checks));p=read(OUT/'database/panel.csv.gz');core=read(OUT/'models/core-scores.csv.gz');c=core[core.day.gt(DEV_END)];q=c.merge(p[['day','clock','regular_grid']],on=['day','clock']);strict,_=summarize(q[q.regular_grid],['clock','target','model']);write('evaluation/strict-minute-sensitivity.csv',strict)
    # Same test populations, not statements of independence or reuse of monthly origins.
    protected=read(prior(23)/'v23-return-cases.csv.gz');rows=[]
    for h in [5,21]:
      old=set(protected[(protected.horizon==h)&protected.clock.eq('preauction_0855')&protected.model.eq('protected_direction')].day)
      for label,s in [('all_daily',core[core.clock.eq('0855')&core.target.eq('daily')&core.model.eq('control')]),('2026_daily',c[c.clock.eq('0855')&c.target.eq('daily')&c.model.eq('control')])]:
        new=set(s.day);rows.append(dict(old_horizon=h,old_origins=len(old),daily_sample=label,daily_origins=len(new),overlap=len(old&new),only_old=len(old-new),only_daily=len(new-old)))
    write('database/daily-vs-protected-populations.csv',pd.DataFrame(rows))
    # Broad calendar roll guard is a sensitivity, not a dated contract reconstruction.
    old=read(prior(17)/'gift-decision-clock.csv');old=old[old.clock.eq('08:55')][['day','final7_first2_roll']].drop_duplicates('day');a=read(OUT/'models/groups-scores.csv.gz');a=a[a.day.gt(DEV_END)].merge(old,on='day',how='inner');a=a[a.final7_first2_roll.eq(0)];o,_=summarize(a,['target','model']);write('evaluation/GIFT-calendar-roll-sensitivity.csv',o)
    events=read(OUT/'secondary/strike-controls-scores.csv');rows=[]
    for kind,g in events.groupby('kind'):
      a=g[g.model.eq('distance_IV_OI')];b=g[g.model.eq('distance_IV')];q=a.merge(b,on=['day','kind','side'],suffixes=('_a','_b'));q['gain']=q.brier_b-q.brier_a;d=q.groupby('day').gain.mean();row=dict(kind=kind,matched_events=len(q),matched_dates=len(d),gain=d.mean(),ESS=ess(d))
      for k in [5,10,21,42]:row[f'lower{k}'],row[f'upper{k}']=block(d,k)
      rows.append(row)
    write('evaluation/strike-event-paired.csv',pd.DataFrame(rows));print('Raw source poison and support sensitivities passed',flush=True)
if __name__=='__main__':main()
