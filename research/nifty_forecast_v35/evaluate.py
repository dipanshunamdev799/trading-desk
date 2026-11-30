"""Matched-date evidence, full conditional refit ranks, chronological and block gates."""
from .engine import *
from research.nifty_forecast_v34.evidence import blocks,effective
from scipy.stats import rankdata

EVENT_CANDIDATES={'H1':('conditional',0),'H2':('conditional',1),'H5':('derivatives',2),'H6':('direction',3)}
def controls(names,H):
    forbidden={'Y','shape','logrange','case_ids','worlds','permutation_case_ids'}
    if H in ['H1','H2']:forbidden.update(['conditional','derivatives'])
    elif H=='H5':forbidden.add('derivatives')
    elif H=='H6':forbidden.add('direction')
    return [k for k in names if k not in forbidden]
def daymatrix(values,days):
    return pd.DataFrame(values,index=np.asarray(days)).groupby(level=0,sort=True).mean()
def curve_loss(atoms,y):
    # Exact empirical CRPS by CDF/prefix sums; no giant N*W*Q tensor.
    a=np.sort(atoms,axis=1);N,Q=a.shape;prefix=np.c_[np.zeros(N),np.cumsum(a,axis=1)];n=np.stack([np.searchsorted(a[i],y[i],side='right') for i in range(N)]);total=prefix[:,-1,None];sa=prefix[np.arange(N)[:,None],n];absmean=((2*n-Q)*y+total-2*sa)/Q;pair=(a@(2*np.arange(Q)-Q+1))/Q**2;return absmean-pair[:,None]

