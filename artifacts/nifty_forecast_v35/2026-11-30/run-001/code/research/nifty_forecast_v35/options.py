"""Corrected EOD-chain barrier increments and explicitly assumed IV clock conversions."""
from .engine import *
from research.nifty_forecast_v34.secondary import logistic

def run():
    d=load();z=np.load(OUT/'laws/HAR-atoms.npz');don=np.maximum(z['donors'],0);s=z['scale'];hi=d.high_log.to_numpy()[don]*s[:,None];lo=d.low_log.to_numpy()[don]*s[:,None];lag=d.lag_log.to_numpy()[don]*s[:,None];events=read(V34/'secondary/intraday-strike-events.csv.gz');extra=[c for c in d if c not in events];a=events.merge(d[['case']+extra],on='case',validate='many_to_one');case=a.case.to_numpy(int);level=np.log(a.level/a.mark);p=np.empty(len(a))
    for sign in [1,-1]:
      m=a.side.eq(sign).to_numpy();p[m]=((lag[case[m]]+(hi[case[m]] if sign==1 else lo[case[m]]))*sign>=level[m].to_numpy()[:,None]*sign).mean(axis=1)
    a['HAR_touch']=p;a['distance_square']=a.distance**2;a['IV_HAR_ratio']=a.iv_prev/np.sqrt(np.exp(a.log_har));out=[];states=[]
    base=['HAR_touch','side','distance','distance_square','distance_risk','round_distance','live_dte','iv_prev','IV_HAR_ratio','time_fraction','log_duration','gap','prefix_return'];addition=FO
    for kind,g in a.groupby('kind'):
      g=g[g.parent_valid].sort_values(['day','case','side']).reset_index(drop=True);days=sorted(g.day.unique());ids=g.i.to_numpy()
      for month in sorted(set(day[:7] for day in days)):
        if month<='2025-12':continue
        start=min(day for day in days if day[:7]==month);past=[day for day in days if day<start][-252:];ii=np.flatnonzero(g.day.isin(past));jj=np.flatnonzero(g.day.str[:7].eq(month));
        if len(np.unique(ids[ii]))<40:continue
        for name,cs in [('HAR_distance_IV',base),('HAR_distance_IV_OI',base+addition)]:
          X=g[cs].to_numpy(float);pr,st=logistic(X[ii],g.touch.iloc[ii].to_numpy()[:,None],ids[ii],X[jj]);pc=np.clip(pr[:,0],1e-6,1-1e-6);q=g.iloc[jj][['case','day','clock','horizon','kind','side','source_day','expiry','touch','HAR_touch']].copy();q['model']=name;q['probability']=pc;q['brier']=(pc-q.touch)**2;q['logloss']=-(q.touch*np.log(pc)+(1-q.touch)*np.log1p(-pc));out.append(q);states.append(dict(month=month,kind=kind,model=name,columns=cs,training_rows_ids=ii,**st))
        q=g.iloc[jj][['case','day','clock','horizon','kind','side','source_day','expiry','touch','HAR_touch']].copy();q['model']='HAR_empirical_touch';q['probability']=q.HAR_touch;q['brier']=(q.probability-q.touch)**2;pc=np.clip(q.probability,1e-6,1-1e-6);q['logloss']=-(q.touch*np.log(pc)+(1-q.touch)*np.log1p(-pc));out.append(q)
    write('scores/barrier-increments.csv.gz',pd.concat(out,ignore_index=True));write('database/barrier-features.csv.gz',a);save('models/barrier-fits.json',states)
    ids=np.flatnonzero(primary(d)&d.day.gt(DEV_END)&d.parent_valid&d.iv_prev.notna());records=[];absbank=z['absolute'];variance=z['variance'];rl=z['logrange'];
    for clockname,denominator in [('trading_time_252x375',252*375),('calendar_time_365x1440',365*1440)]:
      sigma=d.iv_prev.iloc[ids].to_numpy()*np.sqrt(d.duration.iloc[ids].to_numpy()/denominator);physicalsd=np.sqrt(variance[ids].mean(axis=1));Eabs=absbank[ids].mean(axis=1);Erange=np.expm1(rl[ids]).mean(axis=1);pr=(absbank[ids]>=sigma[:,None]).mean(axis=1);actual=d.absolute_return.iloc[ids].to_numpy()>=sigma
      for j,i in enumerate(ids):records.append(dict(case=i,day=d.day.iloc[i],clock=d.clock.iloc[i],horizon=int(d.horizon.iloc[i]),IV_clock_assumption=clockname,prior_EOD_annual_decimal_IV=d.iv_prev.iloc[i],implied_sd=sigma[j],physical_QV_sd=physicalsd[j],physical_E_abs=Eabs[j],physical_E_range=Erange[j],Gaussian_implied_E_abs=sigma[j]*np.sqrt(2/np.pi),Brownian_implied_E_range=sigma[j]*np.sqrt(8/np.pi),physical_to_implied_variance=(physicalsd[j]/sigma[j])**2,prob_exceed_implied_sd=pr[j],actual_exceed=float(actual[j]),brier=(pr[j]-actual[j])**2))
    write('scores/option-movement-diagnostics.csv.gz',pd.DataFrame(records));save('secondary/options-receipt.json',dict(utc=now(),annual_IV_units='Prior-EOD annual decimal, e.g.0.13means13percent, inherited source contract. Not a fresh current chain.',clock_conversions='Two explicitly assumed square-root time conversions; neither is an observed intraday option premium/straddle. Gaussian Eabs and Brownian Erange are model assumptions, not interchangeable risks.',barrier='Same future-touch target, outward genuine priorEOD NEXT LIVE strikes, actual random chain strikes and round levels; currentHAR-derived touch distribution added before OI. No intraday chains, Greeks, signedflow, bidask or dealerpositions.',scope='Secondary only; no selection-adjusted primary rank, trade or profitability conclusion.'))
    print('HAR-derived barrier and physical-versus-implied diagnostics complete',flush=True)
if __name__=='__main__':run()
