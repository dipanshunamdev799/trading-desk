"""One joint law per issue: valid candles, paired gap/suffix donors, authentic close-grid shapes.

Minute shape warps are simulated scenarios, not invented historical ticks. Official extrema are
geometry envelopes; no within-minute high/low order is asserted. Drawdown is close-grid only.
"""
from .models import *

def rv5(logs):
    # Same five edge-completed offsets as V27, excluding separate official-close reconciliation.
    B=logs.shape[-1]-1;out=[]
    for offset in range(5):
      ix=sorted(set([0]+list(range(offset,B+1,5))+[B]));r=np.diff(logs[...,ix],axis=-1);out.append(np.sum(r*r,axis=-1))
    return np.mean(out,axis=0)

def running_excursions(path):
    return np.max(np.maximum.accumulate(path,axis=-1)-path,axis=-1),np.max(path-np.minimum.accumulate(path,axis=-1),axis=-1)

def actuals(x,y,i,path,m):
    prev=m.previous_close.iloc[i];op=m.open.iloc[i];cl=m.close.iloc[i];lo=m.low.iloc[i];hi=m.high.iloc[i];p=path;cashlog=np.log(np.r_[op,p[0,0],p[:,3],cl]/prev);dd,up=running_excursions(cashlog[None,:]);k=int(x.prefix_n.iloc[i]);mark=x.mark.iloc[i];rem=np.log(cl/mark) if k else np.log(cl/op)
    out=dict(gap=np.expm1(y.gap.iloc[i]),regular=np.expm1(y.regular.iloc[i]),daily=np.expm1(y.daily.iloc[i]),remaining=np.expm1(rem),high_prev=hi/prev-1,low_prev=lo/prev-1,high_open=hi/op-1,low_open=lo/op-1,range=np.log(hi/lo),rv5=y.rv5.iloc[i],overnight_variance=y.gap.iloc[i]**2,absolute_daily=abs(np.expm1(y.daily.iloc[i])),squared_daily=np.expm1(y.daily.iloc[i])**2,drawdown=float(dd[0]),upward=float(up[0]),trend=y.trend.iloc[i],range_bound=y.range_bound.iloc[i],reversal=y.reversal.iloc[i],gap_continuation=y.gap_continuation.iloc[i],gap_reversal=y.gap_reversal.iloc[i])
    out['realized_vol']=np.sqrt(252*out['rv5'])
    if not k:out.pop('remaining') # D4 exists only when a current buffered cash mark is known
    if k:
      suffix=np.log(np.r_[mark,p[k:,3],cl]/mark);sd,su=running_excursions(suffix[None,:]);out.update(suffix_high=np.expm1(x.suffix_high.iloc[i]),suffix_low=np.expm1(x.suffix_low.iloc[i]),suffix_rv=np.exp(x.suffix_logrv.iloc[i]),suffix_drawdown=float(sd[0]),suffix_upward=float(su[0]))
    return out

