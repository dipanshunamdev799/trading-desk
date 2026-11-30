from .common import *
from .core import *
def main():
 data=read_csv(OUT/'autopsy/parent-cases.csv.gz');rows=[];deps=[];banks={p.stem:dict(np.load(p)) for p in (OUT/'parents').glob('*.npz')};m=read_csv(OUT/'database/daily.csv',index_col=0)
 for j,q in enumerate(data.itertuples()):
  a=banks[q.day][q.parent];hh=H.index(q.horizon);i=m.index.get_loc(q.day);r=m.daily_log.iloc[i+1:i+q.horizon+1].to_numpy();yy=[252*np.mean(np.maximum(r,0)**2),252*np.mean(np.minimum(r,0)**2)];w=np.full(len(a),1/len(a));rng=np.random.default_rng(SEED+j)
  for k,label in [(0,'upside'),(1,'downside')]:
   x=a[:,hh,k];y=yy[k];mu=x.mean();left=np.mean(x<y);right=np.mean(x<=y);row=dict(day=q.day,parent=q.parent,clock=q.clock,horizon=q.horizon,cohort=q.cohort,risk_state=q.risk_state,side=label,actual=y,mean=mu,median=np.median(x),mean_error=mu-y,median_error=np.median(x)-y,CRPS=crps(x,w,y),zero_mass=np.mean(x==0),pit=left+rng.random()*(right-left),predictive_sd=x.std(),skew=np.mean((x-mu)**3)/max(np.var(x),1e-15)**1.5)
   for level in LEVELS:
    alpha=1-level;lo,hi=quant(x,w,[alpha/2,1-alpha/2]);row.update({f'cover{int(level*100)}':int(lo<=y<=hi),f'width{int(level*100)}':hi-lo,f'interval{int(level*100)}':hi-lo+2/alpha*(max(lo-y,0)+max(y-hi,0))})
   rows.append(row)
  U,D,V,E=a[:,hh].T;vr5=a[:,0,2];vr21=a[:,1,2];cov=lambda x,y:np.mean((x-x.mean())*(y-y.mean()));actualE=np.expm1(r.sum());rr=m.daily_log.iloc[i+1:i+22].to_numpy();y21=252*np.mean(rr**2) if len(rr)==21 else np.nan;deps.append(dict(day=q.day,parent=q.parent,clock=q.clock,horizon=q.horizon,cohort=q.cohort,UD_cov=cov(U,D),UD_cross_error=(yy[0]-U.mean())*(yy[1]-D.mean())-cov(U,D),endpoint_variance_cov=cov(E,V),endpoint_variance_cross_error=(actualE-E.mean())*(q.actual_variance-V.mean())-cov(E,V),weekly_monthly_cov=cov(vr5,vr21),weekly_monthly_cross_error=(252*np.mean(m.daily_log.iloc[i+1:i+6].to_numpy()**2)-vr5.mean())*(y21-vr21.mean())-cov(vr5,vr21)))
 write('autopsy/side-cases.csv.gz',pd.DataFrame(rows));write('autopsy/dependence-cases.csv.gz',pd.DataFrame(deps));d=pd.DataFrame(rows);write('autopsy/side-cohorts.csv',d.groupby(['parent','clock','horizon','cohort','side']).mean(numeric_only=True).reset_index());hist=[]
 for key,g in d.groupby(['parent','clock','horizon','cohort','side']):
  counts,_=np.histogram(g.pit,np.linspace(0,1,11))
  for k,n in enumerate(counts):hist.append(dict(parent=key[0],clock=key[1],horizon=key[2],cohort=key[3],side=key[4],bin_left=k/10,count=n,total=len(g)))
 write('autopsy/randomized-PIT-histograms.csv',pd.DataFrame(hist));save('autopsy/complete.json',dict(utc=now(),before_new_fitting=True,side_rows=len(rows),dependence_rows=len(deps),discrete_PIT='F(y-)+seededU*(F(y)-F(y-)); reproducible; no naivecontinuousuniformitypvalue',diagnostic_selection=False));print('Fullforecasterrorautopsy saved',len(rows),flush=True)
if __name__=='__main__':main()
