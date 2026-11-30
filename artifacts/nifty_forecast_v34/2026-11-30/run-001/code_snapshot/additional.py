"""Two explicit secondary representations: ADX/candles and time-near-level/retest structure."""
from .supplements import *

def adx_candles(a,tf):
    a=a.copy();up=a.h.diff();down=-a.l.diff();tr=pd.concat([a.h-a.l,(a.h-a.c.shift()).abs(),(a.l-a.c.shift()).abs()],axis=1).max(axis=1);atr=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean();plus=100*up.where((up>down)&up.gt(0),0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/atr;minus=100*down.where((down>up)&down.gt(0),0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/atr;a[f'adx{tf}']=((plus-minus).abs()/(plus+minus).clip(lower=1e-12)*100).ewm(alpha=1/14,adjust=False,min_periods=14).mean();ran=(a.h-a.l).clip(lower=1e-12);a[f'body{tf}']=(a.c-a.o)/ran;a[f'upper_wick{tf}']=(a.h-a[['o','c']].max(axis=1))/ran;a[f'lower_wick{tf}']=(a[['o','c']].min(axis=1)-a.l)/ran;return a

def run():
    from .data import mtf_book
    d=frame();f=read(OUT/'database/features.csv.gz');q=np.load(prior(26)/'database/intraday-minute-quotes.npz');support=read(OUT/'database/minute-support.csv').set_index('day');book={}
    for day,s in support.iterrows():
      ids=np.flatnonzero((q['days']==day)&q['eligible']&~q['conflicting']);arr=np.full((int(s.expected_minutes),4),np.nan);pos=((q['start_utc_ns'][ids]-int(s.start_ns))//60_000_000_000).astype(int);ok=(pos>=0)&(pos<len(arr));arr[pos[ok]]=q['ohlc'][ids[ok]];book[day]=dict(start=int(s.start_ns),ohlc=arr)
    mtfs=mtf_book(book);mtfs={tf:adx_candles(a,tf) for tf,a in mtfs.items()};extra=[];proof=[]
    for r in f[['day','clock','decision_ns','elapsed','mark','official_open_known','price_atr','dist_prev_high','dist_prev_low']].itertuples(index=False):
      row=dict(day=r.day,clock=r.clock,decision_ns=r.decision_ns)
      for tf,a in mtfs.items():
        j=int(np.searchsorted(a.available_ns,r.decision_ns,side='right')-1)
        for c in [f'adx{tf}',f'body{tf}',f'upper_wick{tf}',f'lower_wick{tf}']:row[c]=a[c].iloc[j] if j>=0 else np.nan
        row[f'adx_slope_interaction{tf}']=row[f'adx{tf}']*a[f'tf{tf}_ema5_slope'].iloc[j] if j>=0 else np.nan
      b=book[r.day]['ohlc'];close=np.r_[b[0,0],b[:,3]];past=close[:int(r.elapsed)+1];v=np.diff(np.log(past));row['declining_variation']=float(np.sum(v[-15:]**2)<np.sum(v[-30:-15]**2)) if len(v)>=30 and np.isfinite(v[-30:]).all() else np.nan;row['distance_open_ATR']=np.log(r.mark/r.official_open_known)/r.price_atr if np.isfinite(r.price_atr) else np.nan
      for name,distance,side in [('prev_high',r.dist_prev_high,1),('prev_low',r.dist_prev_low,-1)]:
        level=r.mark*np.exp(-distance*r.price_atr);relative=np.log(past/level);last=relative[-30:];finite=np.isfinite(last);row['dwell_'+name]=float(np.mean(abs(last[finite])<=.1*r.price_atr)) if finite.sum()>=15 else np.nan;cross=np.flatnonzero((relative[:-1]*side<=0)&(relative[1:]*side>0));row['retest_'+name]=float(len(cross)>0 and int(r.elapsed)-int(cross[0]+1)>=5 and abs(relative[-1])<=.1*r.price_atr) if np.isfinite(relative).all() and np.isfinite(r.price_atr) else np.nan
      row['compression_near_high']=row['dwell_prev_high']*row['declining_variation'];extra.append(row)
    e=pd.DataFrame(extra);write('secondary/ADX-candle-level-features.csv.gz',e);cols=[c for c in e if c not in d];d=d.merge(e[['day','clock']+cols],on=['day','clock'],validate='many_to_one').sort_values('case').reset_index(drop=True);variants={'ADX_candles':['adx1','adx5','adx15','adx30','adx60','adx_slope_interaction5','adx_slope_interaction15','body5','body15','upper_wick5','lower_wick5','declining_variation'],'structure_dwell_retest':['dwell_prev_high','dwell_prev_low','retest_prev_high','retest_prev_low','compression_near_high','distance_open_ATR','break_OR15_high','reject_OR15_high','dist_OR15_high','dist_OR15_low']};save('secondary/ADX-structure-registration.json',dict(utc=now(),scope='Two additional explicitly exploratory heads, not in the frozen primary416cells and not eligible for primary ranks',features=variants,ADX='Wilder-style14period EWM TR and directional movement, followed by14period EWM DX; completed guarded bars only',dwell='Fraction of available last30prefix minute closes within0.1pastATR of the fixed known prior-day high/low; min15observed closes',retest='A prefix close crosses outward through known level, at least5minutes have elapsed since its first crossing, and current bufferedmark is within0.1pastATR',declining_variation='Last15known close-incrementQV below preceding15, min30fullyobserved increments',new_primary_candidates=0))
    anchor=stamp('2026-06-15','10:20')
    for tf,a in mtfs.items():
      j=int(np.searchsorted(a.available_ns,anchor,side='right')-1);trim=adx_candles(a.iloc[:j+1][['available_ns','o','h','l','c']],tf);err=abs(a[f'adx{tf}'].iloc[j]-trim[f'adx{tf}'].iloc[-1]);proof.append(dict(timeframe=tf,future_truncation_error=err));assert err<1e-12
    write('audit/ADX-future-truncation.csv',pd.DataFrame(proof));keys=cells(d);PH=np.load(OUT/'models/actual-HAR-mean.npz')['logmean'];out=[];states=[]
    for month,ii,jj in folds(d):
      jj=jj[(d.day.iloc[jj]>DEV_END).to_numpy()&primary(d).iloc[jj].to_numpy()]
      if not len(jj):continue
      for model,added in variants.items():
        for kind in ['return','risk']:
          ids=ii if kind=='return' else ii[np.isfinite(PH[ii])];cs=list(dict.fromkeys(BASE+added));X=d[cs].to_numpy(float);Y=d.y_return.to_numpy() if kind=='return' else d.y_risk.to_numpy()-PH;mu,res,st=fit_many(X[ids],Y[ids,None],d.i.iloc[ids].to_numpy(),X[jj]);bank=donor_quantiles(d,ids,res,jj);rs=[]
          for key in keys.iloc[jj].unique():
            pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ks=jj[pos];center=mu[pos,0];scale=np.ones(len(ks))
            if kind=='return':
              hist=ii[keys.iloc[ii].eq(key).to_numpy()];scale=np.clip(np.sqrt(np.exp(PH[ks])/np.mean(np.exp(d.y_risk.iloc[hist]))),.5,2.)
            else:center=center+PH[ks]
            rs.append(dict(cell=key,case_ids=ks,mu=center,scale=scale,residual_quantiles=bank[key][:,0]))
          rec=dict(month=month,model=model,target=kind,records=rs);save(f'laws/additional/{kind}-{model}-{month}.json',rec);out.append(recipe_scores(d,rec,kind,model));states.append(dict(month=month,model=model,target=kind,columns=cs,training_case_ids=ids,**st))
    scores=pd.concat(out,ignore_index=True);write('secondary/ADX-structure-scores.csv.gz',scores);save('secondary/ADX-structure-fits.json',states);summary=scores.groupby(['target','model','day'])[['brier','correct','qlike','crps']].mean().groupby(['target','model']).mean().reset_index();write('evidence/ADX-structure-summary.csv',summary)
    # At these5minute-aligned clocks, the next fully future5minute candle is exactly H5.
    five=d[d.horizon.eq(5)];starts=five.day.map(support.start_ns).to_numpy();aligned=((five.target_start_ns.to_numpy()-starts)//60_000_000_000)%5==0;assert aligned.all();save('audit/next-completed-bar-alias.json',dict(next_completed_bar='Next fully future5minute candle, issue to issue+5minutes',exactly_fixed_H5=bool(aligned.all()),cases=len(five),additional_independent_experiments=0,distinct_from='Elapsed-unreported1minute bridge and buffered-mark-to-end return',reason='All requested clocks and actual retained session starts lie on5minute grids; these two target definitions are identical here and are not counted twice.'))
    comparison=OUT/'evidence/complete-model-comparison.csv'
    if comparison.exists():
      old=read(comparison);extra=scores.groupby(['target','clock','horizon','model']).agg(n_dates=('day','nunique'),brier=('brier','mean'),accuracy=('correct','mean'),qlike=('qlike','mean'),crps=('crps','mean'),mae=('mean_ae','mean'),cover80=('cover80','mean'),cover90=('cover90','mean'),width90=('width90','mean'),logloss=('logloss','mean')).reset_index();write('evidence/complete-model-comparison.csv',pd.concat([old[~old.model.isin(variants)],extra],ignore_index=True))
    print('Secondary ADX/candle and dwell/retest heads completed',flush=True)
if __name__=='__main__':run()