def primary_worlds():
    d=load();worldrows=[];dailyrows=[];proof=[];actual=np.load(OUT/'models/actual-predictions.npz');timactual=np.load(OUT/'models/timing-actual.npz');curves=np.load(OUT/'laws/bridge-curves.npz');curveids=curves['case_ids'];ca=curves['atoms'];lookup={int(i):j for j,i in enumerate(curveids)};primarymask=primary(d).to_numpy()&d.day.gt(DEV_END).to_numpy();selected_parent={}
    for path in sorted((OUT/'models').glob('worlds-*-predictions.npz')):
      stage=path.name.removesuffix('-predictions.npz');z=np.load(path);ids=z['case_ids'];dd=d.iloc[ids];base=primarymask[ids];names=[k for k in z.files if z[k].shape==(len(ids),len(z['worlds']),4) and k!='Y'];Y=z['Y'];W=len(z['worlds'])
      for H,(candidate,k) in EVENT_CANDIDATES.items():
        comps=controls(names,H);valid=base&np.isfinite(z[candidate][:,:,k]).all(axis=1)
        comps=[name for name in comps if np.isfinite(z[name][valid,:,k]).all()]
        by={name:daymatrix((z[name][valid,:,k]-Y[valid,:,k])**2,dd.day[valid]) for name in comps+[candidate]};means=np.stack([by[name].mean().to_numpy() for name in comps]);j=means.argmin(axis=0);cl=by[candidate].mean().to_numpy();bl=means[j,np.arange(W)];gain=bl-cl
        for w,world in enumerate(z['worlds']):
          parent=comps[j[w]];worldrows.append(dict(world=int(world),hypothesis=H,candidate=candidate,parent=parent,candidate_loss=cl[w],parent_loss=bl[w],gain=gain[w],dates=len(by[candidate])))
          if world==0:
            selected_parent[H]=parent;v=by[parent].iloc[:,w]-by[candidate].iloc[:,w]
            for day,value in v.items():dailyrows.append(dict(day=day,hypothesis=H,gain=value))
      # H3same exact shape grid in actual/null worlds; proper arithmetic-range scores.
      valid=base&np.isfinite(z['shape']).all(axis=1)&np.array([int(i) in lookup for i in ids]);ks=ids[valid];loc=np.array([lookup[int(i)] for i in ks]);y=np.expm1(z['logrange'][valid]);factors=z['shape'][valid];gi=np.argmin(abs(factors[:,:,None]-np.array([.8,.9,1,1.1,1.2])[None,None,:]),axis=2);allloss=np.stack([curve_loss(ca[loc,g,:,1],y) for g in range(5)],axis=2);candidate=allloss[np.arange(len(ks))[:,None],np.arange(W)[None,:],gi];parents={f'bridge_{f}':allloss[:,:,g] for g,f in [(0,.8),(2,1.),(4,1.2)]};rl=ca[loc,2,:,0]
      for f in [.8,1.2]:
        center=np.log(np.maximum(rl,1e-12)).mean(axis=1);law=np.expm1(np.exp(center[:,None]+f*(np.log(np.maximum(rl,1e-12))-center[:,None])));parents[f'range_marginal_{f}']=curve_loss(law,y)
      by={name:daymatrix(v,d.day.iloc[ks]) for name,v in parents.items()};by['conditional_shape']=daymatrix(candidate,d.day.iloc[ks]);means=np.stack([v.mean().to_numpy() for name,v in by.items() if name!='conditional_shape']);pn=list(parents);jj=means.argmin(axis=0)
      for w,world in enumerate(z['worlds']):
        parent=pn[jj[w]];cl=by['conditional_shape'].iloc[:,w].mean();bl=by[parent].iloc[:,w].mean();worldrows.append(dict(world=int(world),hypothesis='H3',candidate='conditional_shape',parent=parent,candidate_loss=cl,parent_loss=bl,gain=bl-cl,dates=len(by[parent])))
        if world==0:
          selected_parent['H3']=parent
          for day,v in (by[parent].iloc[:,w]-by['conditional_shape'].iloc[:,w]).items():dailyrows.append(dict(day=day,hypothesis='H3',gain=v))
      if 0 in z['worlds']:
        w=int(np.flatnonzero(z['worlds']==0)[0])
        for name in names:
          error=np.nanmax(abs(z[name][:,w]-actual[name][ids,0]));proof.append(dict(stage=stage,model=name,error=error));assert error<1e-10,(name,error)
      # H4same-budget compositional score.
      tz=np.load(OUT/f'models/timing-{stage}.npz');ti=tz['case_ids'];mask=primarymask[ti]&d.horizon.iloc[ti].eq(0).to_numpy()&np.isfinite(tz['conditional']).all(axis=(1,2));pn=['HAR','flat','seasonal','recent5','volstate'];yb=tz['actual_shares'];by={name:daymatrix(np.sum((tz[name][mask]-yb[mask])**2,axis=2),d.day.iloc[ti[mask]]) for name in pn+['conditional']};means=np.stack([by[name].mean().to_numpy() for name in pn]);j=means.argmin(axis=0)
      for w,world in enumerate(tz['worlds']):
        parent=pn[j[w]];cl=by['conditional'].iloc[:,w].mean();bl=by[parent].iloc[:,w].mean();worldrows.append(dict(world=int(world),hypothesis='H4',candidate='conditional',parent=parent,candidate_loss=cl,parent_loss=bl,gain=bl-cl,dates=len(by[parent])))
        if world==0:
          selected_parent['H4']=parent
          for day,v in (by[parent].iloc[:,w]-by['conditional'].iloc[:,w]).items():dailyrows.append(dict(day=day,hypothesis='H4',gain=v))
      if 0 in tz['worlds']:
        w=int(np.flatnonzero(tz['worlds']==0)[0]);error=np.nanmax(abs(tz['conditional'][:,w]-timactual['conditional'][ti,0]));proof.append(dict(stage=stage,model='timing',error=error));assert error<1e-10
      print('Collected primary conditional worlds',stage,flush=True)
    a=pd.DataFrame(worldrows);assert len(a)==1200 and a.groupby('hypothesis').world.nunique().eq(200).all();write('nulls/primary-world-results.csv.gz',a);write('evidence/primary-date-gains.csv',pd.DataFrame(dailyrows));write('audit/null-world0.csv',pd.DataFrame(proof));out=[];reg=json.loads((OUT/'candidate-registration.json').read_text());treg=json.loads((OUT/'timing-registration.json').read_text())
    for H,q in a.groupby('hypothesis'):
      r=q[q.world.eq(0)].iloc[0];p=(1+int(q.loc[q.world.ne(0),'gain'].ge(r.gain).sum()))/200;th=treg['threshold'] if H=='H4' else reg['thresholds'][H]['threshold'];v=pd.DataFrame(dailyrows).query('hypothesis==@H').set_index('day').gain;late=v[v.index>='2026-07-01'];quarters=v.groupby(pd.to_datetime(v.index).to_period('Q')).mean();row=dict(hypothesis=H,candidate=r.candidate,parent=r.parent,n_dates=len(v),candidate_loss=r.candidate_loss,parent_loss=r.parent_loss,gain=r.gain,practical_threshold=th,practical=bool(r.gain>=th),raw_rank=p,adjusted_rank=min(1,p*6),early_gain=v[v.index<'2026-07-01'].mean(),late_gain=late.mean(),positive_quarter_fraction=(quarters>0).mean(),ESS=effective(v))
      for L in [5,10,21,42]:lo,hi=blocks(v,L);row[f'low{L}']=lo;row[f'high{L}']=hi
      out.append(row)
    write('evidence/primary-pre-guardrails.csv',pd.DataFrame(out));save('nulls/receipt.json',dict(utc=now(),primary_hypotheses=6,null_worlds=199,world0_included=True,conditional_on_protected_V34_sources_and_parents=True,new_nestedfits_and_controls_repeated=True,whole_date_rotated_blocks=[21,42],Bonferroni_families=6,minimum_adjusted_rank=.03,rawmarket_joint_world_claim=False,interpretation='Approximate conditional date-block falsification, not exact stationary permutation inference or prospective validation.'))

