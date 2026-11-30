"""Joint-law evaluation, constant-budget timing geometry and limited marginal calibration."""
from .curves import *
from .timing import inputs,project

_TRUTH={}
def truth(d,field):
    if id(d) in _TRUTH:return _TRUTH[id(d)][field]
    mapping={'range_log':d.range,'range':d.arithmetic_range,'dd_log':d.drawdown,'drawdown':d.drawdown_arithmetic,'true_upward':d.true_upward,'runup_log':d.upward,'high':d.future_high_rel,'low':d.future_low_rel,'variance':d.rv,'rv5_offset':d.rv5_offset,'high_from_mark':np.expm1(d.lag_log+d.high_log),'low_from_mark':np.expm1(d.lag_log+d.low_log),'close_from_mark':np.expm1(d.buffered_log),'dd_envelope_lower':np.maximum.reduce([d.OHLC_dd_lower_log.to_numpy(),d.drawdown.to_numpy(),(d.high_log-d.fixed_log).to_numpy()]),'dd_envelope_upper':np.maximum.reduce([d.OHLC_dd_upper_log.to_numpy(),d.drawdown.to_numpy(),(d.high_log-d.fixed_log).to_numpy()])};_TRUTH[id(d)]={k:np.asarray(v) for k,v in mapping.items()};return _TRUTH[id(d)][field]

def run():
    d=load();z=np.load(OUT/'laws/bridge-curves.npz');ids=z['case_ids'];ca=z['atoms'];H=np.array(z['factors']);actual=np.load(OUT/'models/actual-predictions.npz');shape=actual['shape'][:,0];predidx=np.argmin(abs(shape[ids,None]-H[None,:]),axis=1);valid=d.day.iloc[ids].gt(DEV_END).to_numpy()&np.isfinite(shape[ids]);keep=ids[valid];loc=np.flatnonzero(valid);out=[];event=[];cases=[];dynamic=ca[loc,predidx[valid]];models={'V34_HAR':ca[loc,2],'conditional_shape':dynamic,'bridge_0.8':ca[loc,0],'bridge_1.2':ca[loc,4]};E=np.load(OUT/'laws/HAR-atoms.npz')['endpoint'][keep];peakfinal=np.log1p(ca[loc,:,:,6])-E[:,None,:]
    # Include the final close, which follows each cash high, in both DD envelopes.
    for values in models.values():
      pf=np.log1p(values[:,:,6])-E;values[:,:,10]=np.maximum(values[:,:,10],pf);values[:,:,11]=np.maximum(values[:,:,11],pf)
    for model,a in models.items():
      for k,field in enumerate(FIELDS):
        y=truth(d,field)[keep];sc=score(a[:,:,k],y);f=pd.DataFrame(sc);f['case']=keep;f['day']=d.day.iloc[keep].to_numpy();f['clock']=d.clock.iloc[keep].to_numpy();f['horizon']=d.horizon.iloc[keep].to_numpy();f['model']=model;f['target']=field
        if field in ['variance','rv5_offset']:f['qlike']=metrics(a[:,:,k],y,True)['qlike']
        out.append(f)
      for threshold in [.005,.01,.015]:
        p=(a[:,:,1]>=threshold).mean(axis=1);y=d.arithmetic_range.iloc[keep].ge(threshold).to_numpy();event.append(pd.DataFrame(dict(case=keep,day=d.day.iloc[keep].to_numpy(),model=model,event='range_ge_'+str(threshold),probability=p,actual=y,brier=(p-y)**2)))
    write('scores/joint-functionals.csv.gz',pd.concat(out,ignore_index=True));write('scores/extreme-range-events.csv.gz',pd.concat(event,ignore_index=True));np.savez_compressed(target('laws/selected-shape-functionals.npz'),case_ids=keep,atoms=dynamic,fields=np.array(FIELDS));save('audit/drawdown-envelope-clarification.json',dict(utc=now(),definition='OHLC log-DD bounds include the known ordering that cash highs precede final close. Bounds include high_log-final_log as well as close-gridDD. No withinminute high/low order is invented.',scope='Drawdown-envelope diagnostics only. Primary range/event/timing targets and fits unchanged.',T5='True max high /initial -1; inherited upward is separately scored trough-to-peak logrunup.'))
    calibrate(d,keep,ca[loc,2]);timing_paths(d);replay_all(d)
    print('Joint functionals, calibration, timing paths and exact V34 full-path replay complete',flush=True)