def simulate(x,y,i,model,m,pbook,n=256):
    intra=x.clock.iloc[0] in INTRA;key='remaining' if intra else 'regular';rvkey='suffix_logrv' if intra else 'logrv';reg=json.loads((OUT/'candidate-registration.json').read_text());groups=reg['nominated'];base=columns(x);cols=columns(x,groups['regular']) if model=='selected_joint' else base
    train=indices(x,y,i,key);train=np.array([j for j in train if x.day.iloc[j] in pbook and np.isfinite(y.gap.iloc[j])]);train=train[np.isfinite(y[key].iloc[train])]
    if len(train)<MIN_TRAIN:return None
    sample=np.floor((np.arange(n)+.5)/n*len(train)).astype(int);donor=train[sample];d=m.iloc[donor];p=np.stack([pbook[x.day.iloc[j]] for j in donor]);oldr=y.regular.iloc[donor].to_numpy();oldg=y.gap.iloc[donor].to_numpy();k=int(x.prefix_n.iloc[i]);histmodel=model in ['historical_joint','prefix_only'];states={}
    def resid(head,cs):
      z=one(x,y,i,head,cs);law,ii,st,mu,res=z;mapping=dict(zip(ii,res));return mu,np.array([mapping[j] for j in donor]),st
    if histmodel:mu=0.;rr=y[key].iloc[donor].to_numpy();g=oldg.copy();scale=1.
    else:
      mu,res,st=resid(key,cols);states['location']=st
      rz=one(x,y,i,rvkey,columns(x,groups['logrv']) if model=='selected_joint' else base);pred=float(rz[0].mean());rvbase=np.exp(y[rvkey].iloc[train]).mean();scale=float(np.clip(np.sqrt(pred/max(rvbase,1e-12)),.5,2.));rr=mu+scale*res
      if intra:g=np.full(n,x.observed_gap.iloc[i])
      else:
        gm,gr,gst=resid('gap',columns(x,groups['gap']) if model=='selected_joint' else base);g=gm+gr;states['gap']=gst
    logs=np.log(np.concatenate([p[:,0,0,None],p[:,:,3]],axis=1)/d.open.to_numpy()[:,None]);logs=np.c_[logs,oldr] # 376cash-grid points plus separate official close
    prev=float(m.previous_close.iloc[i]);actualop=float(m.open.iloc[i]);actualp=pbook[x.day.iloc[i]]
    if intra:
      mark=float(x.mark.iloc[i]);histrem=oldr-logs[:,k];tau=np.linspace(0,1,logs.shape[1]-k);suffix=scale*(logs[:,k:]-logs[:,k,None]-histrem[:,None]*tau)+rr[:,None]*tau
      currentprefix=np.log(np.r_[actualp[0,0],actualp[:k,3]]/prev);allpath=np.c_[np.broadcast_to(currentprefix[:-1],(n,k)),np.log(mark/prev)+suffix]
      op=np.full(n,np.log(actualop/prev));close=np.log(mark/prev)+rr
      oldhi=np.log(np.maximum(np.maximum(p[:,k:,1].max(axis=1),d.close.to_numpy()),p[:,k-1,3])/p[:,k-1,3]);oldlo=np.log(np.minimum(np.minimum(p[:,k:,2].min(axis=1),d.close.to_numpy()),p[:,k-1,3])/p[:,k-1,3]);u=np.maximum(oldhi-np.maximum(histrem,0),0);l=np.maximum(np.minimum(histrem,0)-oldlo,0)
      sh=np.maximum(suffix.max(axis=1),np.maximum(rr,0)+scale*u);sl=np.minimum(suffix.min(axis=1),np.minimum(rr,0)-scale*l)
      high=np.maximum(np.log(x.prefix_high.iloc[i]/prev),np.log(mark/prev)+sh);low=np.minimum(np.log(x.prefix_low.iloc[i]/prev),np.log(mark/prev)+sl)
    else:
      tau=np.linspace(0,1,logs.shape[1]);allpath=g[:,None]+scale*(logs-oldr[:,None]*tau)+rr[:,None]*tau;op=g;close=g+rr
      u=np.maximum(np.log(d.high.to_numpy()/np.maximum(d.open.to_numpy(),d.close.to_numpy())),0);l=np.maximum(np.log(np.minimum(d.open.to_numpy(),d.close.to_numpy())/d.low.to_numpy()),0)
      high=np.maximum(allpath.max(axis=1),g+np.maximum(rr,0)+scale*u);low=np.minimum(allpath.min(axis=1),g+np.minimum(rr,0)-scale*l)
    high=np.maximum(high,np.maximum(op,close));low=np.minimum(low,np.minimum(op,close));cash=allpath[:,:-1];rth=close-op;daily=close;ran=high-low;dd,up=running_excursions(np.c_[op,allpath]);var=rv5(cash)
    firsthour=cash[:,60]-op;endminus=close-cash[:,60];out=dict(open_log=op,high_log=high,low_log=low,close_log=close,gap=np.expm1(op),regular=np.expm1(rth),daily=np.expm1(daily),remaining=np.expm1(rr),high_prev=np.expm1(high),low_prev=np.expm1(low),high_open=np.expm1(high-op),low_open=np.expm1(low-op),range=ran,rv5=var,overnight_variance=op*op,absolute_daily=np.abs(np.expm1(daily)),squared_daily=np.expm1(daily)**2,drawdown=dd,upward=up,trend=((np.abs(rth)/np.maximum(ran,1e-12)>=.65)&(np.abs(np.expm1(rth))>=.0025)).astype(float),range_bound=(np.abs(rth)/np.maximum(ran,1e-12)<=.25).astype(float),reversal=((firsthour*endminus<0)&(np.abs(np.expm1(firsthour))>=.0025)).astype(float),gap_continuation=(op*rth>0).astype(float),gap_reversal=(op*rth<0).astype(float))
    out['realized_vol']=np.sqrt(252*var)
    if intra:
      sd,su=running_excursions(suffix);out.update(suffix_high=np.expm1(sh),suffix_low=np.expm1(sl),suffix_rv=np.sum(np.diff(suffix[:,:-1],axis=1)**2,axis=1),suffix_drawdown=sd,suffix_upward=su)
    else:
      out.update({key:np.full(n,np.nan) for key in ['remaining','suffix_high','suffix_low','suffix_rv','suffix_drawdown','suffix_upward']})
    return out,dict(donors=donor,scale=scale,model=model,n=n,remaining_location=mu,states=states,close_grid=allpath)

