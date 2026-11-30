"""Future intraday touches of authentic prior-EOD next-live strikes and matched level controls."""
from .secondary import *

def run():
    d=frame();d=d[primary(d)].copy();allcases=read(OUT/'database/cases.csv.gz');PH=np.load(OUT/'models/actual-HAR-mean.npz')['logmean'];daily=read(prior(25)/'database/daily-observations.csv',index_col=0);previous={daily.index[i]:daily.index[i-1] for i in range(1,len(daily))};raw=read(V33/'database/strike-nextlive-controls.csv');chains={(day,side):q.iloc[-1] for (day,side),q in raw.groupby(['source_day','side'])};rows=[]
    for r in d[['case','day','clock','horizon','duration','mark','lag_log','high_log','low_log']].itertuples(index=False):
      source=previous.get(r.day)
      for side,sgn in [('CE',1),('PE',-1)]:
        q=chains.get((source,side))
        if q is None or q.expiry<r.day:continue
        for kind,col in [('OI_peak','peak'),('chain_random','random_strike'),('round_number','round_level')]:
          level=float(q[col]);distance=sgn*np.log(level/r.mark)
          if not np.isfinite(distance) or distance<=0:continue
          actual=float(r.lag_log+r.high_log>=np.log(level/r.mark)) if sgn==1 else float(r.lag_log+r.low_log<=np.log(level/r.mark));rows.append(dict(case=r.case,day=r.day,clock=r.clock,horizon=r.horizon,kind=kind,side=sgn,level=level,source_day=source,expiry=q.expiry,distance=distance,distance_risk=distance/np.sqrt(np.exp(PH[r.case])*r.duration/375) if np.isfinite(PH[r.case]) else np.nan,round_distance=abs(level/100-round(level/100)),touch=actual))
    events=pd.DataFrame(rows);fs=[c for c in d if c not in events];a=events.merge(d[['case']+fs],on='case',validate='many_to_one');base=['side','distance','distance_risk','round_distance','live_dte','iv_prev','price_atr','time_fraction','log_duration','log_prefix_rate','gap','prefix_return','ret15','hf_logrv','hf_logrv5'];extra=['live_oi_pc','live_vol_pc','live_call_hhi','live_put_hhi','live_call_near_share','live_put_near_share','live_call_vol_oi','live_put_vol_oi'];out=[];states=[]
    for kind,aa in a.groupby('kind'):
      aa=aa.sort_values(['day','case','side']).reset_index(drop=True);days=sorted(aa.day.unique());dateid=np.array([days.index(k) for k in aa.day]);variants={'distance_HAR_IV':base,'plus_correct_OI':base+extra}
      for month in sorted(set(day[:7] for day in days)):
        if month<='2025-12':continue
        start=min(day for day in days if day[:7]==month);past=[s for s in days if s<start][-252:];ii=np.flatnonzero(aa.day.isin(past));jj=np.flatnonzero(aa.day.str[:7].eq(month))
        if len(np.unique(dateid[ii]))<40:continue
        for model,cols in variants.items():
          X=aa[cols].to_numpy(float);Y=aa.touch.to_numpy()[:,None];p,st=logistic(X[ii],Y[ii],dateid[ii],X[jj]);pr=p[:,0];f=aa.iloc[jj][['case','day','clock','horizon','kind','side','distance','source_day','expiry']].copy();f['model']=model;f['probability']=pr;f['actual']=Y[jj,0];f['brier']=(pr-Y[jj,0])**2;f['logloss']=-(Y[jj,0]*np.log(pr)+(1-Y[jj,0])*np.log1p(-pr));out.append(f);states.append(dict(month=month,kind=kind,model=model,columns=cols,training_event_rows=ii,training_dates=len(np.unique(dateid[ii])),**st))
    write('secondary/intraday-strike-events.csv.gz',events);write('secondary/intraday-strike-scores.csv.gz',pd.concat(out,ignore_index=True));save('secondary/intraday-strike-fits.json',states);save('secondary/intraday-strike-receipt.json',dict(prior_EOD_only=True,intraday_chain_or_flow=False,random_strikes='Actual archived next-live chain strikes, selected by the sealed V33 source recipe, never simulated price levels',target='Future issue-to-end touch, including uncertainty in the one-minute unreported bridge from mark to issue. Outward from bufferedmark. Retests allowed; not represented as never-before-hit survival.',model='Fixed date-weighted penalty85logistic, monthly past252dates; exploratory, cannot inherit primary significance ranks.'))
    print('Correct next-live intraday strike barrier controls completed',flush=True)
if __name__=='__main__':run()