def calibrate(d,ids,parent):
    out=[];recipes=[]
    for field,k in [('range',1),('variance',8)]:
      a=parent[:,:,k];y=truth(d,field)[ids]
      for f in [.8,1.,1.2]:
        meanlog=np.log(np.maximum(a,1e-20)).mean(axis=1);raw=np.exp(meanlog[:,None]+f*(np.log(np.maximum(a,1e-20))-meanlog[:,None]));
        for meanfixed in [False,True]:
          law=raw*a.mean(axis=1)[:,None]/raw.mean(axis=1)[:,None] if meanfixed else raw;sc=score(law,y);q=pd.DataFrame(sc);q['case']=ids;q['day']=d.day.iloc[ids].to_numpy();q['target']=field;q['factor']=f;q['mean_preserved']=meanfixed
          if field=='variance':q['qlike']=metrics(law,y,True)['qlike']
          out.append(q);recipes.append(dict(target=field,factor=f,mean_preserved=meanfixed,case_ids=ids))
    write('scores/static-calibration.csv.gz',pd.concat(out,ignore_index=True));save('laws/static-calibration-recipes.json',recipes)

def timing_paths(d):
    z=np.load(OUT/'models/timing-actual.npz');parent=np.load(OUT/'laws/HAR-atoms.npz');don=parent['donors'];scale=parent['scale'];bands,har,total,floor,active=inputs(d);idx=read(V34/'database/path-index.csv');flat=np.load(V34/'database/future-close-paths.npz')['logs'];b=book();rows=[];checks=[];passage=[];bandrows=[];saved=[];sindex=[];examples=[];offset=0
    ids=np.flatnonzero(primary(d)&d.day.gt(DEV_END)&d.horizon.eq(0)&np.isfinite(z['conditional'][:,0,:]).all(axis=1));riskchosen=json.loads((OUT/'secondary/HAR-nomination.json').read_text())['chosen'];risk=np.load(OUT/'secondary/actual-forecasts.npz')['variance_'+riskchosen]
    for case in ids:
      r=d.iloc[case];H=int(r.duration);di=don[case];aa=[];hh=[];ll=[]
      for j in di:
        rr=d.iloc[j];o=int(idx.offset.iloc[j]);n=int(idx.length.iloc[j]);a=flat[o:o+n];start=int((rr.target_start_ns-b[rr.day]['start'])//60_000_000_000);q=b[rr.day]['ohlc'][start:start+H];aa.append(a);hh.append(np.log(q[:,1]/rr.start_price_label));ll.append(np.log(q[:,2]/rr.start_price_label))
      a=np.stack(aa)*scale[case];h=np.stack(hh)*scale[case];l=np.stack(ll)*scale[case];cash=a[:,:H+1];increments=np.diff(cash,axis=1);D=cash[:,-1];V=(increments**2).sum(axis=1);extra=np.maximum(V-D*D/H,0);lag=d.lag_log.iloc[di].to_numpy()*scale[case];efloor=floor[case];rho=efloor.sum();edges=[0,5,15,30,60,120,H];minutes=np.array([max(0,min(edges[k+1],H)-min(edges[k],H)) for k in range(6)]);wa=h-np.maximum(cash[:,:-1],cash[:,1:]);wl=np.minimum(cash[:,:-1],cash[:,1:])-l
      for model in ['HAR_original','allocation_HAR','allocation_flat','allocation_seasonal','allocation_conditional','enhanced_HAR_'+riskchosen,'variance_disp0.8','variance_disp1.2','sign_neutral']:
        fallback=False;newinc=increments.copy();p=a.copy();u=h.copy();lo=l.copy();weights_=None
        if model.startswith('allocation_'):
          key=model.removeprefix('allocation_');key='HAR' if key=='HAR' else key;desired=z[key][case,0];desired=project(desired[None,:],efloor[None,:],active[case,None,:])[0,0];innov=np.maximum(desired-efloor,0)/max(1-rho,1e-16);innov=innov/max(innov.sum(),1e-16)
          for k in range(6):
            left=min(edges[k],H);right=max(left,min(edges[k+1],H));m=right-left
            if not m:continue
            raw=increments[:,left:right];center=raw-raw.mean(axis=1)[:,None];norm=(center*center).sum(axis=1);bad=(norm<1e-25)&(extra*innov[k]>1e-20)
            if bad.any():fallback=True;break
            newinc[:,left:right]=D[:,None]/H+center*np.sqrt(extra*innov[k]/np.maximum(norm,1e-25))[:,None]
        elif model.startswith('enhanced_HAR_') or model.startswith('variance_disp'):
          if model.startswith('variance_disp'):
            f=float(model.removeprefix('variance_disp'));lv=np.log(np.maximum(V,1e-20));targetvar=np.exp(lv.mean()+f*(lv-lv.mean()));targetvar*=V.mean()/targetvar.mean()
          else:targetvar=V*risk[case]/max(total[case],1e-16)
          factor2=(targetvar-D*D/H)/np.maximum(extra,1e-25)
          if np.any(factor2<0):fallback=True
          else:newinc=D[:,None]/H+np.sqrt(factor2)[:,None]*(increments-D[:,None]/H)
        elif model=='sign_neutral':
          price=np.exp(a)
          if np.any(price>=2):fallback=True
          else:
            mirror=np.log(2-price);p=np.concatenate([a,mirror]);u=np.concatenate([h,np.log(2-np.exp(l))]);lo=np.concatenate([l,np.log(2-np.exp(h))]);weights_='Equal original/arithmetic-reflected trajectories, E arithmetic return0; intentionally different from preserved-parent risk tests.'
        if model.startswith('allocation_') or model.startswith('enhanced_HAR_') or model.startswith('variance_disp'):
          if fallback:newinc=increments.copy()
          pp=np.c_[np.zeros(N),np.cumsum(newinc,axis=1)];p=np.c_[pp,a[:,-1]] if a.shape[1]>H+1 else pp;ratio=np.sqrt(np.maximum(newinc*newinc,1e-20)/np.maximum(increments*increments,1e-20));ratio=np.clip(ratio,.25,4);u=np.maximum(pp[:,:-1],pp[:,1:])+np.maximum(wa,0)*ratio;lo=np.minimum(pp[:,:-1],pp[:,1:])-np.maximum(wl,0)*ratio
        if model=='sign_neutral' and not fallback:laglaw=np.r_[lag,lag]
        else:laglaw=lag
        vals=functional(p,u,lo,H,laglaw);saved.append(vals);sindex.append(dict(case=case,model=model,offset=offset,n=len(vals),fallback=fallback));offset+=len(vals)
        for field,k in [('range',1),('drawdown',3),('true_upward',4),('high',6),('low',7),('variance',8)]:
          y=truth(d,field)[case];sc=score(vals[None,:,k],[y]);row=dict(case=case,day=r.day,clock=r.clock,model=model,target=field,**{key:float(v[0]) for key,v in sc.items()});
          if field=='variance':row['qlike']=metrics(vals[None,:,k],[y],True)['qlike'][0]
          rows.append(row)
        qv=(np.diff(p[:,:H+1],axis=1)**2);original_mean=np.expm1(a[:,-1]).mean();new_mean=np.expm1(p[:,-1]).mean();checks.append(dict(case=case,model=model,fallback=fallback,endpoint_max_error=np.max(abs(p[:,-1]-a[:,-1])) if len(p)==len(a) else np.nan,mean_return_error=new_mean-original_mean,p_up_error=(p[:,-1]>0).mean()-(a[:,-1]>0).mean(),total_variance_error=np.max(abs(qv.sum(axis=1)-V)) if len(p)==len(a) else np.nan,probability_sum=1.,minimum_variance=qv.sum(axis=1).min()))
        for k in range(6):
          left=min(edges[k],H);right=max(left,min(edges[k+1],H));
          if right<=left:continue
          q=qv[:,left:right].sum(axis=1);real=bands[case,k];bandrows.append(dict(case=case,day=r.day,clock=r.clock,model=model,band=k,minutes=right-left,expected_variance=q.mean(),actual_variance=real,parent_total_budget=total[case],expected_share=q.mean()/qv.sum(axis=1).mean(),range_expansion_probability=float(np.mean((u[:,left:right].max(axis=1)-lo[:,left:right].min(axis=1))>1.5*d.median_range21.iloc[case]*np.sqrt((right-left)/H)))))
        for t in [.0025,.005,.0075]:
          hit=(np.expm1(u)>=t)|(np.expm1(lo)<=-t);time=np.where(hit.any(axis=1),hit.argmax(axis=1)+1,H+1)
          for k in range(6):
            left=min(edges[k],H);right=max(left,min(edges[k+1],H));
            if right>left:passage.append(dict(case=case,day=r.day,clock=r.clock,model=model,threshold=t,band=k,probability=np.mean((time>left)&(time<=right)),censored_probability=np.mean(time>H)))
        if model=='allocation_conditional' and len(examples)<6:examples.append(dict(case=case,day=r.day,clock=r.clock,close_paths=p[:8],upper=u[:8],lower=lo[:8],parent_paths=a[:8],fallback=fallback))
    write('scores/timing-paths.csv.gz',pd.DataFrame(rows));write('audit/timing-path-coherence.csv.gz',pd.DataFrame(checks));write('scores/timing-bands.csv.gz',pd.DataFrame(bandrows));write('scores/timing-first-passage.csv.gz',pd.DataFrame(passage));np.savez_compressed(target('laws/timing-functionals.npz'),atoms=np.concatenate(saved),fields=np.array(FIELDS));save('laws/timing-recipes.json',sindex);save('laws/timing-examples.json',examples);save('laws/timing-receipt.json',dict(cases=len(ids),selected_secondary_risk_model=riskchosen,endpoint_preserved='Every allocation and enhancedrisk path holds cash and official endpoints; source closing reconciliation unchanged',riskbudget='Every allocation keeps each original scenario cashQV, not merely the mean; derived band shares sum exactly. Allocation projection and fallback recorded.',sign_neutral='Arithmetic price reflection gives Ereturn0; separate diagnostic, not claimed to preserve parent expected return. No trade interpretation.',barrier='First futurecash-minute touch; same-minute side order unresolved; no-hit rightcensored. Band expansion uses duration-scaled whole-remaining historical threshold as an explicit timing diagnostic, not V34samecellT6.'))

def replay_all(d):
    b=book();idx=read(V34/'database/path-index.csv');flat=np.load(V34/'database/future-close-paths.npz')['logs'];old=np.load(V34/'paths/scenarios.npz')['atoms'];recipes=json.loads((V34/'paths/recipes.json').read_text());checks=[];cache={}
    for r in recipes:
      case=r['case'];row=d.iloc[case];H=int(row.duration);pieces=[]
      for j in r['donors']:
        if j not in cache:
          q=d.iloc[j];o=int(idx.offset.iloc[j]);n=int(idx.length.iloc[j]);start=int((q.target_start_ns-b[q.day]['start'])//60_000_000_000);ohlc=b[q.day]['ohlc'][start:start+H];cache[j]=(flat[o:o+n],np.log(ohlc[:,1]/q.start_price_label),np.log(ohlc[:,2]/q.start_price_label))
        pieces.append(cache[j])
      a=np.stack([p[0] for p in pieces]);h=np.stack([p[1] for p in pieces]);l=np.stack([p[2] for p in pieces]);s=r['scale'];c=r['drift'];p=a*s+c*np.linspace(0,1,a.shape[1])[None,:];u=np.maximum(h*s+c*np.arange(1,H+1)[None,:]/H,np.maximum(p[:,:H],p[:,1:H+1]));lo=np.minimum(l*s+c*np.arange(1,H+1)[None,:]/H,np.minimum(p[:,:H],p[:,1:H+1]));lag=d.lag_log.iloc[r['donors']].to_numpy()*s;f=functional(p,u,lo,H,lag);new=np.c_[lag,p[:,-1],np.log1p(f[:,6]),np.log1p(f[:,7]),f[:,8],f[:,0],f[:,2],f[:,5],f[:,9]];ref=old[r['scenario_start']:r['scenario_start']+N];error=np.max(abs(new-ref));checks.append(dict(case=case,model=r['model'],maximum_atom_error=error));assert error<1e-10
    write('replay/all-V34-path-laws.csv.gz',pd.DataFrame(checks));save('replay/full-path-receipt.json',dict(laws=len(checks),atoms_checked=len(checks)*N,maximum_error=max(r['maximum_atom_error'] for r in checks),all_original9functionals=True,old_upward_runup_preserved=True))
if __name__=='__main__':run()
