"""Registered secondary mechanism, ablation and strike controls. No new primary choices."""
from .models import *

def mechanism():
    assert not (OUT/'secondary/remaining-and-nextsession.csv.gz').exists()
    save('secondary/registration.json',dict(utc=now(),status='Secondary/exploratory; never used to nominate primary candidates',tests=['native intraday domestic residuals','native datedbasket breadth','locked08:55 opening surprise','same-session unknownsuffix vs nextfullsession','five-session addedfeature delay','past-row timing randomization','selectedgroup removal','126vs252history','strike OI beyondIVdistance/roundnumber andrandomizedstrike controls'],clocks=INTRA,labels='Future next-session maturity nextdate18:00; no2027; no current/future label fit',intraday_1005='Only NIFTY minute price supports10:05; no invented domestic/breadth snapshot.'))
    old=read(prior(17)/'intraday-feature-panel.csv.gz');pan=read(OUT/'database/panel.csv.gz');targets=read(OUT/'database/targets.csv');rows=[];coverage=[]
    for c in INTRA:
      x=pan[pan.clock.eq(c)].sort_values('i').reset_index(drop=True);y=yframe(x,targets);s=old[old.cutoff.eq(clock_time(c))].set_index('day').reindex(x.day).reset_index()
      # Native snapshot metadata from the prior source contract; all are already latency guarded.
      for col in ['native_bank_rel','native_finance_rel','native_it_rel','native_auto_rel','stock_above_open','stock_dispersion','stock_breadth_last5','stock_breadth_last15']:
        x['extra_'+col]=s[col].to_numpy() if col in s else np.nan
      fresh=s.feature_last_bar.notna().to_numpy(copy=True) if 'feature_last_bar' in s else np.zeros(len(x),bool)
      if 'feature_last_bar' in s:
        known=pd.to_datetime(s.feature_last_bar,utc=True,errors='coerce').dt.as_unit('ns').astype('int64').to_numpy();fresh&=known<=x.decision_ns.to_numpy()-60_000_000_000
      x.loc[~fresh,[q for q in x if q.startswith('extra_')]]=np.nan
      pre=pan[pan.clock.eq('0855')].sort_values('i');x['extra_open_surprise']=x.observed_gap-(pre.gift_latest.to_numpy()+.85*pre.gift_past_bias.to_numpy())
      for key in ['daily','logrv']:
        y['next_'+key]=targets[key].shift(-1)
      y['next_maturity']=targets.mature_ns.shift(-1)
      sets=dict(control=columns(x),native_domestic=columns(x)+['extra_'+z for z in ['native_bank_rel','native_finance_rel','native_it_rel','native_auto_rel']],native_breadth=columns(x)+['extra_'+z for z in ['stock_above_open','stock_dispersion','stock_breadth_last5','stock_breadth_last15']],open_surprise=columns(x)+['extra_open_surprise'])
      coverage.append(dict(clock=c,sessions=int(x.eligible.sum()),authentic_native_snapshot=int(fresh.sum()),new_breadth_snapshot_fabricated=False))
      for key in ['remaining','suffix_logrv','next_daily','next_logrv']:
        yy=y.copy()
        if key.startswith('next'):yy.mature_ns=yy.next_maturity.fillna(np.iinfo('int64').max)
        risk='logrv' in key
        for i in np.flatnonzero(x.eligible&np.isfinite(yy[key])&x.day.gt(DEV_END)):
          for name,cols in sets.items():
            if name.startswith('native') and not fresh[i]:continue
            z=one(x,yy,i,key,cols)
            if z is None:continue
            law,ii,st,mu,res=z;actual=np.exp(yy[key].iloc[i]) if risk else np.expm1(yy[key].iloc[i]);sc=score(law,actual,i);rows.append(dict(day=x.day.iloc[i],clock=c,target=key,model=name,n_train=len(ii),last_label_ns=int(yy.mature_ns.iloc[ii].max()),decision_ns=int(x.decision_ns.iloc[i]),segment=x.segment.iloc[i],**sc))
      print('Secondary suffix/nextfullsession',c,flush=True)
    write('secondary/remaining-and-nextsession.csv.gz',pd.DataFrame(rows));write('secondary/native-coverage.csv',pd.DataFrame(coverage))
    x,y=data('0855');reg=json.loads((OUT/'candidate-registration.json').read_text());rows=[]
    for key in TARGETS:
      groups=reg['nominated'][key];allcols=columns(x,groups);added=[k for k in allcols if k not in columns(x)];rng=np.random.default_rng(SEED);oldrows=np.array([rng.integers(0,i) if i else 0 for i in range(len(x))]);variants={'selected':(x,allcols,252),'history126':(x,allcols,126)}
      for name in ['delay5','timing_randomized']:
        f=x.copy()
        for col in added:f[col]=x[col].shift(5) if name=='delay5' else x[col].to_numpy()[oldrows]
        variants[name]=(f,allcols,252)
      for g in groups:variants['remove_'+g]=(x,columns(x,[h for h in groups if h!=g]),252)
      for name,(f,cols,window) in variants.items():
        for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
          z=one(f,y,i,key,cols,window=window)
          if z is None:continue
          law,ii,st,mu,res=z;risk=key.startswith('log');actual=np.exp(y[key].iloc[i]) if risk else np.expm1(y[key].iloc[i]);sc=score(law,actual,i);rows.append(dict(day=x.day.iloc[i],clock='0855',target=key,model=name,segment=x.segment.iloc[i],n_train=len(ii),complete_case=bool(x.reindex(columns=allcols).iloc[i].notna().all()),primary_loss=(np.log(law.mean())-y[key].iloc[i])**2 if risk else sc['brier'],**sc))
    write('secondary/ablations-and-placebos.csv.gz',pd.DataFrame(rows));print('Ablation/delay/timing/history sensitivities completed',flush=True)

