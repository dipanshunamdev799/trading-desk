"""Broader source coverage and clearly secondary mechanisms; no primary-family expansion."""
from .extras import *
from .evaluate import summarize

def run():
    save('secondary/coverage-registration.json',dict(utc=now(),before_supplemental_fits=True,status='Exposed secondary; cannot qualify a candidate',items=['Every available V22 foreign daily series in regional aggregates, beyondcurrentGIFT','Guarded22snapshot constituentweights fromV25 proxy ledger','Five GIFT7 schemes for gapcontinuation and reversal','Individual domestic residual leaders after removing sharedmarket'],weightguard='Snapshotday<=observedday; official snapshot applied after guardedlag alreadyrecorded; eachcompletedday feature released nextsession08:15. No futuremembership.',globalguard='All daily bars filtered2025Jan1–2026Nov17 before firstreturn; realavailableutc andDST fromV22; latestcompleted not fabricated currentAsianquotes.'))
    x,y=data('0855');gb=read(prior(22)/'international-daily-book.csv.gz');gb=gb[gb.day.between(FIRST,FREEZE)&gb.ohlc_valid&~gb.code.eq('india')].copy();gb['known']=pd.to_datetime(gb.available,utc=True).dt.as_unit('ns').astype('int64');allseries=[];availability=[]
    for code,q in gb.groupby('code'):
      q=q.sort_values('known').drop_duplicates('known');ix=np.searchsorted(q.known.to_numpy(),x.decision_ns.to_numpy(),side='right')-1;valid=ix>=1;valid&=np.where(ix>=0,x.decision_ns.to_numpy()-q.known.to_numpy()[np.maximum(ix,0)],np.iinfo('int64').max)<=10*86400e9;vals=np.full(len(x),np.nan);j=ix[valid];vals[valid]=np.log(q.close.to_numpy()[j]/q.close.to_numpy()[j-1]);region=str(q.region.iloc[0]);role=str(q.role.iloc[0]);allseries.append(pd.Series(vals,name='allglobal_'+code))
      for i in range(len(x)):
        if ix[i]<0:continue
        availability.append(dict(day=x.day.iloc[i],clock='0855',code=code,region=region,role=role,available_ns=int(q.known.iloc[ix[i]]),decision_ns=int(x.decision_ns.iloc[i]),eligible=bool(valid[i]),source_day=q.day.iloc[ix[i]]))
    f=pd.concat(allseries,axis=1);f.insert(0,'day',x.day);write('database/global-all-series.csv.gz',f);write('database/global-all-availability.csv.gz',pd.DataFrame(availability));regions={}
    for code,q in gb.groupby('code'):
      if q.role.iloc[0]=='primary':regions.setdefault(str(q.region.iloc[0]),[]).append('allglobal_'+code)
    extra=[]
    for k,cols in regions.items():
      tag='allglobal_region_'+k.replace(' ','_');x[tag]=f[cols].mean(axis=1);extra.append(tag)
    # Highly related regional composites are averaged, not counted as independent observations.
    weights=read(prior(25)/'database/dated-constituent-contribution-proxies.csv.gz');assert (weights.weight_snapshot_day<=weights.day).all();wrows=[]
    for day,q in weights[weights.constituent_eligible].groupby('day'):
      w=q.snapshot_weight.to_numpy();r=q.observed_adjusted_return.to_numpy();ok=np.isfinite(w)&np.isfinite(r)&(w>0);w=w[ok];r=r[ok]
      if len(r)<20:continue
      w=w/w.sum();con=w*r;mass=max(np.sum(np.abs(con)),1e-12)
      wrows.append(dict(day=day,weighted_return=float(w@r),weighted_advance=float(w@(r>0)),weighted_dispersion=float(np.sqrt(w@((r-w@r)**2))),weighted_concentration=float(np.sum((np.abs(con)/mass)**2)),equal_minus_weighted=float(r.mean()-w@r),weight_snapshot_day=q.weight_snapshot_day.max(),n=len(r),weight_sum=float(q.snapshot_weight.sum())))
    w=pd.DataFrame(wrows).set_index('day').reindex(x.day);wcols=['weighted_return','weighted_advance','weighted_dispersion','weighted_concentration','equal_minus_weighted']
    for col in wcols:x['dated_'+col]=w[col].shift(1).to_numpy()
    write('database/dated-weighted-breadth.csv',w.reset_index());sets=dict(global_all_regions=columns(x)+extra,dated_weighted_breadth=columns(x)+['dated_'+c for c in wcols]);rows=[]
    for key in TARGETS:
      for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
        for name,cols in {'control':columns(x),**sets}.items():
          z=one(x,y,i,key,cols)
          if z is None:continue
          law,ii,st,mu,res=z;risk=key.startswith('log');sc=score(law,np.exp(y[key].iloc[i]) if risk else np.expm1(y[key].iloc[i]),i);rows.append(dict(day=x.day.iloc[i],target=key,model=name,segment=x.segment.iloc[i],primary_loss=(np.log(law.mean())-y[key].iloc[i])**2 if risk else sc['brier'],**sc))
    write('secondary/broad-source-models.csv.gz',pd.DataFrame(rows))
    # Exact GIFT seven-session behavior labels are future outcomes, never features.
    rows=[];base=columns(x);schemes=[g for g in GROUPS if g.startswith('gift7_')]
    for key in ['gap_continuation','gap_reversal']:
      yy=y[key].to_numpy()
      for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
        ii=indices(x,y,i,'daily')
        if len(ii)<MIN_TRAIN:continue
        for name,cols in [('control',base)]+[(g,columns(x,[g])) for g in schemes]:
          a=x.reindex(columns=cols).to_numpy();p,st=logistic(a[ii],yy[ii],a[i]);rows.append(dict(day=x.day.iloc[i],target=key,model=name,segment=x.segment.iloc[i],p_up=p,actual=yy[i],brier=(p-yy[i])**2))
    write('secondary/gift7-behavior.csv',pd.DataFrame(rows))
    rows=[]
    for col in GROUPS['domestic']:
      for key in ['gap','regular','daily']:
        for i in np.flatnonzero(x.day.gt(DEV_END)&x.eligible):
          z=one(x,y,i,key,columns(x)+[col]);law,ii,st,mu,res=z;sc=score(law,np.expm1(y[key].iloc[i]),i);rows.append(dict(day=x.day.iloc[i],target=key,model=col,segment=x.segment.iloc[i],**sc))
    write('secondary/domestic-single-scores.csv.gz',pd.DataFrame(rows));save('database/broad-source-receipt.json',dict(global_series=len(allseries),regions=len(regions),weights_source_rows=len(weights),weighted_sessions=int(w[w.n.notna()].shape[0]),dated_snapshots=int(weights.weight_snapshot_day.nunique()),first_weighted_day=weights.day.min(),last_weighted_day=weights.day.max(),weight_limit='Dated snapshot weights and adjusted-return contribution proxies; exact daily freefloat weights/corporateaction drift are unavailable.'))
    # Training-only correlation clusters are descriptive, no full-period input selection.
    cluster(x)
    print('Full international inventory, dated weights, GIFT behavior and domestic leaders completed',flush=True)
def cluster(x=None):
    from scipy.cluster.hierarchy import linkage,fcluster
    from scipy.spatial.distance import squareform
    if x is None:x,_=data('0855')
    q=x[x.day.le(DEV_END)];cs=list(dict.fromkeys(k for v in GROUPS.values() for k in v if k in q));q=q[cs];q=q.loc[:,q.notna().sum()>=20];R=q.corr().fillna(0).abs().clip(0,1).to_numpy(copy=True);np.fill_diagonal(R,1);dist=np.sqrt(np.maximum(1-R,0));dist=(dist+dist.T)/2;clusters=fcluster(linkage(squareform(dist,checks=False),method='average'),np.sqrt(.1),criterion='distance');write('evaluation/feature-correlation-clusters.csv',pd.DataFrame(dict(feature=q.columns,cluster=clusters)));save('audit/correlation-cluster-repair.json',dict(utc=now(),reason='Pandas3copyonwrite correlation array requires explicit writable copy for diagonal assignment.',fits_or_scores_changed=False))
if __name__=='__main__':
    import sys;cluster() if len(sys.argv)>1 and sys.argv[1]=='cluster' else run()
