"""Explicit structural and daily controls; all are secondary, with no primary rank reuse."""
from .secondary import *

def structural():
    d=frame();daily=read(prior(25)/'database/daily-observations.csv',index_col=0);week=pd.to_datetime(daily.index).to_period('W-SUN');weeklevels={}
    for i,day in enumerate(daily.index):
      prev=np.flatnonzero(week<week[i]);prev=prev[week[prev]==week[prev[-1]]] if len(prev) else prev;weeklevels[day]=(daily.high.iloc[prev].max(),daily.low.iloc[prev].min()) if len(prev) else (np.nan,np.nan)
    for tag,k in [('high',0),('low',1)]:d['dist_calendar_week_'+tag]=np.log(d.mark/d.day.map({day:v[k] for day,v in weeklevels.items()}))/d.price_atr.clip(lower=1e-6)
    snap=read(OUT/'database/native-stock-snapshots.csv.gz');snap=snap[snap.sector.eq('native')].pivot(index=['day','clock'],columns='symbol',values='ret_open');idx=pd.MultiIndex.from_frame(d[['day','clock']]);rawcols=[]
    for c in ['bank','finance','it','auto']:
      col='raw_sector_'+c;d[col]=snap.reindex(idx)[c].to_numpy();rawcols.append(col)
    variants={'calendar_week_structure':['dist_calendar_week_high','dist_calendar_week_low','dist_prev_close','dist_pivot'], 'structure_distance_only':['dist_prev_high','dist_prev_low','dist_week_high','dist_week_low','dist_OR15_high','dist_OR15_low','dist_confirmed_high'], 'structure_random_levels':['dist_random_past','break_random_past','reject_random_past','near_random_past'], 'domestic_raw_contemporary':rawcols+['basket_above','basket_dispersion','basket_last5','basket_last15'], 'domestic_previous_daily':[c for c in d if c.startswith('dom_') and (c.endswith('_r5') or c in ['dom_niftybank','dom_niftyfinancialservices','dom_niftyit','dom_niftyauto','dom_niftymetal'])]}
    PH=np.load(OUT/'models/actual-HAR-mean.npz')['logmean'];keys=cells(d);out=[];states=[]
    for month,ii,jj in folds(d):
      jj=jj[(d.day.iloc[jj]>DEV_END).to_numpy()&primary(d).iloc[jj].to_numpy()]
      if not len(jj):continue
      for model,added in variants.items():
        for kind in ['return','risk']:
          ids=ii if kind=='return' else ii[np.isfinite(PH[ii])]
          if len(np.unique(d.i.iloc[ids]))<40:continue
          cols=list(dict.fromkeys(BASE+added));X=d[cols].to_numpy(float);Y=d.y_return.to_numpy() if kind=='return' else d.y_risk.to_numpy()-PH;mu,res,st=fit_many(X[ids],Y[ids,None],d.i.iloc[ids].to_numpy(),X[jj]);bank=donor_quantiles(d,ids,res,jj);records=[]
          for key in keys.iloc[jj].unique():
            pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ks=jj[pos];center=mu[pos,0];scale=np.ones(len(ks))
            if kind=='return':
              hist=ii[keys.iloc[ii].eq(key).to_numpy()];scale=np.clip(np.sqrt(np.exp(PH[ks])/np.mean(np.exp(d.y_risk.iloc[hist]))),.5,2.)
            else:center=center+PH[ks]
            records.append(dict(cell=key,case_ids=ks,mu=center,scale=scale,residual_quantiles=bank[key][:,0]))
          rec=dict(month=month,model=model,target=kind,records=records);save(f'laws/supplement/{kind}-{model}-{month}.json',rec);out.append(recipe_scores(d,rec,kind,model));states.append(dict(month=month,model=model,target=kind,columns=cols,training_case_ids=ids,**st))
    write('secondary/structural-controls.csv.gz',pd.concat(out,ignore_index=True));save('secondary/structural-fits.json',states);write('secondary/calendar-week-levels.csv',pd.DataFrame([dict(day=k,previous_completed_week_high=v[0],previous_completed_week_low=v[1]) for k,v in weeklevels.items()]));save('secondary/structural-receipt.json',dict(role='Exploratory strong controls; cannot qualify through primary ranks',primary_week_features='Rolling preceding5sessions, as actually constructed. Calendar previous-completed-week control supplied separately and explicitly named.',domestic='Raw contemporaneous sector return uses exactly same buffered native snapshot, compared with past-beta NIFTY residual. Daily carryover includes METAL/NEXT50/mid/small where authentic daily history exists; no intraday quotes invented.'))
    print('Calendar-week, random-level, raw-sector and daily-domestic controls completed',flush=True)

def daily_risk():
    x=read(V33/'database/panel.csv.gz');x=x[x.clock.eq('0855')].sort_values('i').reset_index(drop=True);y=read(V33/'database/targets.csv');mem=read(OUT/'database/seven-session-memory.csv').set_index('day');x=x.merge(mem,on='day',how='left',validate='one_to_one');old=read(V33/'models/core-scores.csv.gz');targetkey='logrv';parent=old[old.clock.eq('0855')&old.target.eq(targetkey)&old.model.eq('HAR')]
    if not len(parent):
      # Some protected reference is named in risk-reference rather than core score table.
      parent=read(V33/'models/risk-reference-scores.csv.gz');parent=parent[parent.clock.eq('0855')&parent.target.eq(targetkey)&parent.model.eq('HAR')]
    basecols=['price_r1','price_r5','price_r21','price_logsig','gift_latest','gift_cash_basis','gift_past_bias','hf_logrv','hf_logrv5','hf_logrv21','iv_prev'];sets={'risk_price_GIFT_IV':basecols,**{s:basecols+[k for k in x if k.startswith('mem_'+s+'_')] for s in ['equal','linear','exponential','volnorm','reliability']}};Y=y[targetkey].to_numpy();out=[];states=[];laws=[]
    for r in parent[parent.day.gt(DEV_END)].itertuples():
      i=int(x.index[x.day.eq(r.day)][0]);ii=np.flatnonzero((np.arange(len(x))<i)&(y.mature_ns.to_numpy()<x.decision_ns.iloc[i])&np.isfinite(Y))[-252:]
      for name,cs in sets.items():
        X=x[cs].to_numpy(float);mu,res,st=fit_many(X[ii],Y[ii,None],y.i.to_numpy()[ii],X[i:i+1]);a=np.exp(mu[0,0]+np.quantile(res[:,0],Q));m=metrics(a[None,:],[np.exp(Y[i])],True);out.append(dict(day=r.day,model=name,protected_HAR_qlike=r.qlike,**{k:float(v[0]) for k,v in m.items()}));laws.append(a);states.append(dict(day=r.day,model=name,columns=cs,training=ii,**st))
    write('secondary/daily-risk.csv',pd.DataFrame(out));save('secondary/daily-risk-fits.json',states);np.savez_compressed(target('secondary/daily-risk-laws.npz'),atoms=np.stack(laws));print('Premarket daily RTHRV5 controls completed',len(out),flush=True)

if __name__=='__main__':
    import sys
    structural() if sys.argv[1]=='structure' else daily_risk()
