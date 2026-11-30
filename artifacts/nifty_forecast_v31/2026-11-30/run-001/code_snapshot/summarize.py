from .common import *
from functools import lru_cache

METRICS=['joint','energy','upvar_crps','downvar_crps','variance_crps','rv_crps','endpoint_crps','share_crps','drawdown_crps','close_dd_crps','upward_crps','range_crps','down_tail_brier','up_tail_brier','down_touch_brier','up_touch_brier']
@lru_cache(maxsize=40)
def draws(n,b):
    rng=np.random.default_rng(SEED+n*17+b);s=rng.integers(0,n,(999,int(np.ceil(n/b))));return ((s[:,:,None]+np.arange(b))%n).reshape(999,-1)[:,:n]
def ci(x,b):
    x=np.asarray(x,float);return np.quantile(x[draws(len(x),b)].mean(axis=1),[.025,.975]) if len(x)>2 else [np.nan,np.nan]
def aggregate(d,keys):
    cols=[x for x in d.select_dtypes(include='number') if x not in keys+['n_train']];g=d.groupby(keys);a=g[cols].mean();a['n']=g.size();return a.reset_index()
def main():
    d=read_csv(OUT/'scores/C.csv.gz')
    for side in ['upvar','downvar','variance']:
      for metric in ['mean','crps','width80']:d[side+'_raw_sum_'+metric]=d[side+'_'+metric]*d.horizon/252
      d['actual_'+side+'_raw_sum']=d['actual_'+side]*d.horizon/252
    scales=read_csv(OUT/'registration-frozen-scales.csv').set_index('horizon');su=d.horizon.map(scales.up_scale);sd=d.horizon.map(scales.down_scale);d['joint_cross_moment_error']=(d.actual_upvar-d.upvar_mean)*(d.actual_downvar-d.downvar_mean)/(su*sd)-d.ud_cov
    write('scores/C.csv.gz',d)
    p=d[d.horizon.isin(PRIMARY)];m=read_csv(OUT/'database/daily.csv',index_col=0);pos=dict(zip(m.index,range(len(m))));intervals=[];phases=[]
    for key,g in p.groupby(['parent','clock','horizon']):
      base=g[g.model.eq('parent')].set_index('day')
      for model,t in g.groupby('model'):
       if model=='parent':continue
       t=t.set_index('day');common=base.index.intersection(t.index);z=t.loc[common].sort_index();b=base.reindex(z.index)
       for metric in METRICS:
        diff=b[metric]-z[metric];row=dict(parent=key[0],clock=key[1],horizon=key[2],model=model,metric=metric,n=len(z),parent_mean=b[metric].mean(),candidate_mean=z[metric].mean(),gain=diff.mean(),early_gain=diff[z.cohort.eq('early')].mean(),later_gain=diff[z.cohort.eq('later')].mean(),active_n=int((z.n_train>=40).sum()),active_gain=diff[z.n_train>=40].mean())
        for bl in [21,42]:row[f'low{bl}'],row[f'high{bl}']=ci(diff,bl)
        pg=[]
        for phase in range(int(key[2])):
         dd=diff[[pos[x]%int(key[2])==phase for x in z.index]]
         if len(dd):pg.append(dd.mean());phases.append(dict(parent=key[0],clock=key[1],horizon=key[2],model=model,metric=metric,phase=phase,n=len(dd),gain=dd.mean()))
        row['positive_phase_fraction']=np.mean(np.array(pg)>0);intervals.append(row)
    write('comparison/paired-intervals.csv',pd.DataFrame(intervals));write('comparison/phases.csv',pd.DataFrame(phases));write('comparison/complete.csv',aggregate(d,['parent','clock','horizon','model']));write('comparison/active-only.csv',aggregate(d[d.n_train>=40],['parent','clock','horizon','model']))
    for cohort in ['early','later']:write('comparison/'+cohort+'.csv',aggregate(d[d.cohort.eq(cohort)],['parent','clock','horizon','model']))
    band=read_csv(OUT/'scores/bands.csv.gz');write('comparison/information-lifetime.csv',aggregate(band,['parent','clock','model','first','last']));band_iv=[];pop=read_csv(OUT/'database/original-populations.csv');cohorts=pop[pop.horizon.eq(5)].set_index('day').cohort.to_dict()
    for (parent,clock,first,last),g in band.groupby(['parent','clock','first','last']):
      base=g[g.model.eq('parent')].set_index('day')
      for model,v in g.groupby('model'):
       if model=='parent':continue
       t=v.set_index('day').sort_index();b=base.reindex(t.index)
       for metric in ['up_crps','down_crps','share_crps']:
        diff=b[metric]-t[metric];rr=dict(parent=parent,clock=clock,first=first,last=last,model=model,metric=metric,n=len(t),gain=diff.mean(),later_gain=diff[[cohorts[x]=='later' for x in t.index]].mean())
        for bl in [21,42]:rr[f'low{bl}'],rr[f'high{bl}']=ci(diff,bl)
        band_iv.append(rr)
    write('comparison/information-lifetime-intervals.csv',pd.DataFrame(band_iv))
    share=read_csv(OUT/'scores/share-controls.csv.gz');write('comparison/share-controls.csv',aggregate(share,['parent','clock','horizon','model']))
    rep=read_csv(OUT/'replay/asymmetry-properties.csv');mom=[]
    for key,g in rep.groupby(['parent','clock']):
      for c in [x for x in rep if x.startswith('change_')]:mom.append(dict(parent=key[0],clock=key[1],quantity=c[7:],mean_change=g[c].mean(),mean_abs_change=g[c].abs().mean(),max_abs_change=g[c].abs().max(),min_change=g[c].min(),max_change=g[c].max()))
    write('comparison/V30-moment-changes.csv',pd.DataFrame(mom));cal=[]
    # Simple mechanism associations, with no feature/horizon selection or new fit.
    design=np.load(OUT/'models/designs.npz');associations=[];days=design['days'];position={day:j for j,day in enumerate(days)}
    for (parent,clock,first,last),g in band[band.model.eq('parent')].groupby(['parent','clock','first','last']):
      jj=np.array([position[x] for x in g.day]);X=design[parent+'|'+clock+'|X'][jj]
      for k,label in enumerate(['past21_down_balance','known_signed_shock','lagged_option_skew']):
       valid=np.isfinite(X[:,k])&np.isfinite(g.share_actual.to_numpy());corr=np.corrcoef(X[valid,k],g.share_actual.to_numpy()[valid])[0,1] if valid.sum()>2 else np.nan;associations.append(dict(parent=parent,clock=clock,first=first,last=last,feature=label,n=int(valid.sum()),pearson_actual_downshare=corr,note='Descriptive association; no selected predictive-successclaim'))
    write('comparison/asymmetry-source-lifetime.csv',pd.DataFrame(associations))
    for key,g in p.groupby(['parent','clock','horizon','model']):
      for side in ['upvar','downvar','share','endpoint']:
       hist,_=np.histogram(g[side+'_pit'],np.linspace(0,1,11))
       for j,n in enumerate(hist):cal.append(dict(parent=key[0],clock=key[1],horizon=key[2],model=key[3],side=side,bin_left=j/10,count=n,total=len(g),fraction=n/len(g)))
    write('calibration/PIT.csv',pd.DataFrame(cal));print('Cohorts/phases/intervals/calibration summarized',len(intervals),flush=True)

if __name__=='__main__':main()