def logistic(A,y,b):
    st=scaler(A);X=design(A,st);T=design(b,st);coef=np.zeros(X.shape[1]);coef[0]=logit(np.clip(y.mean(),.02,.98));reg=np.diag([.5]+[85.]*(X.shape[1]-1))
    for _ in range(12):
      p=expit(X@coef);coef-=np.linalg.solve((X.T*np.maximum(p*(1-p),1e-5))@X+reg,X.T@(p-y)+reg@coef)
    return float(expit(T@coef)),dict(coef=coef,active=st[0])

def strikes():
    pan=read(OUT/'database/panel.csv.gz');x=pan[pan.clock.eq('0855')].sort_values('i').reset_index(drop=True);y=read(OUT/'database/targets.csv');m=read(prior(25)/'database/daily-observations.csv',index_col=0);ctrl=read(OUT/'database/strike-controls.csv');idx={d:i for i,d in enumerate(m.index)};rows=[];rng=np.random.default_rng(SEED+6)
    # All strike controls come from the same genuine EOD chain and are available only nextsession08:15.
    for r in ctrl.itertuples():
      j=idx[r.source_day];i=j+1
      if i>=len(m):continue
      for kind,level in [('OI_peak',r.peak),('random_strike',r.random_strike),('round_number',r.round_level)]:
        if not np.isfinite(level) or (r.side=='CE' and level<=r.spot) or (r.side=='PE' and level>=r.spot):continue
        side=1 if r.side=='CE' else -1;touch=float(m.high.iloc[i]>=level) if side==1 else float(m.low.iloc[i]<=level)
        rows.append(dict(day=m.index[i],i=i,source_day=r.source_day,side=side,kind=kind,level=level,logdistance=abs(np.log(level/r.spot)),round_distance=abs(level/100-round(level/100)),dte=(pd.Timestamp(r.expiry)-pd.Timestamp(m.index[i])).days,touch=touch,iv=x.iv_prev.iloc[i],atr=x.price_atr.iloc[i],gift=x.gift_latest.iloc[i],call_hhi=x.call_hhi.iloc[i],put_hhi=x.put_hhi.iloc[i],oi_pc=x.oi_pc.iloc[i],vol_pc=x.vol_pc.iloc[i],near_share=x.call_near_share.iloc[i] if side==1 else x.put_near_share.iloc[i]))
    events=pd.DataFrame(rows);out=[]
    for kind in events.kind.unique():
      a=events[events.kind.eq(kind)].sort_values(['i','side']).reset_index(drop=True);base=['side','logdistance','round_distance','dte','iv','atr','gift'];extra=['call_hhi','put_hhi','oi_pc','vol_pc','near_share']
      for r in a.itertuples():
        if r.day<=DEV_END:continue
        ii=np.flatnonzero(a.i.to_numpy()<r.i)[-504:]
        if len(ii)<80:continue
        for name,cols in [('distance_IV',base),('distance_IV_OI',base+extra)]:
          A=a[cols].to_numpy();p,st=logistic(A[ii],a.touch.to_numpy()[ii],A[r.Index]);out.append(dict(day=r.day,kind=kind,side=r.side,model=name,n_train=len(ii),probability=p,actual=r.touch,brier=(p-r.touch)**2,logdistance=r.logdistance))
    write('secondary/strike-event-database.csv.gz',events);write('secondary/strike-controls-scores.csv',pd.DataFrame(out))
    # Beyond price, IV and strike-distance controls on actual daily direction/risk targets.
    rows=[];base=columns(x,['iv'])+['call_peak_moneyness','put_peak_moneyness','option_dte'];extra=[c for c in GROUPS['options'] if c not in base];random=x.copy()
    for i in range(1,len(x)):
      j=int(rng.integers(0,i))
      for col in extra:random.loc[i,col]=x.loc[j,col]
    for key in ['gap','daily','logrange','logrv']:
      for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
        for name,frame,cols in [('price_IV_distance',x,base),('OI_increment',x,base+extra),('past_random_OI',random,base+extra)]:
          z=one(frame,y,i,key,list(dict.fromkeys(cols)))
          if z is None:continue
          law,ii,st,mu,res=z;risk=key.startswith('log');sc=score(law,np.exp(y[key].iloc[i]) if risk else np.expm1(y[key].iloc[i]),i);rows.append(dict(day=x.day.iloc[i],target=key,model=name,segment=x.segment.iloc[i],primary_loss=(np.log(law.mean())-y[key].iloc[i])**2 if risk else sc['brier'],**sc))
    write('secondary/options-increment.csv.gz',pd.DataFrame(rows));print('Strike/distance/round/random controls completed',flush=True)

if __name__=='__main__':
    import sys;strikes() if len(sys.argv)>1 and sys.argv[1]=='strikes' else mechanism()