def run():
    assert not (OUT/'scenarios/scores.csv.gz').exists();pan=read(OUT/'database/panel.csv.gz');targets=read(OUT/'database/targets.csv');m=read(prior(25)/'database/daily-observations.csv',index_col=0);z=np.load(OUT/'database/authentic-minute-paths.npz');pbook=dict(zip(z['days'],z['ohlc']));rows=[];events=[];index=[];store=[];recipes=[];examples=[];cols=None
    save('scenarios/registration.json',dict(utc=now(),before_joint_scoring=True,n_scenarios=256,models=['historical_joint_or_prefix_only','control_joint','selected_joint'],clocks=CORE,drawdown='Close-grid drawdown, including official opening and closing reconciliation; bar-extrema bounds in source panel excluded from this metric. No withinminute highloworder assumption.',variance='RV5 edge-completed offset average of warped minuteclose grid; official closing reconciliation excluded. Intraday suffixrisk1m separate. Geometric envelopes use official daily/extrema donor data; envelopes not time-ordered.',qualification='Joint scenario results secondary confirmations only; cannot qualify a primary failure.',convergence='Six deterministic dates at clocks0855/1020/1500 compare128/256/512/1024 donor atoms and exactseeded law moments.'))
    for c in CORE:
      x=pan[pan.clock.eq(c)].sort_values('i').reset_index(drop=True);y=yframe(x,targets);intra=c in INTRA
      for i in np.flatnonzero(x.eligible&x.day.isin(pbook)):
        act=actuals(x,y,i,pbook[x.day.iloc[i]],m)
        for model in [('prefix_only' if intra else 'historical_joint'),'control_joint','selected_joint']:
          res=simulate(x,y,i,model,m,pbook)
          if res is None:continue
          law,rec=res;cols=list(law);a=np.stack([law[k] for k in cols],axis=1);lawid=len(store);store.append(a);index.append(dict(law=lawid,day=x.day.iloc[i],i=i,clock=c,model=model,segment=x.segment.iloc[i],n=256));rec.pop('close_grid');recipes.append(dict(law=lawid,day=x.day.iloc[i],clock=c,**rec))
          assert (law['high_log']>=np.maximum(law['open_log'],law['close_log'])).all() and (law['low_log']<=np.minimum(law['open_log'],law['close_log'])).all()
          assert np.max(np.abs((1+law['daily'])-(1+law['gap'])*(1+law['regular'])))<1e-12
          for key,actual in act.items():
            if key not in law or not np.isfinite(actual):continue
            if key in ['trend','range_bound','reversal','gap_continuation','gap_reversal']:
              pp=law[key].mean();sc=dict(actual=actual,p_up=pp,brier=(pp-actual)**2)
            else:sc=score(law[key],actual,i)
            rows.append(dict(law=lawid,day=x.day.iloc[i],clock=c,model=model,target=key,segment=x.segment.iloc[i],**sc))
          past=indices(x,y,i,'logrv');history=y.rv5.iloc[past].to_numpy()[-60:]
          if len(history)>=MIN_TRAIN:
            tlo,thi=np.quantile(history,[1/3,2/3]);anchor=np.sqrt(252*np.mean(history[-21:]));evs=dict(high_volatility=(law['rv5']>=thi,float(act['rv5']>=thi)),low_volatility=(law['rv5']<=tlo,float(act['rv5']<=tlo)),volatility_expansion=(law['realized_vol']>=1.25*anchor,float(act['realized_vol']>=1.25*anchor)))
            for ev,(mask,actual) in evs.items():
              pp=float(mask.mean());rows.append(dict(law=lawid,day=x.day.iloc[i],clock=c,model=model,target=ev,segment=x.segment.iloc[i],actual=actual,p_up=pp,brier=(pp-actual)**2))
          # Barrier target is full official day; survivor suffix uses only still-untouched previous-close barriers.
          for b in BARRIERS:
            for side in ['up','down']:
              pbar=np.mean(law['high_prev']>=b) if side=='up' else np.mean(law['low_prev']<=-b);actual=float(act['high_prev']>=b) if side=='up' else float(act['low_prev']<=-b);touched=False
              if intra:touched=bool(x.prefix_high.iloc[i]/x.previous_close.iloc[i]-1>=b) if side=='up' else bool(x.prefix_low.iloc[i]/x.previous_close.iloc[i]-1<=-b)
              events.append(dict(law=lawid,day=x.day.iloc[i],clock=c,model=model,threshold=b,side=side,already_touched=touched,survivor=bool(intra and not touched),probability=pbar,actual=actual,brier=(pbar-actual)**2,segment=x.segment.iloc[i]))
      print('Coherent scenarios',c,'completed',flush=True)
    write('scenarios/scores.csv.gz',pd.DataFrame(rows));write('scenarios/barriers.csv.gz',pd.DataFrame(events));write('scenarios/index.csv',pd.DataFrame(index));np.savez_compressed(target('scenarios/laws.npz'),atoms=np.stack(store),columns=np.array(cols))
    with gzip.open(target('scenarios/recipes.ndjson.gz'),'wt',encoding='utf-8',compresslevel=2) as f:
      for rec in recipes:f.write(json.dumps(clean(rec),allow_nan=False)+'\n')
    save('scenarios/receipt.json',dict(utc=now(),laws=len(index),scenario_atoms=len(index)*256,scores=len(rows),barrier_scores=len(events),valid_candles=True,compounding_tolerance=1e-12,first_passage_order_asserted=False))
if __name__=='__main__':run()
