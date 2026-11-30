"""Development-only feature screening and exact bounded primary registration."""
from .fit import *
def run():
    assert not (OUT/'candidate-registration.json').exists()
    x,y=data('0855');rows=[];threshold={};nominated={}
    for key in TARGETS:
      yy=y[key].to_numpy();isrisk=key.startswith('log');cols=columns(x);base=[];cache={}
      for i in np.flatnonzero(x.day.le(DEV_END)&x.eligible):
        z=one(x,y,i,key,cols)
        if z is None:continue
        a,ii,st,mu,res=z;sc=score(a,np.exp(yy[i]) if isrisk else np.expm1(yy[i]),i);loss=(np.log(max(a.mean(),1e-12))-yy[i])**2 if isrisk else sc['brier'];base.append(loss);cache[i]=loss
        rows.append(dict(day=x.day.iloc[i],i=i,target=key,group='control',loss=loss,crps=sc['crps'],p_up=sc['p_up'],n_train=len(ii)))
      for group in GROUPS:
        cols=columns(x,[group])
        for i,bloss in cache.items():
          z=one(x,y,i,key,cols)
          a,ii,st,mu,res=z;sc=score(a,np.exp(yy[i]) if isrisk else np.expm1(yy[i]),i);loss=(np.log(max(a.mean(),1e-12))-yy[i])**2 if isrisk else sc['brier']
          rows.append(dict(day=x.day.iloc[i],i=i,target=key,group=group,loss=loss,crps=sc['crps'],p_up=sc['p_up'],n_train=len(ii)))
      table=pd.DataFrame([r for r in rows if r['target']==key]);agg=table.groupby('group').loss.mean();gains=agg['control']-agg.drop('control');best=gains.sort_values(ascending=False).head(3);nominated[key]=best[best>0].index.tolist()
      threshold[key]=max(.0025,.01*np.mean(base)) if not isrisk else .02*np.mean(base)
      print('Development',key,'n',len(cache),'nominated',nominated[key],flush=True)
    out=pd.DataFrame(rows);write('development/group-scores.csv.gz',out);write('development/group-summary.csv',out.groupby(['target','group']).agg(n=('loss','size'),loss=('loss','mean'),crps=('crps','mean')).reset_index())
    save('candidate-registration.json',dict(utc=now(),before_confirmatory_scoring=True,development_last=DEV_END,source_panel_sha256=sha(OUT/'database/panel.csv.gz'),development_sha256=sha(OUT/'development/group-scores.csv.gz'),groups=GROUPS,nominated=nominated,primary_clocks=CORE,primitive_targets=TARGETS,models=['selected_ridge','selected_tree','equal_pool','best_single'],primary='Brier gap/regular/daily; squared log expected RV5 or range error forrisk primitive. Direction-dependent risk jointlaw secondary proper RV/range CRPS andQLIKE mandatory confirmation. Intraday remaining replacesregular; gap is observed and excluded from candidate direction claim.',thresholds=threshold,crps_return_floor=.00005,crps_relative=.02,penalties=PENALTIES,model_selection='Nominated group set fixed fromdevelopment. Bestsingle first nominated;selectedall up to3groups;tree depth2/minleaf>=20;equalpool averages selected/control empirical laws. Fit normalization/residual/nestedpenalty eachpastonly origin.',baseline_models=['historical','neutral','momentum','reversal','price','control','latestGIFT','basisGIFT','Gaussian','Student','gap_conditional','HAR','raw_IV'],all_clock_models=['historical','control','selected_ridge'],confirmation='2026Jan1–Nov17 exposed, min40 maturetrain; report full425ish pool separately; no use of confirmatory losses for nominations; allcomparisonmethod-locked topmodels. Pure selected historical leaderboard remains descriptive.',nulls='99full registered development+candidate reselections conditional on upstream rawsource transforms; recompute target-dependent GIFT reliability/bias inworld. Preserve common shuffled vector and dateblocks21/42; refit nested penalties, heads, residuallaws. Tree/equalpool included in familymaximum. Source and oldprotectedreference fitting conditional, explicit.'))
    print('Bounded V33 candidate family registered before2026 scoring',flush=True)
if __name__=='__main__':run()
