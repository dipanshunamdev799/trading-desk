"""Authentic frozen prices, completion clocks and compact predetermined feature heads."""
from .common import *

def ns(s):return pd.to_datetime(s,utc=True,errors='coerce').dt.as_unit('ns').astype('int64').to_numpy()
def asof(t,cuts):return np.searchsorted(np.asarray(t,dtype=np.int64),cuts,side='right')-1
def log(x):return np.log(np.maximum(x,1e-12))

def technical(m,hf):
    p=m.close;h=m.high;l=m.low;o=m.open;r=np.log(p).diff();rng=np.log(h/l);tr=pd.concat([h-l,(h-p.shift()).abs(),(l-p.shift()).abs()],axis=1).max(axis=1)
    f=pd.DataFrame(index=m.index)
    for k in [1,2,3,5,7,21]:f[f'price_r{k}']=np.log(p).diff(k)
    f['price_logsig']=np.log(r.rolling(21,min_periods=10).std().clip(lower=.001));f['price_atr']=tr.rolling(14,min_periods=10).mean()/p
    for k in [5,9,10,20,21,50,100,200]:
      for kind,ma in [('sma',p.rolling(k,min_periods=k).mean()),('ema',p.ewm(span=k,adjust=False,min_periods=k).mean())]:
        tag=f'{kind}{k}';f[tag+'_slope']=np.log(ma).diff();f[tag+'_slope5']=np.log(ma).diff(5)/5
        f[tag+'_atr_slope']=ma.diff()/tr.rolling(14,min_periods=10).mean();f[tag+'_vol_slope']=f[tag+'_slope']/np.exp(f.price_logsig)
        f[tag+'_accel']=f[tag+'_slope'].diff();f[tag+'_distance']=np.log(p/ma)
      f[f'sma{k}_lrslope']=np.log(p).rolling(k,min_periods=k).apply(lambda x:np.dot(x-x.mean(),np.arange(k)-(k-1)/2)/np.sum((np.arange(k)-(k-1)/2)**2),raw=True)
    f['cross5_21']=np.log(p.ewm(span=5,adjust=False,min_periods=5).mean()/p.ewm(span=21,adjust=False,min_periods=21).mean())
    f['macd']=(p.ewm(span=12,adjust=False,min_periods=12).mean()-p.ewm(span=26,adjust=False,min_periods=26).mean())/p
    ch=p.diff();up=ch.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();dn=(-ch.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    f['rsi14']=100-100/(1+up/dn.replace(0,np.nan));f['bbpos20']=(p-p.rolling(20).mean())/p.rolling(20).std();f['bbwidth20']=4*p.rolling(20).std()/p
    u=h.diff();d=-l.diff();a=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean();pu=100*u.where((u>d)&(u>0),0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/a;pdn=100*d.where((d>u)&(d>0),0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/a
    f['adx14']=(100*(pu-pdn).abs()/(pu+pdn)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    f['donchian20']=np.log(p/pd.concat([h.rolling(20).max(),l.rolling(20).min()],axis=1).prod(axis=1,min_count=2).pow(.5))
    f['close_location']=(2*p-h-l)/(h-l).replace(0,np.nan);f['upper_wick']=(h-pd.concat([o,p],axis=1).max(axis=1))/p
    f['lower_wick']=(pd.concat([o,p],axis=1).min(axis=1)-l)/p;f['body_range']=(p-o)/(h-l).replace(0,np.nan)
    f['prior_gap']=np.log(o/p.shift());f['prior_rth']=np.log(p/o);f['prior_range']=rng
    f['range_compression']=rng/rng.rolling(21,min_periods=10).median()
    f['support_high']=np.log(p/h.rolling(5).max());f['support_low']=np.log(p/l.rolling(5).min());f['pivot_distance']=np.log(p/((h+l+p)/3))
    signs=np.sign(r).fillna(0);runs=[];last=0;run=0
    for q in signs:
      run=run+1 if q==last else 1;last=q;runs.append(run*q)
    f['consecutive_closes']=runs
    f['hf_logrv']=np.log(hf.rv_5m_ss.clip(lower=1e-10));f['hf_logrv5']=np.log(hf.rv_5m_ss.rolling(5).mean().clip(lower=1e-10));f['hf_logrv21']=np.log(hf.rv_5m_ss.rolling(21).mean().clip(lower=1e-10))
    for source,name in [('negative_rv_5m','hf_neg'),('jump_share_5m','hf_jump'),('closing_share','hf_closing')]:
      if source in hf:f[name]=hf[source]
    return f

def option_book(m,next_live=False):
    a=read(prior(12)/'sources/nifty-udiff.csv.gz');a=a[a.kind.eq('IDO')&a.day.between(FIRST,FREEZE)].copy()
    if not len(a):
      a=read(prior(12)/'sources/nifty-udiff.csv.gz');a=a[a.side.isin(['CE','PE'])&a.day.between(FIRST,FREEZE)].copy()
    rows=[];controls=[];rng=np.random.default_rng(SEED)
    for day,s in a.groupby('day',sort=True):
      nextday=m.index[m.index.get_loc(day)+1] if m.index.get_loc(day)+1<len(m) else day
      exp=s.loc[s.expiry.ge(nextday if next_live else day),'expiry'].dropna().min();s=s[s.expiry.eq(exp)&s.strike.gt(0)&s.lot.gt(0)].copy()
      if not len(s):continue
      spot=float(m.loc[day,'close']);s['coi']=s.oi/s.lot;s['doi']=s.oi_change/s.lot
      bad=~np.isclose(s.coi,np.rint(s.coi),atol=1e-7);s.loc[bad,['coi','doi']]=np.nan
      k=np.log(s.strike/spot);row=dict(day=day,expiry=exp,option_contracts=len(s),oi_unit_invalid=int(bad.sum()),option_dte=(pd.Timestamp(exp)-pd.Timestamp(day)).days)
      for side,tag in [('CE','call'),('PE','put')]:
        q=s[s.side.eq(side)];x=np.log(q.strike/spot);oi=q.coi.clip(lower=0).fillna(0).to_numpy();v=q.volume.clip(lower=0).fillna(0).to_numpy();tot=max(oi.sum(),1);tv=max(v.sum(),1)
        row.update({tag+'_oi':oi.sum(),tag+'_volume':v.sum(),tag+'_oi_moneyness':float(oi@x/tot),tag+'_vol_moneyness':float(v@x/tv),tag+'_hhi':float(np.sum((oi/tot)**2)),tag+'_near_share':float(oi[np.abs(x)<=.01].sum()/tot),tag+'_doi':float(q.doi.sum()/tot),tag+'_vol_oi':float(v.sum()/tot)})
        if oi.sum()>0:
          peak=float(q.strike.iloc[np.argmax(oi)]);row[tag+'_peak_moneyness']=np.log(peak/spot);row[tag+'_peak']=peak
          eligible=q[q.strike.ge(spot) if side=='CE' else q.strike.le(spot)].strike.to_numpy()
          controls.append(dict(source_day=day,side=side,peak=peak,spot=spot,random_strike=float(rng.choice(eligible)) if len(eligible) else np.nan,round_level=(np.ceil(spot/100) if side=='CE' else np.floor(spot/100))*100,expiry=exp))
      row['oi_pc']=np.log((row['put_oi']+1)/(row['call_oi']+1));row['vol_pc']=np.log((row['put_volume']+1)/(row['call_volume']+1));rows.append(row)
    f=pd.DataFrame(rows).set_index('day').reindex(m.index);f['oi_pc_change']=f.oi_pc.diff()
    suffix='-nextlive' if next_live else ''
    write(f'database/options{suffix}-eod-features.csv',f.reset_index(names='day'));write(f'database/strike{suffix}-controls.csv',pd.DataFrame(controls));return f

def build():
    assert (OUT/'intake-registration.json').exists() and not (OUT/'database/panel.csv.gz').exists()
    m=read(prior(25)/'database/daily-observations.csv',index_col=0);assert len(m)==466 and m.index.min()==FIRST and m.index.max()==FREEZE
    hf=read(prior(27)/'database/daily-realized-measures.csv',index_col=0);f=technical(m,hf);opts=option_book(m)
    dom=read(prior(11)/'official-index-closes.csv',index_col=0).reindex(m.index);dr=np.log(dom).diff();market=dr.nifty50
    for col in ['niftybank','niftyfinancialservices','niftyit','niftyauto','niftymetal','niftynext50','niftymidcap150','niftysmallcap250','nifty500equalweight']:
      beta=dr[col].rolling(60,min_periods=20).cov(market).shift()/market.rolling(60,min_periods=20).var().shift()
      f['dom_'+col]=dr[col]-beta*market;f['dom_'+col+'_r5']=(dr[col]-market).rolling(5).sum()
    pos=read(prior(19)/'positioning-daily-features.csv.gz',index_col=0).reindex(m.index)
    futcols=['front_basis','curve_30d','roll_event','same_contract_cash_gap','front_volume_share','front_oi_change_over_volume','contracts_traded','ordinary_oi_change','ordinary_oi_5','ordinary_oi_concentration','days_to_expiry']
    fut=pos[futcols].copy();fut['fut_volume_z']=(log(fut.contracts_traded)-log(fut.contracts_traded).rolling(21,min_periods=10).mean())/log(fut.contracts_traded).rolling(21,min_periods=10).std()
    fut['price_oi_interaction']=np.sign(np.log(m.close).diff())*np.sign(fut.ordinary_oi_change);fut['oi_price_up']=((np.log(m.close).diff()>0)*2-1)*fut.ordinary_oi_change
    partcols=['FII_index_futures_own_ratio','FII_index_futures_d1','FII_index_futures_d5','DII_index_futures_own_ratio','Pro_index_futures_own_ratio','Client_index_futures_own_ratio','index_futures_detail_hhi','participant_volume_z']
    old=read(prior(20)/'asof-features.csv.gz');old=old.sort_values('decision').drop_duplicates('decision');ot=ns(old.decision);sort=np.argsort(ot);old=old.iloc[sort].reset_index(drop=True);ot=ot[sort]
    corp=read(prior(18)/'event-aggregate-features.csv.gz');ct=ns(corp.decision_local+'+05:30');order=np.argsort(ct);corp=corp.iloc[order].reset_index(drop=True);ct=ct[order]
    broadcols=['allEQ_advance','allEQ_dispersion','allEQ_up_concentration','allEQ_turnover_z','eq500_spread5','stock_equal','seed300_advance']
    broadcols=[x for x in broadcols if x in old]
    ivcols=[x for x in ['iv_prev','iv_skew','iv_term','vix_level','iv_gap'] if x in old]
    corpcols=[x for x in ['count9','earnings9','fund_surprise','weighted_sign','sector_balanced','reaction_mean','reaction_dispersion','first_us_cpi'] if x in corp]
    gb=read(prior(22)/'international-daily-book.csv.gz');gb=gb[gb.day.between(FIRST,FREEZE)&gb.ohlc_valid].copy();gb['known']=ns(gb.available)
    codes=['us','ndx','dow','russell','japan','hong_kong','germany','uk','us_equal','vix']
    raw=read(ROOT/'artifacts/nifty_forecast_v28/2026-11-26/run-001/database/cross-asset-daily.csv');raw=raw[raw.window.eq('frozen')&raw.local_day.between(FIRST,FREEZE)&raw.available_ist.notna()].copy();raw['known']=ns(raw.available_ist)
    commod=['brent_front','wti_front','gold_front','silver_front','copper_front','usdinr','dxy','usdjpy','eurusd']
    gift=read(prior(16)/'sources/normalized/gift-bars.csv.gz');gift=gift[gift.t.str[:10].between(FIRST,FREEZE)].copy();gift['known']=ns(gift.available);gift['end_ns']=ns(gift.last_possible_end);gift=gift.sort_values('known').reset_index(drop=True)
    global_series={code:gb[gb.code.eq(code)].sort_values('known').drop_duplicates('known').reset_index(drop=True) for code in codes}
    cross_series={code:raw[raw.series.eq(code)].sort_values('known').drop_duplicates('known').reset_index(drop=True) for code in commod}
    quotes=np.load(prior(26)/'database/intraday-minute-quotes.npz');rows=[];avail=[];labels=[];paths={};coverage=[]
    maturity=np.array([stamp(day,'18:00') for day in m.index]);cashknown=np.array([stamp(day,'16:30') for day in m.index]);release=np.r_[[stamp(m.index[j+1],'08:15') for j in range(len(m)-1)],np.iinfo('int64').max]
    # Source-specific timestamps retained for every selected block and feature.
    feature_sources={x:'cash_eod' for x in f};feature_sources.update({x:'futures_eod' for x in fut});feature_sources.update({x:'participants' for x in partcols});feature_sources.update({x:'options_eod' for x in opts if x!='expiry'});feature_sources.update({x:'breadth_archived_asof' for x in broadcols});feature_sources.update({x:'iv_archived_asof' for x in ivcols});feature_sources.update({x:'corporate_archived_asof' for x in corpcols})
    dailyclose=np.log(m.close.to_numpy());meanfirst=[]
    for i,day in enumerate(m.index):
      ids=np.flatnonzero((quotes['days']==day)&quotes['eligible']&~quotes['conflicting']);ids=ids[np.argsort(quotes['start_utc_ns'][ids])];s=quotes['start_utc_ns'][ids];e=quotes['close_utc_ns'][ids];p=quotes['ohlc'][ids]
      expected=np.arange(stamp(day,'09:15'),stamp(day,'15:30'),60_000_000_000,dtype=np.int64);good=len(s)==375 and np.array_equal(s,expected)
      coverage.append(dict(day=day,regular_grid=good,n_bars=len(s),official_open=m.open.iloc[i],first_minute_open=p[0,0] if len(p) else np.nan,official_close=m.close.iloc[i],last_minute_close=p[-1,3] if len(p) else np.nan))
      # Authentic minute array retained exactly; no interpolation of absent/special sessions.
      if good:paths[day]=p
      prev=float(m.previous_close.iloc[i]);op=float(m.open.iloc[i]);hi=float(m.high.iloc[i]);lo=float(m.low.iloc[i]);cl=float(m.close.iloc[i]);gap=np.log(op/prev) if prev>0 else np.nan;rth=np.log(cl/op);rr=np.log(hi/lo)
      firsthour=np.log(p[59,3]/op) if good else np.nan;last60=np.log(cl/p[-61,3]) if good else np.nan
      f.loc[day,'last15']=np.log(cl/p[-16,3]) if good else np.nan;f.loc[day,'last30']=np.log(cl/p[-31,3]) if good else np.nan;f.loc[day,'last60']=last60;f.loc[day,'closing_accel']=f.loc[day,'last15']-f.loc[day,'last30']/2
      if good:
        peak=np.maximum.accumulate(p[:,1]);trough=np.minimum.accumulate(p[:,2]);dd=np.max(np.log(peak/p[:,2]));up=np.max(np.log(p[:,1]/trough))
      else:dd=up=np.nan
      base=dict(day=day,i=i,mature_ns=int(maturity[i]),segment=segment(day),gap=gap,regular=rth,daily=gap+rth,logrv=np.log(max(float(hf.rv_5m_ss.iloc[i]),1e-12)),logrange=np.log(max(rr,1e-8)),range=rr,rv5=float(hf.rv_5m_ss.iloc[i]),overnight_var=gap*gap,high_prev=np.log(hi/prev) if prev>0 else np.nan,low_prev=np.log(lo/prev) if prev>0 else np.nan,high_open=np.log(hi/op),low_open=np.log(lo/op),drawdown=dd,upward=up,trend=float(abs(rth)/max(rr,1e-8)>=.65 and abs(np.expm1(rth))>=.0025),range_bound=float(abs(rth)/max(rr,1e-8)<=.25),reversal=float(firsthour*(rth-firsthour)<0 and abs(np.expm1(firsthour))>=.0025) if good else np.nan,gap_continuation=float(gap*rth>0),gap_reversal=float(gap*rth<0),firsthour=firsthour)
      labels.append(base)
      for c in CLOCKS:
        issue=stamp(m.index[i-1] if c.startswith('previous') and i else day,clock_time(c));cap=issue-60_000_000_000
        a=dict(day=day,i=i,clock=c,decision_ns=issue,segment=segment(day),eligible=bool(i>0),previous_close=prev,mark=prev,prefix_move=0.,prefix_rth=0.,prefix_rv=0.,prefix_n=0,prefix_high=np.nan,prefix_low=np.nan,observed_gap=np.nan,remaining=np.nan,suffix_high=np.nan,suffix_low=np.nan,suffix_logrv=np.nan,suffix_drawdown=np.nan,suffix_upward=np.nan,last_bar_close_ns=0,regular_grid=good)
        def block(name,frame,times,cols=None,maxage=10):
          j=int(asof(times,[issue])[0]);cols=list(frame) if cols is None else cols;ok=j>=0 and (issue-int(times[max(j,0)]))/86400e9<=maxage
          for col in cols:a[col]=float(frame[col].iloc[j]) if ok and pd.notna(frame[col].iloc[j]) and pd.api.types.is_numeric_dtype(frame[col]) else np.nan
          avail.append(dict(day=day,clock=c,source=name,source_day=str(frame.index[j]) if j>=0 else None,available_ns=int(times[j]) if j>=0 else 0,decision_ns=issue,eligible=ok))
        block('cash_eod',f,cashknown)
        block('futures_eod',fut,release);block('participants',pos,release,partcols);block('options_eod',opts,release,[x for x in opts if x!='expiry'])
        block('breadth_archived_asof',old,ot,broadcols,maxage=5);block('iv_archived_asof',old,ot,ivcols,maxage=5);block('corporate_archived_asof',corp,ct,corpcols,maxage=5)
        for code in codes:
          q=global_series[code];j=int(asof(q.known.to_numpy(),[issue])[0]);ok=j>=1 and issue-int(q.known.iloc[j])<=10*86400e9
          for lag in [1,5]:a[f'global_{code}_r{lag}']=float(np.log(q.close.iloc[j]/q.close.iloc[j-lag])) if ok and j>=lag else np.nan
          avail.append(dict(day=day,clock=c,source='global_'+code,source_day=q.day.iloc[j] if j>=0 else None,available_ns=int(q.known.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=bool(ok)))
        for code in commod:
          q=cross_series[code];j=int(asof(q.known.to_numpy(),[issue])[0]);ok=j>=1 and issue-int(q.known.iloc[j])<=10*86400e9
          for lag in [1,5]:a[f'cross_{code}_r{lag}']=float(np.log(q.close.iloc[j]/q.close.iloc[j-lag])) if ok and j>=lag and min(q.close.iloc[j],q.close.iloc[j-lag])>0 else np.nan
          avail.append(dict(day=day,clock=c,source='cross_'+code,source_day=q.local_day.iloc[j] if j>=0 else None,available_ns=int(q.known.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=bool(ok)))
        j=int(asof(gift.known.to_numpy(),[issue])[0]);gok=j>=0 and issue-int(gift.known.iloc[j])<=(75 if c.startswith('previous') else 20)*60e9
        anchor_cap=stamp(m.index[i-1],'15:30') if i else 0;aj=int(asof(gift.end_ns.to_numpy(),[anchor_cap])[0]);anchorok=aj>=0 and anchor_cap-int(gift.end_ns.iloc[aj])<=25*60e9 and i>0 and gift.t.iloc[aj][:10]==m.index[i-1] and int(gift.known.iloc[aj])<=issue
        gok=gok and anchorok and gift.end_ns.iloc[j]>=anchor_cap
        a['gift_latest']=float(np.log(gift.close.iloc[j]/gift.close.iloc[aj])) if gok else np.nan
        a['gift_cash_basis']=float(np.log(gift.close.iloc[aj]/prev)) if gok and prev>0 else np.nan
        a['gift_age_minutes']=(issue-int(gift.end_ns.iloc[j]))/60e9 if gok else np.nan
        # For intraday, current offshore changes are not used to predict an already seen gap.
        a['gift_overnight_rv']=np.nan
        if gok:
          gq=gift[(gift.end_ns>anchor_cap)&(gift.known<=issue)];gr=np.log(gq.close).diff().dropna();a['gift_overnight_rv']=float(np.sum(gr*gr)) if len(gr)>=3 else np.nan
        avail.append(dict(day=day,clock=c,source='GIFT_vendor_alias',source_day=gift.t.iloc[j][:10] if j>=0 else None,available_ns=int(gift.known.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=bool(gok)))
        if c in INTRA:
          k=int((cap-stamp(day,'09:15'))//60e9);ok=good and k>0 and k<len(p) and e[k-1]==cap
          a['eligible']=bool(i>0 and ok)
          if ok:
            pref=p[:k];suf=p[k:];mark=float(pref[-1,3]);rp=np.diff(np.log(np.r_[pref[0,0],pref[:,3]]));rs=np.diff(np.log(np.r_[mark,suf[:,3]]));sp=np.maximum.accumulate(np.r_[mark,suf[:,1]])[1:];st=np.minimum.accumulate(np.r_[mark,suf[:,2]])[1:]
            a.update(mark=mark,prefix_move=np.log(mark/prev),prefix_rth=np.log(mark/op),prefix_rv=float(rp@rp),prefix_n=k,prefix_high=float(pref[:,1].max()),prefix_low=float(pref[:,2].min()),observed_gap=gap,remaining=np.log(cl/mark),suffix_high=np.log(max(mark,float(suf[:,1].max()),cl)/mark),suffix_low=np.log(min(mark,float(suf[:,2].min()),cl)/mark),suffix_logrv=np.log(max(float(rs@rs),1e-12)),suffix_drawdown=float(np.max(np.log(sp/suf[:,2]))),suffix_upward=float(np.max(np.log(suf[:,1]/st))),last_bar_close_ns=int(e[k-1]),prefix_last5=np.log(mark/p[max(0,k-6),3]),prefix_last15=np.log(mark/p[max(0,k-16),3]))
          avail.append(dict(day=day,clock=c,source='NIFTY_cash_minute',source_day=day,available_ns=int(e[k-1]+60e9) if ok else 0,decision_ns=issue,eligible=bool(ok)))
        rows.append(a)
    a=pd.DataFrame(rows).replace([np.inf,-np.inf],np.nan)
    # Five predetermined seven-session schemes; each uses historical same-clock signals only.
    for c in CLOCKS:
      ix=a.index[a.clock.eq(c)];s=a.loc[ix].set_index('day').reindex(m.index);g=s.gift_latest.to_numpy();y=np.array([z['gap'] for z in labels]);err=np.abs(y-g)
      vals={k:[] for k in ['equal','linear','exponential','volnorm','reliability']}
      for i in range(len(m)):
        jj=np.arange(max(0,i-7),i);valid=(len(jj)==7 and np.isfinite(g[jj]).all());sd=np.full(len(jj),np.nan);reli=np.full(len(jj),np.nan)
        for z,j in enumerate(jj):
          hist=g[max(0,j-21):j];sd[z]=max(np.nanstd(hist),.0005) if np.isfinite(hist).sum()>=10 else np.nan
          er=err[max(0,j-42):j];reli[z]=1/max(np.nanmean(er),.0005) if np.isfinite(er).sum()>=10 else np.nan
        weights=[np.ones(7),np.arange(1,8),.5**np.arange(6,-1,-1),1/sd,reli]
        for name,w in zip(vals,weights):vals[name].append(float(np.dot(g[jj],w)/w.sum()) if valid and len(w)==7 and np.isfinite(w).all() else np.nan)
      for name,v in vals.items():a.loc[ix,'gift7_'+name]=v
      # Past-only basis bias and realized residual history, never current labels.
      errors=pd.Series(y-g,index=m.index);a.loc[ix,'gift_past_bias']=errors.shift().rolling(42,min_periods=10).median().to_numpy();a.loc[ix,'gift_past_divergence']=errors.shift().to_numpy()
    y=pd.DataFrame(labels);write('database/targets.csv',y);write('database/panel.csv.gz',a);write('database/availability.csv.gz',pd.DataFrame(avail));write('database/minute-coverage.csv',pd.DataFrame(coverage))
    np.savez_compressed(target('database/authentic-minute-paths.npz'),days=np.array(list(paths)),ohlc=np.stack(list(paths.values())))
    feature_sources.update({x:'cash_eod' for x in ['last15','last30','last60','closing_accel']})
    defs=[]
    for col in a:
      src=feature_sources.get(col,'GIFT_vendor_alias' if col.startswith('gift') else ('NIFTY_cash_minute' if col.startswith('prefix') or col=='observed_gap' else ('global_'+col.split('_')[1] if col.startswith('global_') else ('cross_'+col[len('cross_'):].rsplit('_r',1)[0] if col.startswith('cross_') else 'metadata/target; excluded from features'))))
      defs.append(dict(feature=col,source=src,rule='latest available_ns<=decision_ns; source age cap10days, archived snapshots5days; minuteclose+60seconds; EODFO/participants nextsession08:15',definition='See database.py exact mechanical formula; SMA/EMA minperiod=k post2025, LR slope logs; domestic beta past60 shifted1; target/suffix fields NEVER inputs' if src!='metadata/target; excluded from features' else 'Identifier, output target or clock field; see explicit model feature registry',warmup='Periods counted only in frozen2025–2026; missing remains missing; training-only imputation'))
    write('database/feature-definitions.csv',pd.DataFrame(defs));save('database/receipt.json',dict(utc=now(),sessions=len(m),feature_columns=len(a.columns),rows=len(a),eligible=a.groupby('clock').eligible.sum().to_dict(),minute_complete=len(paths),source_clock_rows=len(avail),old_intraday_breadth='Not yet joined; supplied separately as exact archival snapshots only',limitations=['Historical vendor bars are reconstructed with conservative availability, not original delivery receipts.','GIFT alias has no exact dated expiry map. Cash-basis level is a diagnostic, not an authenticated contract basis.','EODFO openinterest reconciles underlying units to contracts. OI not orderflow or dealer intent.','Sensex and original historical intraday option chains unavailable in selected authentic frozen sources.','Broad allEQ breadth is exchange observation universe; dated membership weights remain proxy where true daily float weights absent.']))
    print('Daily database',len(a),'rows',len(a.columns),'columns; complete regular minutes',len(paths),flush=True)
if __name__=='__main__':build()
