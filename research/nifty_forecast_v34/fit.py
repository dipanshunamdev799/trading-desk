"""Date-weighted chronological regression. Common-design multiple-world RHS shares exact algebra."""
from .common import *
BASE=['time_fraction','log_duration','gap','prefix_return','ret1','ret5','ret15','ret30','ret60','log_prefix_rate','price_r1','price_r5','price_r21','price_logsig','hf_logrv','hf_logrv5','hf_logrv21','expected_gap','iv_prev','live_dist_call','live_dist_put','live_dte','dist_round_up','dist_round_down']
GROUPS={
 'surprise':['opening_surprise','surprise_z','surprise_abs','surprise_x_trend','surprise_x_prefix','surprise_x_vol'],
 'MTF':['tf1_ema5_slope','tf5_ema5_slope','tf15_ema5_slope','tf30_ema5_slope','tf60_ema5_slope','tf15_sma20_slope','tf15_distance20','tf15_accel','tf5_rsi','trend_agreement','pullback_interaction','exhaustion_interaction'],
 'structure':['dist_prev_high','dist_prev_low','dist_week_high','dist_week_low','dist_OR15_high','dist_OR15_low','break_OR15_high','reject_OR15_high','break_prev_high','reject_prev_high','dist_confirmed_high','near_prev_high'],
 'domestic':['lead_bank','lead_finance','lead_it','lead_auto','lead5_bank','lead15_bank','lead15_it','basket_above','basket_dispersion','basket_last5','basket_last15','basket_concentration'],
 'derivatives':['live_oi_pc','live_vol_pc','live_call_hhi','live_put_hhi','live_call_near_share','live_put_near_share','live_call_vol_oi','live_put_vol_oi','live_strength_call','live_strength_put','front_oi_change_over_volume','fut_volume_z'],
 'global':['foreign_intra_nikkei','foreign_intra_hsi','foreign_intra_spx','foreign_intra_us_tech','foreign_intra_brent','foreign_intra_fx','global_current_japan','global_current_hong_kong','global_disagreement','oil_rupee','gold_equity','global_x_surprise'],
 'context':['FII_index_futures_own_ratio','FII_index_futures_d1','FII_index_futures_d5','DII_index_futures_own_ratio','count9','earnings9','fund_surprise','reaction_mean'],
 **{'memory_'+s:[f'mem_{s}_{c}' for c in ['gaperror','basis','rth','closing','risk','semivar','futures','global']] for s in ['equal','linear','exponential','volnorm','reliability']}}

def frame():
    a=read(OUT/'database/cases.csv.gz');f=read(OUT/'database/features.csv.gz');cols=['day','clock']+[c for c in f if c not in a];d=a.merge(f[cols],on=['day','clock'],validate='many_to_one').sort_values('case').reset_index(drop=True);d['log_duration']=np.log(d.duration/375);assert np.array_equal(d.case,np.arange(len(d)))
    for c in BASE+[c for v in GROUPS.values() for c in v]:
      if c not in d:d[c]=np.nan
    return d
def weights(dates):
    _,inv,count=np.unique(dates,return_inverse=True,return_counts=True);return 1/count[inv]
def normalize(a,w):
    active=[];seen=set();med=[];center=[];sd=[]
    for j in range(a.shape[1]):
      v=a[:,j];ok=np.isfinite(v)
      if w[ok].sum()<max(8,.15*w.sum()):continue
      m=float(np.median(v[ok]));z=np.where(ok,v,m);c=float(np.sum(w*z)/w.sum());s=float(np.sqrt(np.sum(w*(z-c)**2)/w.sum()))
      if s<1e-12:continue
      key=np.round((z-c)/s,10).tobytes()
      if key in seen:continue
      seen.add(key);active.append(j);med.append(m);center.append(c);sd.append(s)
    return dict(active=np.array(active,int),median=np.array(med),center=np.array(center),sd=np.array(sd))
def design(a,st):
    a=a[:,st['active']];z=(np.where(np.isfinite(a),a,st['median'])-st['center'])/st['sd'];return np.c_[np.ones(len(a)),np.clip(z,-5,5)]
def ridge_many(X,y,w,test,penalties=PENALTIES):
    st=normalize(X,w);A=design(X,st);T=design(test,st);XX=(A.T*w)@A;rhs=(A.T*w)@y;coef=[];pred=[];train=[]
    for p in penalties:
      b=np.linalg.solve(XX+np.diag([0.]+[p]*(A.shape[1]-1)),rhs);coef.append(b);pred.append(T@b);train.append(A@b)
    return np.stack(pred),np.stack(train),np.stack(coef),st
