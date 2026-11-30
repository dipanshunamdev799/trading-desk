"""A joint lag/future OHLC scenario law, with close-grid risk and first-passage timing."""
from .scoring import *

def rv5(a):
    values=[];H=a.shape[-1]-1
    for j in range(5):
      q=a[...,j::5]
      if q.shape[-1]>=2:values.append(np.sum(np.diff(q,axis=-1)**2,axis=-1)*H/(5*(q.shape[-1]-1)))
    return np.mean(values,axis=0) if values else np.full(a.shape[:-1],np.nan)

def run():
    d=frame();keys=cells(d);index=read(OUT/'database/path-index.csv');flat=np.load(OUT/'database/future-close-paths.npz')['logs'];PH=np.load(OUT/'models/actual-HAR-mean.npz')['logmean'];mu=np.full(len(d),np.nan)
    for p in (OUT/'laws/actual').glob('return-control-*.json'):
      for r in json.loads(p.read_text())['records']:mu[r['case_ids']]=r['mu']
    quotes=np.load(prior(26)/'database/intraday-minute-quotes.npz');support=read(OUT/'database/minute-support.csv').set_index('day');bars={}
    for day in d.day.unique():
      s=support.loc[day];ids=np.flatnonzero((quotes['days']==day)&quotes['eligible']&~quotes['conflicting']);arr=np.full((int(s.expected_minutes),4),np.nan);pos=((quotes['start_utc_ns'][ids]-int(s.start_ns))//60_000_000_000).astype(int);ok=(pos>=0)&(pos<len(arr));arr[pos[ok]]=quotes['ohlc'][ids[ok]];bars[day]=arr
    profiles={};upper={};lower={};N=128;out=[];events=[];spec=[];examples=[];store=[];storeindex=[];actualrisk=[];coherence=[]
    def profile(case):
      if case not in profiles:
        r=d.iloc[case];o=int(index.offset.iloc[case]);n=int(index.length.iloc[case]);a=flat[o:o+n];start=int((int(r.target_start_ns)-int(support.loc[r.day,'start_ns']))//60_000_000_000);b=bars[r.day][start:start+int(r.duration)];base=r.start_price_label;h=np.log(b[:,1]/base);l=np.log(b[:,2]/base);profiles[case]=a;upper[case]=h;lower[case]=l
      return profiles[case],upper[case],lower[case]
    for month,ii,jj in folds(d):
      jj=jj[(d.day.iloc[jj]>DEV_END).to_numpy()&primary(d).iloc[jj].to_numpy()]
      for case in jj:
        r=d.iloc[case];hist=ii[keys.iloc[ii].eq(keys.iloc[case]).to_numpy()&d.duration.iloc[ii].eq(r.duration).to_numpy()&~d.special.iloc[ii].to_numpy()]
        if len(hist)<40:continue
        donors=hist[np.floor((np.arange(N)+.5)/N*len(hist)).astype(int)];pieces=[profile(int(k)) for k in donors];a=np.stack([p[0] for p in pieces]);h=np.stack([p[1] for p in pieces]);l=np.stack([p[2] for p in pieces]);lag=d.lag_log.iloc[donors].to_numpy();eff=r.duration/375;sc=float(np.clip(np.sqrt(np.exp(PH[case])*eff/np.mean(d.rv.iloc[hist])),.5,2));future_actual=profile(int(case))[0];raw=future_actual[:int(r.duration)+1];actualrisk.append(dict(case=case,day=r.day,clock=r.clock,horizon=r.horizon,rv1=r.rv,rv5_offset=rv5(raw[None,:])[0],observed_prefix_credit=0))
        for model,scale,center in [('historical_paths',1.,0.),('HAR_paths',sc,0.),('return_HAR_paths',sc,float(mu[case]*np.sqrt(eff)/100-sc*np.mean(d.fixed_log.iloc[hist])))]:
          clock=np.linspace(0,1,a.shape[1]);z=a*scale+center*clock[None,:];zg=z[:,:int(r.duration)+1];u=np.maximum(h*scale+center*np.arange(1,int(r.duration)+1)[None,:]/r.duration,np.maximum(zg[:,:-1],zg[:,1:]));lo=np.minimum(l*scale+center*np.arange(1,int(r.duration)+1)[None,:]/r.duration,np.minimum(zg[:,:-1],zg[:,1:]));hi=np.maximum(u.max(axis=1),z[:,-1]);low=np.minimum(lo.min(axis=1),z[:,-1]);rtn=np.expm1(z[:,-1]);var=(np.diff(zg,axis=1)**2).sum(axis=1);range_=hi-low;dd=np.max(np.maximum.accumulate(z,axis=1)-z,axis=1);up=np.max(z-np.minimum.accumulate(z,axis=1),axis=1);laglaw=lag*scale;buffered=np.expm1(laglaw+z[:,-1]);qv5=rv5(zg);trend=(abs(z[:,-1])/np.maximum(range_,1e-12)>=.65)&(abs(rtn)>=.0025);rbound=abs(z[:,-1])/np.maximum(range_,1e-12)<=.25;reversal=(z[:,z.shape[1]//2]*(z[:,-1]-z[:,z.shape[1]//2])<0)&(abs(np.expm1(z[:,z.shape[1]//2]))>=.0025)
          for target_,atoms,truth in [('return',rtn,np.expm1(r.fixed_log)),('risk',var,r.rv),('range',range_,r.range),('drawdown',dd,r.drawdown),('upward',up,r.upward),('buffered',buffered,np.expm1(r.buffered_log)),('rv5_offset',qv5,actualrisk[-1]['rv5_offset'])]:
            s=metrics(atoms[None,:],[truth],target_ in ['risk','rv5_offset'])
            if target_ in ['range','drawdown','upward']:s={k:v for k,v in s.items() if k in ['mean','actual','crps','mean_ae','mean_se','median_ae','pit','cover80','cover90','width80','width90']}
            out.append(dict(case=case,day=r.day,clock=r.clock,horizon=r.horizon,model=model,target=target_,**{k:float(v[0]) for k,v in s.items()}))
          for name,prob,truth in [('trend',trend.mean(),r.trend),('range_bound',rbound.mean(),r.range_bound),('reversal',reversal.mean(),r.reversal)]:events.append(dict(case=case,day=r.day,clock=r.clock,horizon=r.horizon,model=model,event=name,probability=prob,actual=truth,brier=(prob-truth)**2))
          for t in [.0025,.005,.0075]:
            for name,prob,truth in [('magnitude',np.mean(abs(rtn)>=t),float(abs(np.expm1(r.fixed_log))>=t)),('sign_neutral_magnitude',.5*np.mean(abs(np.expm1(z[:,-1]))>=t)+.5*np.mean(abs(np.expm1(-z[:,-1]))>=t),float(abs(np.expm1(r.fixed_log))>=t)),('up',np.mean(np.expm1(hi)>=t),r[f'up{t}']),('down',np.mean(np.expm1(low)<=-t),r[f'down{t}'])]:
              events.append(dict(case=case,day=r.day,clock=r.clock,horizon=r.horizon,model=model,event=name+str(t),probability=prob,actual=truth,brier=(prob-truth)**2))
          atoms=np.c_[laglaw,z[:,-1],hi,low,var,range_,dd,up,qv5];store.append(atoms);storeindex.append(dict(case=case,model=model,scenario_start=(len(store)-1)*N,donors=donors,scale=scale,drift=center,official_reconciliation_tail=bool(r.horizon==0)));coherence.append(dict(case=case,model=model,n_scenarios=N,nonpositive_variance=int((var<=0).sum()),high_below_end=int((hi<np.maximum(0,z[:,-1])-1e-12).sum()),low_above_end=int((low>np.minimum(0,z[:,-1])+1e-12).sum()),compound_error=float(np.max(abs(np.log1p(buffered)-(laglaw+z[:,-1]))))))
          # Fixed known levels: condition on whether the buffered observed prefix already touched.
          if model=='return_HAR_paths':
            for levelname in ['prev_high','prev_low','OR15_high','OR15_low','random_past','round_up','round_down']:
              dist=d.get('dist_'+levelname,pd.Series(np.nan,index=d.index)).iloc[case];atr=d.price_atr.iloc[case]
              if not np.isfinite(dist*atr):continue
              relative=-dist*atr;side=1 if relative>0 else -1;pred=laglaw[:,None]+(u if side==1 else lo);hits=pred>=relative if side==1 else pred<=relative;anyhit=hits.any(axis=1);first=np.where(anyhit,hits.argmax(axis=1)+1,r.duration+1);pastbars=bars[r.day][:int(d.elapsed.iloc[case])];level=r.mark*np.exp(relative);observed_hit=bool(np.nanmax(pastbars[:,1])>=level) if side==1 else bool(np.nanmin(pastbars[:,2])<=level);survived=False if observed_hit else (True if r.prefix_complete else None);truth=float(r.mark*np.exp(r.lag_log+float(r.high_log))>=level) if side==1 else float(r.mark*np.exp(r.lag_log+float(r.low_log))<=level);events.append(dict(case=case,day=r.day,clock=r.clock,horizon=r.horizon,model=model,event='known_level_'+levelname,probability=anyhit.mean(),actual=truth,brier=(anyhit.mean()-truth)**2,survived_buffered_prefix=survived,unobserved_one_minute_bridge=True,median_first_hit_or_censor=float(np.median(first))))
          if model=='return_HAR_paths' and len(examples)<6:examples.append(dict(case=int(case),day=r.day,clock=r.clock,horizon=int(r.horizon),mark=float(r.mark),donors=donors[:8],log_close_paths=z[:8],lag=laglaw[:8],upper=u[:8],lower=lo[:8]))
        spec.append(dict(case=int(case),training_cases=hist,donors=donors))
      print('Joint future path laws',month,flush=True)
    write('paths/scores.csv.gz',pd.DataFrame(out));write('paths/events.csv.gz',pd.DataFrame(events));write('paths/actual-risk-sensitivity.csv',pd.DataFrame(actualrisk));write('paths/coherence.csv.gz',pd.DataFrame(coherence));save('paths/recipes.json',storeindex);save('paths/fits.json',spec);save('paths/examples.json',examples);np.savez_compressed(target('paths/scenarios.npz'),atoms=np.concatenate(store),columns=np.array(['lag_log','future_log_return','high_log','low_log','rv1','range','drawdown','upward','rv5_offset']));save('paths/receipt.json',dict(scenarios_per_law=N,case_count=len(spec),total_laws=len(store),source='Paired prior-date same-clock/H/duration donor minute OHLC and close profiles. Monthly frozen training. No observed future starting price enters inputs.',risk='QV1 from strictly future cash minute close increments. Official reconciliation return tail is separate and excluded from QV1/QV5. Five-offset QV5 rescales each valid truncated offset by H/(5*Nincrements); not the V27 total-QV target.',known_levels='Known-level future events start at forecast issue. Survived prefix is only observable to buffered mark; one unobserved elapsed minute is explicitly marginalized. No claim of true-issue-time survival. Touch ordering within a minute is unavailable.',primary_status='Secondary coherent-law diagnostics, not extra primary significance candidates'))
if __name__=='__main__':run()