def event_tables():
    d=load();z=np.load(OUT/'models/actual-predictions.npz');ids=z['case_ids'];dd=d.iloc[ids];mask=primary(d).to_numpy()[ids]&dd.day.gt(DEV_END).to_numpy();out=[];summary=[];cal=[];sub=[];core=['expansion','contraction','magnitude50','direction'];names=[name for name in z.files if name!='Y' and z[name].shape==(len(ids),1,4)]
    for model in names:
      for k,event in enumerate(core):
        p=z[model][:,0,k];y=z['Y'][:,0,k];valid=mask&np.isfinite(p)&np.isfinite(y);q=dd.loc[valid,['case','day','clock','horizon','segment']].copy();pr=p[valid];yy=y[valid];pc=np.clip(pr,.002,.998);q['event']=event;q['model']=model;q['probability']=pr;q['actual']=yy;q['brier']=(pr-yy)**2;q['logloss']=-(yy*np.log(pc)+(1-yy)*np.log1p(-pc));out.append(q)
        if not len(q):continue
        rank=rankdata(pr);npos=yy.sum();nneg=len(yy)-npos;auc=(rank[yy>0].sum()-npos*(npos+1)/2)/(npos*nneg) if npos*nneg else np.nan
        for threshold in [.25,.5,.75]:
          positive=pr>=threshold;tp=np.sum(positive&(yy>0));fp=np.sum(positive&(yy==0));summary.append(dict(event=event,model=model,n_forecasts=len(q),n_dates=q.day.nunique(),threshold=threshold,event_frequency=yy.mean(),mean_probability=pr.mean(),brier=q.brier.mean(),logloss=q.logloss.mean(),auc=auc,precision=tp/max(positive.sum(),1),recall=tp/max(npos,1),false_positive_rate=fp/max(nneg,1),false_positive_frequency=fp/len(q),positive_prediction_frequency=positive.mean()))
        for bin_,qb in q.groupby(pd.cut(q.probability,np.linspace(0,1,11),include_lowest=True),observed=True):cal.append(dict(event=event,model=model,bin=str(bin_),n=len(qb),forecast=qb.probability.mean(),observed=qb.actual.mean()))
        for (clock,H),g in q.groupby(['clock','horizon']):sub.append(dict(event=event,model=model,clock=clock,horizon=H,n_dates=g.day.nunique(),brier=g.brier.mean(),logloss=g.logloss.mean(),event_frequency=g.actual.mean()))
    write('scores/event-primary.csv.gz',pd.concat(out,ignore_index=True));write('evidence/event-leaderboard.csv',pd.DataFrame(summary));write('evidence/event-calibration.csv',pd.DataFrame(cal));write('evidence/event-clock-horizons.csv',pd.DataFrame(sub))
    # All requested extra horizons/clocks remain descriptive, not separate primary selections.
    diag=[]
    for model in ['HAR_empirical','V34_logit_base','V34_logit_rich','conditional','derivatives']:
      for k,event in enumerate(core[:3]):
        p=z[model][:,0,k];y=z['Y'][:,0,k];m=dd.day.gt(DEV_END).to_numpy()&np.isfinite(p)&np.isfinite(y)&~dd.special.to_numpy();q=dd.loc[m,['day','clock','horizon']].copy();q['brier']=(p[m]-y[m])**2
        for (clock,H),qq in q.groupby(['clock','horizon']):diag.append(dict(event=event,model=model,clock=clock,horizon=H,n_dates=qq.day.nunique(),brier=qq.brier.mean()))
    write('evidence/all-clock-horizon-events.csv',pd.DataFrame(diag))
    print('Event reliability, discrimination, precision/recall and clock tables complete',flush=True)

if __name__=='__main__':
    import sys
    primary_worlds() if sys.argv[1]=='worlds' else event_tables()
