from .common import *
from research.nifty_forecast_v31.summarize import ci
def aggregate(d,keys):
 g=d.groupby(keys);a=g.mean(numeric_only=True);a['n']=g.size();return a.reset_index()
def main():
 d=pd.concat([read_csv(OUT/'scores/static.csv.gz'),read_csv(OUT/'scores/conditional.csv.gz')],ignore_index=True);write('comparison/complete.csv',aggregate(d,['representation','parent','clock','horizon','model']));iv=[];ph=[];m=read_csv(OUT/'database/daily.csv',index_col=0);pos=dict(zip(m.index,range(len(m))))
 for key,g in d.groupby(['representation','parent','clock','horizon']):
  base=g[g.model.eq('B0')].set_index('day')
  for model,v in g.groupby('model'):
   if model=='B0':continue
   v=v.set_index('day').sort_index();b=base.reindex(v.index)
   for metric in ['rv_crps','variance_crps','interval80','interval90']+(['joint','up_crps','down_crps','endpoint_crps'] if key[0]=='joint' else []):
    diff=b[metric]-v[metric];q=dict(representation=key[0],parent=key[1],clock=key[2],horizon=key[3],model=model,metric=metric,n=len(v),parent_mean=b[metric].mean(),candidate_mean=v[metric].mean(),gain=diff.mean(),early_gain=diff[v.cohort.eq('early')].mean(),later_gain=diff[v.cohort.eq('later')].mean())
    for bl in [21,42]:q[f'low{bl}'],q[f'high{bl}']=ci(diff,bl)
    gains=[]
    for phase in range(key[3]):
     dd=diff[[pos[x]%key[3]==phase for x in v.index]]
     if len(dd):gains.append(dd.mean());ph.append(dict(**{k:q[k] for k in ['representation','parent','clock','horizon','model','metric']},phase=phase,n=len(dd),gain=dd.mean()))
    q['positive_phase_fraction']=np.mean(np.array(gains)>0);iv.append(q)
 write('comparison/paired-intervals.csv',pd.DataFrame(iv));write('comparison/phases.csv',pd.DataFrame(ph))
 for cohort in ['early','later']:write('comparison/'+cohort+'.csv',aggregate(d[d.cohort.eq(cohort)],['representation','parent','clock','horizon','model']))
 hi=pd.concat([read_csv(OUT/'scores/highres-static.csv.gz'),read_csv(OUT/'scores/highres-conditional.csv.gz')],ignore_index=True);keys=['representation','parent','clock','horizon','model','scenarios'];write('comparison/convergence-scores.csv',aggregate(hi,keys));cg=[]
 for key,g in hi.groupby(['representation','parent','clock','horizon','scenarios']):
  base=g[g.model.eq('B0')].set_index('day')
  for model,v in g.groupby('model'):
   if model=='B0':continue
   v=v.set_index('day');diff=base.rv_crps.reindex(v.index)-v.rv_crps;cg.append(dict(representation=key[0],parent=key[1],clock=key[2],horizon=key[3],scenarios=key[4],model=model,gain=diff.mean(),later_gain=diff[v.cohort.eq('later')].mean()))
 write('comparison/convergence-gains.csv',pd.DataFrame(cg));at=read_csv(OUT/'attribution/cases.csv.gz');write('comparison/attribution.csv',aggregate(at,['horizon','model']));un=read_csv(OUT/'uncertainty/cases.csv');write('comparison/uncertainty.csv',aggregate(un,['horizon','model']));print('Completecalibrationcomparisons',len(iv),flush=True)
if __name__=='__main__':main()