def fit_many(X,y,dates,test):
    if y.ndim==1:y=y[:,None]
    unique=np.unique(dates);assert len(unique)>=MIN_DATES;w=weights(dates);cut=max(33,int(.8*len(unique)));validation=np.arange(len(dates))[dates>=unique[cut]] if cut<len(unique) else np.array([],int);inner=np.flatnonzero(dates<unique[cut-1]) if cut<len(unique) else np.array([],int)
    choose=np.ones(y.shape[1],int);vl=None
    if len(np.unique(dates[inner]))>=32 and len(np.unique(dates[validation]))>=6:
      v,_,_,_=ridge_many(X[inner],y[inner],weights(dates[inner]),X[validation]);vw=weights(dates[validation]);loss=np.sum((v-y[validation][None,:,:])**2*vw[None,:,None],axis=1)/vw.sum();choose=loss.argmin(axis=0);vl=loss.min(axis=0)
    pred,train,coef,st=ridge_many(X,y,w,test);W=y.shape[1];b=coef[choose,:,np.arange(W)].T;mu=np.stack([pred[choose[j],:,j] for j in range(W)],axis=1);fitted=np.stack([train[choose[j],:,j] for j in range(W)],axis=1);res=y-fitted;infl=np.ones(W)
    if vl is not None:infl=np.clip(np.sqrt(vl/np.maximum(np.sum(res*res*w[:,None],axis=0)/w.sum(),1e-12)),1,2)
    st.update(coef=b,penalty=np.array(PENALTIES)[choose],residual_inflation=infl,validation_loss=vl,inner_dates=int(len(np.unique(dates[inner]))),validation_dates=int(len(np.unique(dates[validation]))),training_dates=len(unique),training_rows=len(X))
    return mu,res*infl[None,:],st

def cells(d):return d.clock.astype(str)+'_'+d.horizon.astype(str)
def har_features(d,Yrisk):
    """Each hypothetical world rebuilds same-clock/H risk lags using prior dates only."""
    W=Yrisk.shape[1];fixed=d[['log_prefix_rate','time_fraction','log_duration','gap','hf_logrv','hf_logrv5','hf_logrv21']].to_numpy(float);out=np.broadcast_to(fixed[:,None,:],(len(d),W,len(fixed[0]))).copy();lags=[]
    keys=cells(d)
    for n in [1,5,21]:
      v=np.full_like(Yrisk,np.nan)
      for key in keys.unique():
        ii=np.flatnonzero(keys.eq(key));a=pd.DataFrame(np.exp(Yrisk[ii])).shift().rolling(n,min_periods=1).mean();v[ii]=np.log(a.to_numpy().clip(1e-12))
      lags.append(v)
    return np.concatenate([out,np.stack(lags,axis=2)],axis=2)

def permutations(d,worlds):
    dates=sorted(d.day.unique());patterns=d.groupby('day').apply(lambda x:'|'.join(sorted((x.clock.astype(str)+'_'+x.horizon.astype(str)).tolist())),include_groups=False).to_dict();compact=list(d[['day','clock','horizon','case']].itertuples(index=False,name=None));lookup={(day,clock,h):case for day,clock,h,case in compact};P=[]
    for world in worlds:
      if world==0:P.append(np.arange(len(d)));continue
      rng=np.random.default_rng(SEED+101*int(world));mapping={day:day for day in dates};L=21 if world%2 else 42
      strata={}
      for day in dates:strata.setdefault((day<=DEV_END,patterns[day]),[]).append(day)
      for jj in strata.values():
        a=np.array(jj);rotation=int(rng.integers(len(a)));rolled=np.roll(a,rotation);blocks=[rolled[k:k+L] for k in range(0,len(a),L)];rng.shuffle(blocks);mapped=np.roll(np.concatenate(blocks),-rotation);mapping.update(dict(zip(a,mapped)))
      P.append(np.array([lookup[(mapping[day],clock,h)] for day,clock,h,case in compact],int))
    return np.stack(P,axis=1)

def folds(d,development_only=False):
    unique=sorted(d.day.unique());out=[]
    for month in sorted(set(day[:7] for day in unique)):
      if development_only and month>'2025-12':continue
      valid=[day for day in unique if day[:7]==month and len([x for x in unique if x<day])>=MIN_DATES]
      if not valid:continue
      day=valid[0];past=[s for s in unique if s<day][-MAX_DATES:];ii=np.flatnonzero(d.day.isin(past));jj=np.flatnonzero(d.day.str[:7].eq(month)&d.day.ge(day));assert (d.label_mature_ns.iloc[ii]<d.decision_ns.iloc[jj].min()).all();out.append((month,ii,jj))
    return out

def primary(d):return d.clock.isin(PRIMARY_CLOCKS)&d.horizon.isin(PRIMARY_H)&~d.special

def donor_quantiles(d,ii,res,jj):
    """One residual bank perclock/H from trainingdates only; fallback sameH then pooled."""
    out={};keys=cells(d);trainkeys=keys.iloc[ii].to_numpy()
    for key in keys.iloc[jj].unique():
      m=trainkeys==key
      if m.sum()<20:m=d.horizon.iloc[ii].to_numpy()==int(key.split('_')[-1])
      if m.sum()<20:m=np.ones(len(ii),bool)
      out[key]=np.quantile(res[m],Q,axis=0)
    return out
