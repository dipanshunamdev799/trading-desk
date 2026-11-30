"""Genuine nonoverlapping band ranges and right-censored first-passage diagnostics."""
from .summaries import *
from .data import book
from .timing import inputs,project

def run():
    d=load();b=book();qv,har,total,floor,active=inputs(d);rows=[]
    for r in d[d.horizon.eq(0)&~d.special].itertuples(index=False):
      H=int(r.duration);edges=[0,5,15,30,60,120,H];start=int((r.target_start_ns-b[r.day]['start'])//60_000_000_000);raw=b[r.day]['ohlc'];P=b[r.day]['P']
      for k in range(6):
        left=min(edges[k],H);right=max(left,min(edges[k+1],H))
        if right<=left:continue
        cash=raw[start+left:start+right];hi=max(cash[:,1].max(),P[start+left],P[start+right]);lo=min(cash[:,2].min(),P[start+left],P[start+right]);rows.append(dict(case=r.case,day=r.day,clock=r.clock,band=k,minutes=right-left,left=left,right=right,logrange=np.log(hi/lo),variance=qv[r.case,k]))
    labels=pd.DataFrame(rows).sort_values(['clock','band','minutes','day']).reset_index(drop=True);labels['past21_median_logrange']=labels.groupby(['clock','band','minutes']).logrange.transform(lambda s:s.shift().rolling(21,min_periods=10).median());labels['expansion']=labels.logrange>1.5*labels.past21_median_logrange;labels['contraction']=labels.logrange<.75*labels.past21_median_logrange;write('database/nonoverlap-band-labels.csv.gz',labels);lookup=labels.set_index(['case','band']);don=np.load(OUT/'laws/HAR-atoms.npz');di=don['donors'];scale=don['scale'];z=np.load(OUT/'models/timing-actual.npz');index=read(V34/'database/path-index.csv');flat=np.load(V34/'database/future-close-paths.npz')['logs'];out=[];qrows=[];ids=np.flatnonzero(primary(d)&d.day.gt(DEV_END)&d.horizon.eq(0)&np.isfinite(z['conditional'][:,0,:]).all(axis=1));lawbanks=[];lawids=[];cache={}
    for case in ids:
      r=d.iloc[case];H=int(r.duration);edges=[0,5,15,30,60,120,H];aa=[];hh=[];ll=[]
      for j in di[case]:
        if j not in cache:
          rr=d.iloc[j];o=int(index.offset.iloc[j]);n=int(index.length.iloc[j]);start=int((rr.target_start_ns-b[rr.day]['start'])//60_000_000_000);raw=b[rr.day]['ohlc'][start:start+H];cache[j]=(flat[o:o+n],np.log(raw[:,1]/rr.start_price_label),np.log(raw[:,2]/rr.start_price_label))
        a,h,l=cache[j];aa.append(a);hh.append(h);ll.append(l)
      a=np.stack(aa)*scale[case];h=np.stack(hh)*scale[case];l=np.stack(ll)*scale[case];cash=a[:,:H+1];inc=np.diff(cash,axis=1);D=cash[:,-1];V=(inc**2).sum(axis=1);extra=np.maximum(V-D*D/H,0);wa=np.maximum(h-np.maximum(cash[:,:-1],cash[:,1:]),0);wl=np.maximum(np.minimum(cash[:,:-1],cash[:,1:])-l,0)
      for model in ['HAR_original','allocation_conditional','allocation_flat','allocation_seasonal']:
        ni=inc.copy();u=h;lo=l;fallback=False
        if model!='HAR_original':
          name=model.removeprefix('allocation_');desired=project(z[name][case,0][None,:],floor[case,None,:],active[case,None,:])[0,0];innov=np.maximum(desired-floor[case],0)/max(1-floor[case].sum(),1e-16);innov/=max(innov.sum(),1e-16)
          for k in range(6):
            left=min(edges[k],H);right=max(left,min(edges[k+1],H))
            if right<=left:continue
            raw=inc[:,left:right];center=raw-raw.mean(axis=1)[:,None];norm=(center**2).sum(axis=1)
            if np.any((norm<1e-25)&(extra*innov[k]>1e-20)):fallback=True;break
            ni[:,left:right]=D[:,None]/H+center*np.sqrt(extra*innov[k]/np.maximum(norm,1e-25))[:,None]
          if fallback:ni=inc.copy()
          cp=np.c_[np.zeros(N),np.cumsum(ni,axis=1)];ratio=np.clip(np.sqrt(np.maximum(ni*ni,1e-20)/np.maximum(inc*inc,1e-20)),.25,4);u=np.maximum(cp[:,:-1],cp[:,1:])+wa*ratio;lo=np.minimum(cp[:,:-1],cp[:,1:])-wl*ratio
        cp=np.c_[np.zeros(N),np.cumsum(ni,axis=1)]
        for k in range(6):
          left=min(edges[k],H);right=max(left,min(edges[k+1],H))
          if right<=left:continue
          label=lookup.loc[(case,k)];hi=np.maximum(u[:,left:right].max(axis=1),np.maximum(cp[:,left],cp[:,right]));low=np.minimum(lo[:,left:right].min(axis=1),np.minimum(cp[:,left],cp[:,right]));ran=hi-low;yv=label.variance;ev=(ni[:,left:right]**2).sum(axis=1).mean();pr=(ran>1.5*label.past21_median_logrange).mean();con=(ran<.75*label.past21_median_logrange).mean();sc=score(np.expm1(ran)[None,:],[np.expm1(label.logrange)]);out.append(dict(case=case,day=r.day,clock=r.clock,band=k,minutes=right-left,model=model,expansion_probability=pr,expansion_actual=float(label.expansion),expansion_brier=(pr-label.expansion)**2,contraction_probability=con,contraction_actual=float(label.contraction),contraction_brier=(con-label.contraction)**2,range_crps=sc['crps'][0],expected_variance=ev,actual_variance=yv,qlike=yv/ev-np.log(yv/ev)-1,fallback=fallback));lawbanks.append(ran);lawids.append(dict(case=case,model=model,band=k))
      for model in ['HAR','flat','seasonal','recent5','volstate','conditional']:
        pr=z[model][case,0];actual=qv[case]/qv[case].sum();qrows.append(dict(case=case,day=r.day,clock=r.clock,model=model,allocation_score=np.sum((pr-actual)**2),mean_absolute_share_error=np.mean(abs(pr-actual)),total_budget=total[case],share_sum=pr.sum()))
    write('scores/nonoverlap-band-range.csv.gz',pd.DataFrame(out));np.savez_compressed(target('laws/nonoverlap-band-range.npz'),logrange=np.stack(lawbanks));save('laws/nonoverlap-band-index.json',lawids);write('scores/timing-allocation.csv.gz',pd.DataFrame(qrows));a=pd.DataFrame(out);metrics_=['expansion_brier','contraction_brier','range_crps','qlike'];g=a.groupby(['model','band','day'])[metrics_].mean().groupby(['model','band']).mean().reset_index();g['n_dates']=a.groupby(['model','band']).day.nunique().to_numpy();write('evidence/nonoverlap-band-summary.csv',g);write('evidence/timing-allocation-summary.csv',pd.DataFrame(qrows).groupby('model').agg(allocation_score=('allocation_score','mean'),mean_absolute_share_error=('mean_absolute_share_error','mean'),n_dates=('day','nunique')).reset_index())
    passage=read(OUT/'scores/timing-first-passage.csv.gz');actual=read(OUT/'database/first-passage.csv.gz');a=passage.merge(actual[['case','threshold','time_minute','censored','simultaneous_sides']],on=['case','threshold'],validate='many_to_one');H=d.duration.to_numpy();edges=[0,5,15,30,60,120];a['left']=np.minimum(np.array(edges)[a.band],H[a.case]);a['right']=np.minimum(np.array([5,15,30,60,120,10**6])[a.band],H[a.case]);a['actual']=((a.time_minute>a.left)&(a.time_minute<=a.right)).astype(float);a['brier']=(a.probability-a.actual)**2;write('scores/first-passage-scored.csv.gz',a);write('evidence/first-passage-summary.csv',aggregate(a,['model','threshold','band']));cum=a.sort_values(['case','model','threshold','band']).copy();cum['probability']=cum.groupby(['case','model','threshold']).probability.cumsum();cum['actual']=(cum.time_minute<=cum.right).astype(float);cum['brier']=(cum.probability-cum.actual)**2;write('scores/first-passage-cumulative.csv.gz',cum);write('evidence/first-passage-cumulative-summary.csv',aggregate(cum,['model','threshold','band']));save('secondary/band-receipt.json',dict(utc=now(),cases=len(ids),independent_dates=d.day.iloc[ids].nunique(),range_threshold='Past21 same-clock/band/minutes log-range median, minimum10, shifted before current date; this correct diagnostic is separate from duration-scaled whole-range proxy in timing-bands.csv.',band_targets='Nonoverlapping futurecash bands, range includes band initial and final prices; QV1 exact rawminute returns; no officialclosingreconciliation.',first_passage='First cashOHLCminute with either-side threshold hit; no-hit H+1 censored, same-minute sides unresolved; by-band and cumulative Brier reported. No invented subminute hit times.',inference='Secondary, descriptive; registered H4 tests fixed-budget allocation score only.'))
    print('Proper band ranges and censored first-passage scores complete',len(ids),flush=True)

if __name__=='__main__':run()
