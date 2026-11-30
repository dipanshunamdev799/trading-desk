"""Source-clock features and complete genuinely future intervals. Targets never enter input lists."""
from .common import *
import gzip

def ns(s):return pd.to_datetime(s,utc=True,errors='coerce').dt.as_unit('ns').astype('int64').to_numpy()
def payload(p):
    if p.suffix=='.gz':
      with gzip.open(p,'rt',encoding='utf-8-sig') as f:return json.load(f)
    return json.loads(p.read_text(encoding='utf-8-sig'))

def market_book():
    z=np.load(prior(26)/'database/intraday-minute-quotes.npz');cov=read(prior(26)/'database/intraday-day-coverage.csv').set_index('day');book={};audit=[]
    for day in sorted(set(z['days'])):
      if not FIRST<=day<=FREEZE:continue
      c=cov.loc[day];start=stamp(day,c.expected_start);B=int(c.expected_minutes);ids=np.flatnonzero((z['days']==day)&z['eligible']&~z['conflicting']);ids=ids[np.argsort(z['start_utc_ns'][ids])];raw=z['ohlc'][ids];times=z['start_utc_ns'][ids];pos=((times-start)//60_000_000_000).astype(int);valid=(pos>=0)&(pos<B);p=np.full((B,4),np.nan);p[pos[valid]]=raw[valid];P=np.r_[p[0,0],p[:,3]]
      book[day]=dict(start=start,end=start+B*60_000_000_000,ohlc=p,P=P,special=c.session_kind=='muhurat_special')
      audit.append(dict(day=day,start_ns=start,end_ns=start+B*60_000_000_000,expected_minutes=B,observed=int(np.isfinite(p[:,3]).sum()),missing=int(np.isnan(p[:,3]).sum()),special=c.session_kind=='muhurat_special'))
    write('database/minute-support.csv',pd.DataFrame(audit));return book

def source_snapshots(book):
    """Recompute all requested stock/native snapshots from genuine retained bars; no interpolation."""
    from research.nifty_forecast_v17.stocks import bar_inventory,read_bars
    b=prior(17);inventory=bar_inventory();roster=read(b/'historical-stock-basket.csv').set_index('stock');daily=read(b/'official-equity-daily.csv.gz',usecols=['day','stock','isin']);by={k:g.drop_duplicates('day').set_index('day')['isin'] for k,g in daily[daily.stock.isin(roster.index)].groupby('stock')};out=[];receipts=[]
    native={'bank','finance','it','auto','energy','defensive','broad'}
    for sym,recs in inventory.items():
      if sym not in native and sym not in roster.index:continue
      official=by.get(sym);q=read_bars(recs,official if sym not in native else None)
      if not len(q):continue
      sector='native' if sym in native else str(roster.loc[sym,'sector']);freeze=FIRST if sym in native else str(roster.loc[sym,'frozen_after'])
      for day,g in q.groupby('day'):
        if day not in book or day<freeze:continue
        g=g.sort_values('ts');resolution=int(g.resolution.iloc[0]);end=ns(g.ts)+resolution*60_000_000_000;available=end+5*60_000_000_000;cl=g.close.to_numpy();op=float(g.open.iloc[0]);start=ns(g.ts)
        for clock in CLOCKS:
          issue=stamp(day,hh(clock));j=int(np.searchsorted(available,issue,side='right')-1)
          if j<0 or issue-int(available[j])>45*60e9:continue
          # Latest coarse25minute index is a coarse observation, never mislabeled5minute leadership.
          past=g.iloc[:j+1];last15=float(np.log(cl[j]/cl[j-3])) if resolution==5 and j>=3 else np.nan;last5=float(np.log(cl[j]/cl[j-1])) if resolution==5 and j>=1 else np.nan
          out.append(dict(day=day,clock=clock,symbol=sym,sector=sector,resolution=resolution,decision_ns=issue,available_ns=int(available[j]),bar_end_ns=int(end[j]),n_bars=j+1,ret_open=np.log(cl[j]/op),last5=last5,last15=last15,close=cl[j],date_identity_checked=official is not None,above_open=float(cl[j]>op)))
      receipts.append(dict(symbol=sym,sector=sector,bars=len(q),files=len(recs),first=q.day.min(),last=q.day.max(),freeze=freeze,resolutions='|'.join(map(str,sorted(q.resolution.unique())))))
      print('Native/stock source',sym,len(q),flush=True)
    a=pd.DataFrame(out);write('database/native-stock-snapshots.csv.gz',a);write('database/native-stock-inventory.csv',pd.DataFrame(receipts));return a

def mtf_book(book):
    data={}
    for step in [1,5,15,30,60]:
      rows=[]
      for day,b in book.items():
        p=b['ohlc'];B=len(p)
        for i in range(0,B-step+1,step):
          q=p[i:i+step]
          if not np.isfinite(q).all():continue
          rows.append((b['start']+(i+step)*60_000_000_000+60_000_000_000,q[0,0],q[:,1].max(),q[:,2].min(),q[-1,3]))
      a=pd.DataFrame(rows,columns=['available_ns','o','h','l','c']).sort_values('available_ns').reset_index(drop=True);lp=np.log(a.c);delta=lp.diff();atr=pd.concat([a.h-a.l,(a.h-a.c.shift()).abs(),(a.l-a.c.shift()).abs()],axis=1).max(axis=1).rolling(14,min_periods=14).mean()/a.c
      for n in [5,20]:
        ema=lp.ewm(span=n,adjust=False,min_periods=n).mean();sma=lp.rolling(n).mean();a[f'tf{step}_ema{n}_slope']=ema.diff();a[f'tf{step}_sma{n}_slope']=sma.diff();a[f'tf{step}_distance{n}']=lp-ema
      a[f'tf{step}_accel']=a[f'tf{step}_ema5_slope'].diff();a[f'tf{step}_macd']=lp.ewm(span=12,adjust=False,min_periods=12).mean()-lp.ewm(span=26,adjust=False,min_periods=26).mean();u=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean();d=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean();a[f'tf{step}_rsi']=100-100/(1+u/d.replace(0,np.nan));a[f'tf{step}_atr']=atr;a[f'tf{step}_compression']=atr/atr.rolling(21,min_periods=10).median();a[f'tf{step}_range_distance']=lp-np.log((a.h.rolling(20).max()*a.l.rolling(20).min())**.5);data[step]=a
    return data

def memories(m,old,pre):
    f=pd.DataFrame(index=m.index);hf=read(prior(27)/'database/daily-realized-measures.csv',index_col=0)
    f['gaperror']=np.expm1(m.overnight_log)-pre.set_index('day')['mean'].reindex(m.index);f['basis']=old.gift_cash_basis.diff().to_numpy();f['rth']=m.regular_log;f['closing']=old.close_location.to_numpy();f['risk']=np.log(hf.rv_5m_ss.clip(lower=1e-12));f['semivar']=np.log((hf.rs_pos_5m+1e-10)/(hf.rs_neg_5m+1e-10));f['futures']=old.FII_index_futures_d1.to_numpy();f['global']=old.global_us_r1.to_numpy();out=pd.DataFrame(index=m.index)
    for name in f:
      v=f[name].to_numpy(float);s=pd.Series(v);paststd=s.shift().rolling(21,min_periods=10).std().clip(lower=1e-6).to_numpy();err=np.abs(v-np.r_[np.nan,v[:-1]]) if name!='gaperror' else np.abs(v);reli=1/pd.Series(err).shift().rolling(21,min_periods=10).mean().clip(lower=1e-6).to_numpy()
      for scheme in ['equal','linear','exponential','volnorm','reliability']:
        a=np.full(len(m),np.nan)
        for i in range(7,len(m)):
          j=np.arange(i-7,i);w=dict(equal=np.ones(7),linear=np.arange(1,8),exponential=.5**np.arange(6,-1,-1),volnorm=1/paststd[j],reliability=reli[j])[scheme]
          if np.isfinite(v[j]).all() and np.isfinite(w).all():a[i]=v[j]@w/w.sum()
        out[f'mem_{scheme}_{name}']=a
    write('database/seven-session-memory.csv',out.reset_index(names='day'));return out

def build():
    assert (OUT/'intake-registration.json').exists() and not (OUT/'database/cases.csv.gz').exists()
    book=market_book();native=source_snapshots(book);mtfs=mtf_book(book);m=read(prior(25)/'database/daily-observations.csv',index_col=0);oldall=read(V33/'database/panel.csv.gz');old=oldall[oldall.clock.eq('0855')].sort_values('i').reset_index(drop=True)
    scores=read(V33/'models/core-scores.csv.gz');pre=scores[scores.clock.eq('0855')&scores.target.eq('gap')&scores.model.eq('control')].sort_values('day');pred=pre.set_index('day');errors=(np.expm1(m.overnight_log)-pred['mean'].reindex(m.index));errsd=errors.shift().rolling(60,min_periods=20).std().clip(lower=.0005);mem=memories(m,old,pre)
    live=read(V33/'database/options-nextlive-eod-features.csv',index_col=0);glob=read(prior(22)/'international-daily-book.csv.gz');glob=glob[glob.day.between(FIRST,FREEZE)&glob.ohlc_valid].copy();glob['known']=ns(glob.available);foreign={}
    for code in ['nikkei','hsi','spx','us_tech','brent','fx']:
      p=prior(16)/f'sources/normalized/{code}-bars.csv.gz'
      if p.exists():
        q=read(p);q=q[q.t.str[:10].between(FIRST,FREEZE)].copy();q['known']=ns(q.available);foreign[code]=q.sort_values('known').drop_duplicates('known')
    global_series={c:g.sort_values('known').drop_duplicates('known') for c,g in glob.groupby('code')};natives={(d,c):g for (d,c),g in native.groupby(['day','clock'])};rows=[];features=[];availability=[];paths=[];pathindex=[];case=0;path_offset=0;beta_history={}
    domdaily=read(prior(11)/'official-index-closes.csv',index_col=0);dr=np.log(domdaily).diff();nbeta={}
    for sym,col in [('bank','niftybank'),('finance','niftyfinancialservices'),('it','niftyit'),('auto','niftyauto'),('energy','niftyenergy'),('defensive','niftyfmcg'),('broad','nifty500')]:nbeta[sym]=(dr[col].rolling(60,min_periods=20).cov(dr.nifty50).shift()/dr.nifty50.rolling(60,min_periods=20).var().shift()).reindex(m.index)
    for i,day in enumerate(m.index):
      if day not in book:continue
      b=book[day];P=b['P'];p=b['ohlc'];B=len(p);op=float(m.open.iloc[i]);prev=float(m.previous_close.iloc[i]);cl=float(m.close.iloc[i]);sd=float(np.exp(old.price_logsig.iloc[i])) if pd.notna(old.price_logsig.iloc[i]) else np.nan;prior_day=m.index[i-1] if i else None
      for clock in CLOCKS:
        issue=stamp(day,hh(clock));k=int((issue-60_000_000_000-b['start'])//60_000_000_000);start=k+1
        if k<1 or start>=len(P) or not np.isfinite(P[k]):continue
        mark=P[k];prefix_complete=bool(np.isfinite(p[:k]).all());prefret=np.diff(np.log(P[:k+1]));prefvar=float(prefret@prefret) if np.isfinite(prefret).all() else np.nan
        earlier=oldall[oldall.day.eq(day)&oldall.decision_ns.le(issue)].sort_values('decision_ns');s=earlier.iloc[-1] if len(earlier) else old.iloc[i];f={col:float(s[col]) for col in old.select_dtypes(include='number') if col not in ['i','decision_ns','remaining','suffix_high','suffix_low','suffix_logrv','suffix_drawdown','suffix_upward','mark','observed_gap','prefix_move','prefix_rth','prefix_rv','prefix_n','prefix_high','prefix_low','last_bar_close_ns']}
        f.update(day=day,i=i,clock=clock,decision_ns=issue,segment=segment(day),mark=mark,official_open_known=op,previous_close=prev,elapsed=k,session_minutes=B,special_session=b['special'],prefix_complete=prefix_complete,source_last_close_ns=issue-60_000_000_000,source_available_ns=issue,gap=np.log(op/prev) if prev>0 else np.nan,prefix_return=np.log(mark/op),prefix_rv=prefvar,log_prefix_rate=np.log(max(prefvar/k,1e-12)) if np.isfinite(prefvar) else np.nan,time_fraction=k/B,expected_gap=float(pred['mean'].get(day,np.nan)),gap_error_sd=float(errsd.loc[day]),prior_sigma=sd)
        f['opening_surprise']=np.expm1(f['gap'])-f['expected_gap'];f['surprise_z']=f['opening_surprise']/f['gap_error_sd'];f['surprise_abs']=abs(f['surprise_z']);f['surprise_x_trend']=f['surprise_z']*np.sign(f.get('price_r5',np.nan));f['surprise_x_prefix']=f['surprise_z']*np.sign(f['prefix_return']);f['surprise_x_vol']=f['surprise_z']*f.get('price_logsig',np.nan)
        for lag in [1,5,15,30,60]:f[f'ret{lag}']=np.log(mark/P[k-lag]) if k>=lag and np.isfinite(P[k-lag]) else np.nan
        for step,a in mtfs.items():
          j=int(np.searchsorted(a.available_ns.to_numpy(),issue,side='right')-1)
          for col in a:
            if col.startswith('tf'):f[col]=float(a[col].iloc[j]) if j>=0 else np.nan
          availability.append(dict(day=day,clock=clock,source=f'NIFTY_tf{step}',available_ns=int(a.available_ns.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=j>=0))
        f['trend_agreement']=sum(np.sign(f.get(f'tf{step}_ema5_slope',np.nan)) for step in [1,5,15,30,60])/5;f['pullback_interaction']=f.get('ema21_slope',np.nan)*f.get('tf15_distance20',np.nan);f['exhaustion_interaction']=f.get('tf15_ema5_slope',np.nan)*f.get('tf1_accel',np.nan)
        atr=float(s.price_atr) if pd.notna(s.price_atr) else np.nan;levels={}
        if i:
          levels.update(prev_high=m.high.iloc[i-1],prev_low=m.low.iloc[i-1],week_high=m.high.iloc[max(0,i-5):i].max(),week_low=m.low.iloc[max(0,i-5):i].min(),prev_close=prev,pivot=(m.high.iloc[i-1]+m.low.iloc[i-1]+prev)/3,round_up=np.ceil(mark/100)*100,round_down=np.floor(mark/100)*100)
          rng=np.random.default_rng(SEED+i);historical=np.r_[m.high.iloc[max(0,i-21):i],m.low.iloc[max(0,i-21):i]];levels['random_past']=float(rng.choice(historical))
        for n in [15,30]:
          if k>=n and np.isfinite(p[:n]).all():levels[f'OR{n}_high']=p[:n,1].max();levels[f'OR{n}_low']=p[:n,2].min()
        # Confirm a5minute local extremum only after two subsequent completed5minute candles.
        five=mtfs[5];past=five[five.available_ns.le(issue)].tail(24);swingh=np.nan;swingl=np.nan
        if len(past)>=5:
          h=past.h.to_numpy();l=past.l.to_numpy()
          for z in range(2,len(past)-2):
            if h[z]>=h[z-2:z+3].max():swingh=h[z]
            if l[z]<=l[z-2:z+3].min():swingl=l[z]
        if np.isfinite(swingh):levels['confirmed_high']=swingh
        if np.isfinite(swingl):levels['confirmed_low']=swingl
        for name,value in levels.items():
          dist=np.log(mark/value);f['dist_'+name]=dist/max(atr,1e-6) if np.isfinite(atr) else np.nan;prevmark=P[k-5] if k>=5 else np.nan;recent=p[max(0,k-5):k];f['break_'+name]=float(prevmark<=value<mark) if np.isfinite(prevmark) else np.nan;f['reject_'+name]=float(np.nanmax(recent[:,1])>value and mark<value);f['near_'+name]=float(abs(dist)<=.1*atr) if np.isfinite(atr) else np.nan
        for name in ['prev_high','prev_low','week_high','week_low','OR15_high','OR15_low','OR30_high','OR30_low','confirmed_high','confirmed_low','random_past','round_up','round_down']:
          for tag in ['dist_','break_','reject_','near_']:f.setdefault(tag+name,np.nan)
        snap=natives.get((day,clock));stockn=0
        if snap is not None:
          for r in snap[snap.sector.eq('native')].itertuples():
            # Contemporaneous NIFTY exposure removed at exactly the sector bar's buffered end.
            ix=int((r.bar_end_ns-b['start'])//60_000_000_000);nret=np.log(P[ix]/op) if 0<=ix<len(P) and np.isfinite(P[ix]) else np.nan;beta=float(nbeta[r.symbol].iloc[i]) if r.symbol in nbeta else np.nan
            f['lead_'+r.symbol]=r.ret_open-beta*nret;f['lead5_'+r.symbol]=r.last5-beta*(np.log(P[ix]/P[ix-5]) if ix>=5 and np.isfinite(P[ix-5]) else np.nan);f['lead15_'+r.symbol]=r.last15-beta*(np.log(P[ix]/P[ix-15]) if ix>=15 and np.isfinite(P[ix-15]) else np.nan)
            availability.append(dict(day=day,clock=clock,source='native_'+r.symbol,available_ns=r.available_ns,decision_ns=issue,eligible=True))
          stock=snap[~snap.sector.isin(['native','ETF'])];stockn=len(stock)
          if stockn>=14:
            f['basket_above']=stock.above_open.mean();f['basket_dispersion']=stock.ret_open.std();f['basket_last5']=stock.last5.mean();f['basket_last15']=stock.last15.mean();f['basket_concentration']=np.sum(stock.ret_open.to_numpy()**2)/max(np.sum(np.abs(stock.ret_open.to_numpy()))**2,1e-12)
        f['native_stock_count']=stockn
        if i:
          q=live.iloc[i-1];expiry=q.expiry;good=expiry>=day
          for col in ['oi_pc','vol_pc','call_hhi','put_hhi','call_near_share','put_near_share','call_vol_oi','put_vol_oi']:f['live_'+col]=float(q[col]) if good else np.nan
          f['live_dte']=(pd.Timestamp(expiry)-pd.Timestamp(day)).days if good else np.nan
          for side in ['call','put']:
            level=q[side+'_peak'];f['live_dist_'+side]=np.log(level/mark) if good and pd.notna(level) and level>0 else np.nan;f['live_strength_'+side]=f['live_dist_'+side]*f.get('live_'+side+'_hhi',np.nan)
          availability.append(dict(day=day,clock=clock,source='nextlive_EOD_options',available_ns=stamp(day,'08:15'),decision_ns=issue,eligible=bool(good)))
        for col in mem:f[col]=float(mem[col].iloc[i])
        for code,q in foreign.items():
          j=int(np.searchsorted(q.known.to_numpy(),issue,side='right')-1);a=int(np.searchsorted(q.known.to_numpy(),issue-12*3600e9,side='right')-1);fresh=j>=0 and issue-int(q.known.iloc[j])<=90*60e9;f['foreign_intra_'+code]=np.log(q.close.iloc[j]/q.close.iloc[a]) if fresh and a>=0 and j>a else np.nan
          availability.append(dict(day=day,clock=clock,source='foreign_intraday_'+code,available_ns=int(q.known.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=bool(fresh and a>=0 and j>a)))
        for code in ['us','ndx','japan','hong_kong','germany','uk','vix']:
          q=global_series[code];j=int(np.searchsorted(q.known.to_numpy(),issue,side='right')-1);f['global_current_'+code]=np.log(q.close.iloc[j]/q.close.iloc[j-1]) if j>=1 and issue-int(q.known.iloc[j])<=10*86400e9 else np.nan
          availability.append(dict(day=day,clock=clock,source='global_daily_'+code,available_ns=int(q.known.iloc[j]) if j>=0 else 0,decision_ns=issue,eligible=bool(j>=1)))
        f['global_disagreement']=f['global_current_us']-float(old.gift_latest.iloc[i]);f['oil_rupee']=f.get('cross_brent_front_r1',np.nan)*f.get('cross_usdinr_r1',np.nan);f['gold_equity']=f.get('cross_gold_front_r1',np.nan)-f['global_current_us'];f['global_x_surprise']=f['global_disagreement']*f['surprise_z'];f['risk_x_prefix']=f.get('hf_logrv',np.nan)*f['prefix_return']
        features.append(f)
        if start>=len(P) or not np.isfinite(P[start]):continue
        lag=np.log(P[start]/mark)
        for horizon in HORIZONS:
          end=B if horizon==0 else start+horizon
          if end>B or end<=start:continue
          chunk=p[start:end];grid=P[start:end+1]
          if not np.isfinite(chunk).all() or not np.isfinite(grid).all():continue
          ending=cl if horizon==0 else P[end];future=np.r_[grid,ending] if horizon==0 else grid;lp=np.log(future/P[start]);r=np.diff(np.log(grid));rv=float(r@r);hi=max(P[start],ending,float(chunk[:,1].max()));lo=min(P[start],ending,float(chunk[:,2].min()));rtn=float(np.log(ending/P[start]));dur=end-start
          dd=float(np.max(np.maximum.accumulate(lp)-lp));up=float(np.max(lp-np.minimum.accumulate(lp)));ran=np.log(hi/lo);eff=max(dur,1)/375
          row=dict(case=case,day=day,i=i,clock=clock,horizon=horizon,duration=dur,segment=segment(day),special=b['special'],decision_ns=issue,source_close_ns=issue-60_000_000_000,target_start_ns=issue,target_end_ns=b['start']+end*60_000_000_000,label_mature_ns=stamp(day,'18:00'),mark=mark,start_price_label=P[start],end_price_label=ending,lag_log=lag,fixed_log=rtn,buffered_log=np.log(ending/mark),y_return=100*rtn/np.sqrt(eff),y_risk=np.log(max(rv/eff,1e-12)),rv=rv,range=ran,high_log=np.log(hi/P[start]),low_log=np.log(lo/P[start]),drawdown=dd,upward=up,trend=float(abs(rtn)/max(ran,1e-12)>=.65 and abs(np.expm1(rtn))>=.0025),range_bound=float(abs(rtn)/max(ran,1e-12)<=.25),reversal=float(lp[len(lp)//2]*(rtn-lp[len(lp)//2])<0 and abs(np.expm1(lp[len(lp)//2]))>=.0025),magnitude25=float(abs(np.expm1(rtn))>=.0025),magnitude50=float(abs(np.expm1(rtn))>=.005),magnitude75=float(abs(np.expm1(rtn))>=.0075),prefix_complete=prefix_complete)
          for threshold in [.0025,.005,.0075]:row[f'up{threshold}']=float(hi/P[start]-1>=threshold);row[f'down{threshold}']=float(lo/P[start]-1<=-threshold)
          paths.append(lp.astype(np.float64));pathindex.append(dict(case=case,offset=path_offset,length=len(lp)));path_offset+=len(lp);rows.append(row);case+=1
    f=pd.DataFrame(features).replace([np.inf,-np.inf],np.nan);a=pd.DataFrame(rows);write('database/features.csv.gz',f);write('database/cases.csv.gz',a);write('database/availability.csv.gz',pd.DataFrame(availability));write('database/path-index.csv',pd.DataFrame(pathindex));np.savez_compressed(target('database/future-close-paths.npz'),logs=np.concatenate(paths),offsets=np.r_[0,np.cumsum([len(a) for a in paths])])
    save('database/receipt.json',dict(utc=now(),sessions=len(book),clock_rows=len(f),cases=len(a),primary_rows=int((a.clock.isin(PRIMARY_CLOCKS)&a.horizon.isin(PRIMARY_H)&~a.special).sum()),confirmation_dates=a[a.day.gt(DEV_END)].day.nunique(),minute_volume_available=False,authentic_intraday_FO=False,pre2025_used=False,source_clock_rows=len(availability),special_cases=int(a.special.sum()),target='Fixedinterval strictlyafterdecision; buffered andelapsedlag distinct; officialclose only remaining.',limitations=['Calendar/receipt assumptions inherited where old actual deliveryreceipt unavailable.','Missingprefix may leave selectedfeaturesunavailable; no interpolation. Futuretarget must be complete.','Native25minuteindices are not5minuteleads; last5/15 only ifgenuine5minute.','NoSensex or originalintradayoptions/position-sideflow invented.']))
    print('V34 database',len(f),'clockrows',len(a),'futureintervals',flush=True)
if __name__=='__main__':build()
