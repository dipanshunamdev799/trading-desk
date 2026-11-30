"""Matched scores, calibration, dependence-aware uncertainty and explicit acceptance gates."""
from .models import *
from scipy.stats import spearmanr,ks_1samp,uniform
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from scipy.optimize import minimize

def ess(a,maxlag=42):
    a=np.asarray(a,float);a=a[np.isfinite(a)];n=len(a)
    if n<3 or np.std(a)<1e-12:return float(n)
    ac=[]
    for k in range(1,min(maxlag,n//3)+1):
      c=np.corrcoef(a[:-k],a[k:])[0,1]
      if not np.isfinite(c) or c<=0:break
      ac.append(c)
    return float(np.clip(n/(1+2*np.sum(ac)),1,n))
def block(a,k,seed=0,B=1000):
    a=np.asarray(a,float);a=a[np.isfinite(a)];n=len(a)
    if not n:return np.nan,np.nan
    rng=np.random.default_rng(SEED+seed+k);starts=rng.integers(0,n,size=(B,int(np.ceil(n/k))));ix=(starts[:,:,None]+np.arange(k))%n;v=a[ix.reshape(B,-1)[:,:n]].mean(axis=1);return tuple(np.quantile(v,[.025,.975]))
def cal(y,p):
    if len(y)<30 or len(np.unique(y))<2:return np.nan,np.nan
    z=logit(np.clip(p,1e-5,1-1e-5))
    if np.std(z)<1e-9:return np.nan,np.nan
    def obj(b):
      pr=np.clip(expit(b[0]+b[1]*z),1e-9,1-1e-9);return -np.sum(y*np.log(pr)+(1-y)*np.log(1-pr))+.0001*np.sum(b*b)
    r=minimize(obj,[0.,1.],method='BFGS');return float(r.x[0]),float(r.x[1])
def summarize(t,group):
    rows=[];bins=[]
    metrics=['brier','crps','log_loss','correct','mae','mean_ae','sq_error','bias','primary_loss','cover50','cover80','cover90','cover95','width80','width90','is80','is90','qlike','pit']
    for name,s in t.groupby(group,dropna=False):
      if not isinstance(name,tuple):name=(name,)
      row=dict(zip(group,name));row['n']=len(s)
      for k in metrics:
        if k in s:row[k]=s[k].mean()
      if 'sq_error'in row:row['rmse']=np.sqrt(row['sq_error'])
      if 'mae' in s:row['median_absolute_error']=s.mae.median()
      if 'mean' in s and s['mean'].notna().sum()>3:row['spearman']=spearmanr(s['mean'],s.actual,nan_policy='omit').statistic
      if 'pit' in s and s.pit.notna().sum()>20:row['pit_ks_distance']=ks_1samp(s.pit.dropna(),uniform.cdf).statistic
      directional=('target' in s and s.target.iloc[0] in ['gap','regular','daily','remaining','next_daily'])
      if directional:
        y=(s.actual.to_numpy()>0).astype(int);p=s.p_up.to_numpy();row.update(base_positive_rate=y.mean(),balanced_accuracy=balanced_accuracy_score(y,p>=.5),auc=roc_auc_score(y,p) if len(np.unique(y))>1 else np.nan,brier_skill_neutral=1-np.mean((p-y)**2)/.25,nonoverlap_daily_outcomes=len(s),outcome_ESS=ess(s.actual),loss_ESS=ess(s.brier));ci=cal(y,p);row.update(calibration_intercept=ci[0],calibration_slope=ci[1])
        for b in range(10):
          z=s[(s.p_up>=b/10)&(s.p_up<(b+1)/10 if b<9 else s.p_up<=1)]
          bins.append(dict(**dict(zip(group,name)),bin=b,n=len(z),forecast=z.p_up.mean(),observed=(z.actual>0).mean() if len(z) else np.nan))
      rows.append(row)
    return pd.DataFrame(rows),pd.DataFrame(bins)

def run():
    reg=json.loads((OUT/'candidate-registration.json').read_text());pieces=[]
    for name in ['core','clocks']:
      p=OUT/f'models/{name}-scores.csv.gz'
      if p.exists():pieces.append(read(p))
    t=pd.concat(pieces,ignore_index=True);assert not t.duplicated(['day','clock','target','model']).any();cf=t[t.day.gt(DEV_END)].copy();out,bins=summarize(cf,['clock','target','model']);write('evaluation/leaderboard-confirmatory.csv',out);write('evaluation/reliability-bins.csv',bins)
    full,_=summarize(t,['clock','target','model']);write('evaluation/leaderboard-all-origins.csv',full)
    cohort,_=summarize(cf,['clock','target','model','segment']);write('evaluation/cohorts.csv',cohort)
    cf['month']=cf.day.str[:7];month,_=summarize(cf,['clock','target','model','month']);write('evaluation/months.csv',month)
    # Fixed2025-only state cuts; no future outcome state selects forecasts.
    pan=read(OUT/'database/panel.csv.gz');states=[]
    for c in CLOCKS:
      q=pan[pan.clock.eq(c)];sd=q[q.day.le(DEV_END)].price_logsig.dropna();cut=float(sd.median())
      for r in q.itertuples():states.append(dict(day=r.day,clock=c,state='known_high_vol' if r.price_logsig>=cut else 'known_low_vol',expiry='near_expiry' if r.days_to_expiry<=3 else 'other',known_trend='positive_momentum' if r.price_r5>0 else 'negative_momentum'))
    st=cf.merge(pd.DataFrame(states),on=['day','clock']);state,_=summarize(st,['clock','target','model','state']);write('evaluation/states.csv',state)
    rows=[];candidates=['selected_ridge','selected_tree','best_single','equal_pool'];controls=['control','historical','neutral','momentum','reversal','price','latestGIFT','basisGIFT','Gaussian','Student','gap_conditional','HAR','raw_IV_mapped','GARCH','Gaussian_EGARCH','Student_EGARCH']
    for (c,key),group in cf[cf.clock.isin(CORE)].groupby(['clock','target']):
      for model in candidates:
        a=group[group.model.eq(model)].set_index('day')
        if not len(a):continue
        for parent in controls:
          b=group[group.model.eq(parent)].set_index('day');ix=a.index.intersection(b.index)
          if not len(ix):continue
          aa=a.loc[ix];bb=b.loc[ix];d=(bb.primary_loss-aa.primary_loss).to_numpy();cr=(bb.crps-aa.crps).to_numpy();later=aa.segment.eq('confirm_late').to_numpy();quarters=pd.to_datetime(ix).to_period('Q').astype(str);q=pd.Series(d,index=quarters).groupby(level=0).mean();th=reg['thresholds'][parent_key(key)];row=dict(clock=c,target=key,model=model,parent=parent,n=len(ix),nonoverlap_count=len(ix),gain=float(d.mean()),later_gain=float(d[later].mean()),positive_quarter_fraction=float((q>0).mean()),threshold=th,practical=bool(d.mean()>=th),crps_gain=cr.mean(),base_loss=bb.primary_loss.mean(),candidate_loss=aa.primary_loss.mean(),loss_difference_ESS=ess(d),cover80_error_change=abs(aa.cover80.mean()-.8)-abs(bb.cover80.mean()-.8),cover90_error_change=abs(aa.cover90.mean()-.9)-abs(bb.cover90.mean()-.9),width_ratio=aa.width80.mean()/max(bb.width80.mean(),1e-12),source='primary-confirmatory')
          for k in [5,10,21,42]:
            lo,hi=block(d,k);row[f'lower{k}']=lo;row[f'upper{k}']=hi
          row['basic_pass']=bool(row['practical'] and row['later_gain']>0 and row['positive_quarter_fraction']>=.6 and row['lower21']>0 and row['lower42']>0 and row['cover80_error_change']<=.02 and row['cover90_error_change']<=.02 and row['width_ratio']<=1.25);rows.append(row)
    write('evaluation/paired-comparisons.csv',pd.DataFrame(rows))
    g=read(OUT/'models/groups-scores.csv.gz');g=g[g.day.gt(DEV_END)];base=g[g.model.eq('control')][['day','target','primary_loss','crps']].rename(columns={'primary_loss':'base_loss','crps':'base_crps'});g=g[~g.model.eq('control')].merge(base,on=['day','target']);g['gain']=g.base_loss-g.primary_loss;g['crps_gain']=g.base_crps-g.crps
    write('evaluation/group-confirmatory.csv',g.groupby(['target','model','segment']).agg(n=('gain','size'),gain=('gain','mean'),crps_gain=('crps_gain','mean'),loss=('primary_loss','mean'),brier=('brier','mean'),accuracy=('correct','mean')).reset_index())
    # Pairwise correlations and group unique dimensions on development inputs only.
    q=pan[pan.clock.eq('0855')&pan.day.le(DEV_END)];corr=[]
    for g,fs in GROUPS.items():
      for h,hs in GROUPS.items():
        if h<=g:continue
        a=q.reindex(columns=fs);b=q.reindex(columns=hs);v=pd.concat([a.add_prefix('a_'),b.add_prefix('b_')],axis=1).corr().loc[a.add_prefix('a_').columns,b.add_prefix('b_').columns];best=v.abs().stack().sort_values(ascending=False)
        if len(best):corr.append(dict(group1=g,group2=h,max_abs_pair_correlation=best.iloc[0],feature1=best.index[0][0],feature2=best.index[0][1]))
    write('evaluation/redundancy.csv',pd.DataFrame(corr));print('Matched daily evaluation complete',len(rows),'comparisons',flush=True)

def joint():
    t=read(OUT/'scenarios/scores.csv.gz');t=t[t.day.gt(DEV_END)];a,_=summarize(t,['clock','target','model']);write('evaluation/joint-leaderboard.csv',a)
    events=read(OUT/'scenarios/barriers.csv.gz');events=events[events.day.gt(DEV_END)];b=events.groupby(['clock','model','threshold','side','survivor']).agg(n=('brier','size'),brier=('brier','mean'),probability=('probability','mean'),actual=('actual','mean')).reset_index();write('evaluation/barriers.csv',b);rows=[]
    for (clock,key),g in t.groupby(['clock','target']):
      p='prefix_only' if clock in INTRA else 'historical_joint';base=g[g.model.eq(p)].set_index('day')
      for model in ['control_joint','selected_joint']:
        a=g[g.model.eq(model)].set_index('day');ix=a.index.intersection(base.index);aa=a.loc[ix];bb=base.loc[ix];metric='brier' if aa.crps.isna().all() else 'crps';d=bb[metric]-aa[metric];row=dict(clock=clock,target=key,model=model,parent=p,n=len(ix),metric=metric,gain=d.mean(),later_gain=d[aa.segment.eq('confirm_late')].mean(),ESS=ess(d))
        for k in [5,10,21,42]:row[f'lower{k}'],row[f'upper{k}']=block(d.to_numpy(),k)
        rows.append(row)
    write('evaluation/joint-paired.csv',pd.DataFrame(rows));print('Joint scenario evaluation complete',len(rows),flush=True)

if __name__=='__main__':
    import sys
    joint() if len(sys.argv)>1 and sys.argv[1]=='joint' else run()
