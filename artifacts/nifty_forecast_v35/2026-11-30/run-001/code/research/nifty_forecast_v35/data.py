from .common import *
from research.nifty_forecast_v34.paths import rv5

def book():
    q=np.load(prior(26)/'database/intraday-minute-quotes.npz');s=read(V34/'database/minute-support.csv').set_index('day');out={}
    for day,r in s.iterrows():
      ids=np.flatnonzero((q['days']==day)&q['eligible']&~q['conflicting']);a=np.full((int(r.expected_minutes),4),np.nan);pos=((q['start_utc_ns'][ids]-int(r.start_ns))//60_000_000_000).astype(int);ok=(pos>=0)&(pos<len(a));a[pos[ok]]=q['ohlc'][ids[ok]];out[day]=dict(start=int(r.start_ns),end=int(r.end_ns),ohlc=a,P=np.r_[a[0,0],a[:,3]],special=bool(r.special))
    return out

def build():
    from research.nifty_forecast_v34.fit import frame as original
    assert not (OUT/'database/additions.csv.gz').exists();d=original();f=read(V34/'database/features.csv.gz');b=book();hf=read(prior(27)/'database/daily-realized-measures.csv').set_index('day');lagged=hf[['rs_pos_5m','rs_neg_5m','jump_5m','overnight_sq','parkinson','rv_5m_ss']].shift();features=[]
    for r in f[['day','clock','decision_ns','elapsed','mark','price_atr']].itertuples(index=False):
      o=b[r.day]['ohlc'];k=int(r.elapsed);P=b[r.day]['P'];v=np.diff(np.log(P[:k+1]));recent=o[max(0,k-30):k];lp=np.log(P[max(0,k-30):k+1]);vals=dict(day=r.day,clock=r.clock,decision_ns=r.decision_ns)
      for n in [15,60]:
        q=v[-n:];vals[f'rate{n}']=np.mean(q*q) if np.isfinite(q).all() and len(q)>=5 else np.nan
      vals['vol_ratio']=np.log(max(vals['rate15'],1e-12)/max(vals['rate60'],1e-12));last=lp[-20:];vals['bb_width']=4*np.std(last) if len(last)>=10 and np.isfinite(last).all() else np.nan;vals['donchian_width']=np.log(np.nanmax(recent[-20:,1])/np.nanmin(recent[-20:,2])) if len(recent)>=10 and np.isfinite(recent[-20:]).all() else np.nan;vals['dwell_band']=np.mean(abs(lp-np.log(r.mark))<=.25*r.price_atr) if len(lp)>=15 and np.isfinite(lp).all() and np.isfinite(r.price_atr) else np.nan;vals['dist_extrema']=min(np.log(r.mark/np.nanmin(recent[:,2])),np.log(np.nanmax(recent[:,1])/r.mark))/r.price_atr if len(recent) and np.isfinite(recent).all() and r.price_atr>0 else np.nan;vals['opening_range_ratio']=np.log(o[:15,1].max()/o[:15,2].min())/r.price_atr if k>=15 and np.isfinite(o[:15]).all() and r.price_atr>0 else np.nan
      vals['prefix_positive_rate']=np.mean(np.maximum(v,0)**2) if np.isfinite(v).all() else np.nan;vals['prefix_negative_rate']=np.mean(np.minimum(v,0)**2) if np.isfinite(v).all() else np.nan;qv=v@v;bv=np.pi/2*np.sum(abs(v[1:])*abs(v[:-1]));vals['prefix_jump_proxy']=max(qv-bv,0)/max(qv,1e-12) if np.isfinite(v).all() else np.nan
      for c in lagged:vals['lag_'+c]=lagged.loc[r.day,c]
      features.append(vals)
    x=pd.DataFrame(features).sort_values(['clock','day']).reset_index(drop=True)
    for n in [15,60]:x[f'compression{n}']=x.groupby('clock')[f'rate{n}'].transform(lambda a:np.log(a.clip(lower=1e-12)/a.shift().rolling(21,min_periods=10).median().clip(lower=1e-12)))
    write('database/clock-additions.csv.gz',x);cols=['day','clock']+[c for c in x if c not in d];d=d.merge(x[cols],on=['day','clock'],validate='many_to_one').sort_values('case').reset_index(drop=True);keys=cells(d);med=np.full(len(d),np.nan)
    for key,ids in d.groupby(keys).groups.items():med[np.array(ids)]=d.range.iloc[np.array(ids)].shift().rolling(21,min_periods=10).median()
    additions=[];band=[];first=[]
    for r in d[['case','day','clock','horizon','duration','target_start_ns','start_price_label','fixed_log','high_log','low_log','range','drawdown','upward']].itertuples(index=False):
      a=b[r.day];start=int((r.target_start_ns-a['start'])//60_000_000_000);H=int(r.duration);end=start+H;P=a['P'][start:end+1];v=np.diff(np.log(P));ohlc=a['ohlc'][start:end];close=np.log(P/P[0]);runninghigh=np.maximum.accumulate(np.r_[P[0],ohlc[:,1]]);upper=float(np.max(np.log(runninghigh[1:]/ohlc[:,2])));lower=max(float(np.max(np.maximum.accumulate(close)-close)),float(np.max(np.log(runninghigh[:-1]/ohlc[:,2]))))
      row=dict(case=r.case,median_range21=med[r.case],expansion=float(r.range>1.5*med[r.case]) if np.isfinite(med[r.case]) else np.nan,contraction=float(r.range<.75*med[r.case]) if np.isfinite(med[r.case]) else np.nan,arithmetic_range=np.expm1(r.range),absolute_return=abs(np.expm1(r.fixed_log)),true_upward=np.expm1(max(r.high_log,0)),future_high_rel=np.expm1(r.high_log),future_low_rel=np.expm1(r.low_log),drawdown_arithmetic=-np.expm1(-r.drawdown),OHLC_dd_lower_log=lower,OHLC_dd_upper_log=upper,rv5_offset=float(rv5(np.log(P/P[0])[None,:])[0]))
      z=[];edges=[0,5,15,30,60,120,H]
      for k in range(6):
        lo=min(edges[k],H);hi=min(edges[k+1],H);hi=max(lo,hi);q=v[lo:hi];z.append(float(q@q));row[f'band_minutes{k}']=hi-lo
      band.append(z)
      for t in [.0025,.005,.0075]:
        up=ohlc[:,1]/P[0]-1>=t;down=ohlc[:,2]/P[0]-1<=-t;anyhit=up|down;j=int(anyhit.argmax()) if anyhit.any() else H;first.append(dict(case=r.case,day=r.day,clock=r.clock,horizon=r.horizon,threshold=t,time_minute=j+1,censored=j==H,simultaneous_sides=bool(up[j] and down[j]) if j<H else False))
      for c in COMP+['prefix_positive_rate','prefix_negative_rate','prefix_jump_proxy']+[k for k in x if k.startswith('lag_')]:row[c]=d[c].iloc[r.case]
      additions.append(row)
    add=pd.DataFrame(additions).replace([np.inf,-np.inf],np.nan);write('database/additions.csv.gz',add);write('database/first-passage.csv.gz',pd.DataFrame(first));np.savez_compressed(target('database/bands.npz'),qv=np.array(band),case_ids=d.case.to_numpy());save('database/definitions.json',dict(T1='abs(expm1(fixed_log)); strict issue-minuteclose to endpoint',T2='Cash future minute QV1; RV5 offset separate; no closingreconciliation/knownprefix credit',T3='expm1(high_log-low_log); inherited V34 log-range separately retained',T4='1-exp(-V34closegridlogDD); OHLC envelopes lower/upper distinguish unknown withinbar order',T5='expm1(max(high_log,0)); V34upward is trough-to-peak logrunup and retained as another statistic',T6='Inherited V34logrange>1.5prior21median,minimum10',T7='Inherited V34logrange<.75prior21median,minimum10',T8='absreturn>=.25/.50/.75percent; arithrange>=.5/1/1.5percent',T9='fixed_log>0; no direction credit from range',bands='Nonoverlapping 0-5,5-15,15-30,30-60,60-120,120-end; truncate atH, inactivebands0; sumexactQV1',firstpassage='CashOHLC future minute of first ±threshold touch; no withinminute side ordering, simultaneousflags; no hit rightcensored H+1',features='Rawknownprefix toissue-1minute only; comp15/60 dividedby shifted21sameclock medianrate; guarded V34features remain frozen'))
    print('V35 additions and target definitions built',len(add),flush=True)

if __name__=='__main__':build()
