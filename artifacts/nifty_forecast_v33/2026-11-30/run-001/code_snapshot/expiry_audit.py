"""Live-next-session expiry reconstruction, preserved alongside lagged EOD front-state tests."""
from .database import option_book
from .extras import *
from .evaluate import block,ess

def main():
    save('secondary/nextlive-expiry-registration.json',dict(utc=now(),before_corrected_fits=True,reason='99previous-EODfront dates expire before next forecast. Laggedexpiredactivity is observable but not a currentliveconcentration.',scope='Source-quality correction/secondary sensitivity, not an independent new primary family',primary_preserved=True,hypothesis='Same fixedOI/volume head anddistanceIVcontrols, chooseminimumobservedexpiry>=nextcashsession; allfrompreviousEODarchive,next08:15release.',null_scope='Original99primaryselectionworlds remain conditional on original laggedEODfeatureconstruction; correctedsecondary cannot qualify from them.'))
    m=read(prior(25)/'database/daily-observations.csv',index_col=0);f=option_book(m,next_live=True);x,y=data('0855');old=read(OUT/'database/options-eod-features.csv');aud=[]
    for i in range(1,len(m)):
      d=m.index[i];priorrow=old[old.day.eq(m.index[i-1])].iloc[0];live=f.iloc[i-1];aud.append(dict(day=d,source_day=m.index[i-1],lagged_front_expiry=priorrow.expiry,next_live_expiry=live.expiry,old_expired=priorrow.expiry<d,live_valid=live.expiry>=d,release_ns=stamp(d,'08:15'),decision_ns=int(x.decision_ns.iloc[i])))
      for col in f.select_dtypes(include='number'):x.loc[i,col]=f[col].iloc[i-1]
      x.loc[i,'option_dte']=(pd.Timestamp(live.expiry)-pd.Timestamp(d)).days
    write('database/option-expiry-availability.csv',pd.DataFrame(aud));assert all(r['live_valid'] for r in aud)
    rows=[];base=columns(x,['iv'])+['call_peak_moneyness','put_peak_moneyness','option_dte'];base=list(dict.fromkeys(base));extra=[c for c in GROUPS['options'] if c not in base]
    for key in ['gap','daily','logrv','logrange']:
      for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
        for name,cols in [('nextlive_distance_IV',base),('nextlive_OI_increment',base+extra)]:
          z=one(x,y,i,key,cols);law,ii,st,mu,res=z;risk=key.startswith('log');sc=score(law,np.exp(y[key].iloc[i]) if risk else np.expm1(y[key].iloc[i]),i);rows.append(dict(day=x.day.iloc[i],target=key,model=name,segment=x.segment.iloc[i],primary_loss=(np.log(law.mean())-y[key].iloc[i])**2 if risk else sc['brier'],**sc))
    write('secondary/nextlive-options-increment.csv.gz',pd.DataFrame(rows));ctrl=read(OUT/'database/strike-nextlive-controls.csv');idx={d:i for i,d in enumerate(m.index)};rows=[]
    for r in ctrl.itertuples():
      i=idx[r.source_day]+1
      if i>=len(m):continue
      for kind,level in [('OI_peak',r.peak),('random_strike',r.random_strike),('round_number',r.round_level)]:
        if not np.isfinite(level) or (r.side=='CE' and level<=r.spot) or (r.side=='PE' and level>=r.spot):continue
        side=1 if r.side=='CE' else -1;touch=float(m.high.iloc[i]>=level) if side==1 else float(m.low.iloc[i]<=level);rows.append(dict(day=m.index[i],i=i,source_day=r.source_day,side=side,kind=kind,level=level,logdistance=abs(np.log(level/r.spot)),round_distance=abs(level/100-round(level/100)),dte=(pd.Timestamp(r.expiry)-pd.Timestamp(m.index[i])).days,touch=touch,iv=x.iv_prev.iloc[i],atr=x.price_atr.iloc[i],gift=x.gift_latest.iloc[i],call_hhi=x.call_hhi.iloc[i],put_hhi=x.put_hhi.iloc[i],oi_pc=x.oi_pc.iloc[i],vol_pc=x.vol_pc.iloc[i],near_share=x.call_near_share.iloc[i] if side==1 else x.put_near_share.iloc[i]))
    events=pd.DataFrame(rows);assert (events.dte>=0).all();out=[]
    for kind in events.kind.unique():
      a=events[events.kind.eq(kind)].sort_values(['i','side']).reset_index(drop=True);base=['side','logdistance','round_distance','dte','iv','atr','gift'];extra=['call_hhi','put_hhi','oi_pc','vol_pc','near_share']
      for r in a.itertuples():
        if r.day<=DEV_END:continue
        ii=np.flatnonzero(a.i.to_numpy()<r.i)[-504:]
        if len(ii)<80:continue
        for name,cols in [('distance_IV',base),('distance_IV_OI',base+extra)]:
          A=a[cols].to_numpy();p,st=logistic(A[ii],a.touch.to_numpy()[ii],A[r.Index]);out.append(dict(day=r.day,kind=kind,side=r.side,model=name,n_train=len(ii),probability=p,actual=r.touch,brier=(p-r.touch)**2,logdistance=r.logdistance))
    out=pd.DataFrame(out);write('secondary/nextlive-strike-events.csv.gz',events);write('secondary/nextlive-strike-scores.csv',out);write('evaluation/nextlive-strike-summary.csv',out.groupby(['kind','model']).agg(n=('brier','size'),brier=('brier','mean'),mean_distance=('logdistance','mean'),event_rate=('actual','mean')).reset_index());summary=[]
    for kind,g in out.groupby('kind'):
      a=g[g.model.eq('distance_IV_OI')];b=g[g.model.eq('distance_IV')];q=a.merge(b,on=['day','kind','side'],suffixes=('_a','_b'));q['gain']=q.brier_b-q.brier_a;d=q.groupby('day').gain.mean();row=dict(kind=kind,n_events=len(q),n_dates=len(d),gain=d.mean(),ESS=ess(d))
      for k in [5,10,21,42]:row[f'lower{k}'],row[f'upper{k}']=block(d,k)
      summary.append(row)
    write('evaluation/nextlive-strike-paired.csv',pd.DataFrame(summary));rr=[];a=read(OUT/'secondary/nextlive-options-increment.csv.gz')
    for key,g in a.groupby('target'):
      b=g[g.model.eq('nextlive_distance_IV')];v=g[g.model.eq('nextlive_OI_increment')];q=b.merge(v,on='day',suffixes=('_b','_a'));d=q.primary_loss_b-q.primary_loss_a;row=dict(target=key,n=len(q),baseline=q.primary_loss_b.mean(),candidate=q.primary_loss_a.mean(),gain=d.mean(),CRPS_gain=(q.crps_b-q.crps_a).mean())
      for k in [21,42]:row[f'lower{k}'],row[f'upper{k}']=block(d,k)
      rr.append(row)
    write('evaluation/nextlive-options-paired.csv',pd.DataFrame(rr));save('audit/expiry-correction.json',dict(utc=now(),lagged_EOD_expiry_rows=int((old.expiry==old.day).sum()),nextforecast_rows=len(aud),expired_old_nextforecast_rows=sum(t['old_expired'] for t in aud),corrected_all_nextlive=True,promotions=0,original_primary_is='Historical lastsession front-expiry activity; it cannot be presented as currentliveOI on expiration transitions.',corrected_secondary='Earliest archived expiry surviving forecastday; no newly fabricated chain or snapshot.',effect_on_primary_qualification='None: original primary family already fails strongerparents; correctedsecondary is research-exposed and not a newprimary promotion.'));print('Next-live-expiry audit and sensitivity completed',flush=True)
if __name__=='__main__':main()
