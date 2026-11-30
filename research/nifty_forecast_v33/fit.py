"""Small chronological models. Explicit feature lists prevent labels from entering inputs."""
from .common import *
from scipy.special import expit,logit
from scipy.stats import norm,t as student

PRICE=['price_r1','price_r5','price_r21','price_logsig','price_atr']
GIFT=['gift_latest','gift_cash_basis','gift_past_bias']
PREFIX=['observed_gap','prefix_rth','prefix_last5','prefix_last15','prefix_rv']
GROUPS={
 'technical':['ema5_slope','ema21_slope','ema50_slope','sma21_lrslope','ema21_accel','ema21_distance','cross5_21','macd','rsi14','adx14','bbpos20','donchian20'],
 'previous':['close_location','upper_wick','lower_wick','body_range','prior_gap','prior_rth','last15','last30','last60','closing_accel','consecutive_closes','range_compression'],
 'domestic':['dom_niftybank','dom_niftyfinancialservices','dom_niftyit','dom_niftyauto','dom_niftymetal','dom_niftynext50_r5','dom_niftymidcap150_r5','dom_niftysmallcap250_r5'],
 'futures':['front_basis','curve_30d','roll_event','front_volume_share','front_oi_change_over_volume','ordinary_oi_5','fut_volume_z','price_oi_interaction'],
 'options':['oi_pc','oi_pc_change','vol_pc','call_hhi','put_hhi','call_peak_moneyness','put_peak_moneyness','call_near_share','put_near_share','option_dte','call_vol_oi','put_vol_oi'],
 'global':['global_us_r1','global_ndx_r1','global_russell_r1','global_japan_r1','global_hong_kong_r1','global_germany_r1','global_uk_r1','global_vix_r1'],
 'commodities':['cross_brent_front_r1','cross_gold_front_r1','cross_copper_front_r1','cross_silver_front_r1','cross_usdinr_r1','cross_dxy_r1','cross_usdjpy_r1','cross_eurusd_r1'],
 'breadth':['allEQ_advance','allEQ_dispersion','allEQ_up_concentration','allEQ_turnover_z','eq500_spread5','stock_equal','seed300_advance'],
 'participants':['FII_index_futures_own_ratio','FII_index_futures_d1','FII_index_futures_d5','DII_index_futures_own_ratio','Pro_index_futures_own_ratio','Client_index_futures_own_ratio','index_futures_detail_hhi','participant_volume_z'],
 'corporate':['count9','earnings9','fund_surprise','weighted_sign','sector_balanced','reaction_mean','reaction_dispersion','first_us_cpi'],
 'hf':['hf_logrv','hf_logrv5','hf_logrv21','prior_range','range_compression','last60'],
 'iv':['iv_prev','iv_skew','iv_term','vix_level','iv_gap'],
 'gift_detail':['gift_overnight_rv','gift_past_divergence','gift_cash_basis'],
 **{'gift7_'+k:['gift7_'+k] for k in ['equal','linear','exponential','volnorm','reliability']}}
TARGETS=['gap','regular','daily','logrv','logrange']
Q=(np.arange(160)+.5)/160

def data(c):
    x=read(OUT/'database/panel.csv.gz');x=x[x.clock.eq(c)].sort_values('i').reset_index(drop=True)
    y=read(OUT/'database/targets.csv').sort_values('i').reset_index(drop=True)
    for key in GROUPS:GROUPS[key]=[k for k in GROUPS[key] if k in x]
    return x,y
def columns(x,groups=(),price=True,gift=True):
    a=(PRICE if price else [])+(GIFT if gift else [])+(PREFIX if x.clock.iloc[0] in INTRA else [])
    for g in groups:a+=GROUPS[g]
    return list(dict.fromkeys(k for k in a if k in x))
def indices(x,y,i,key,window=MAX_TRAIN):
    good=(np.arange(len(x))<i)&(y.mature_ns.to_numpy()<x.decision_ns.iloc[i])&np.isfinite(y[key].to_numpy())
    if key in ['remaining','suffix_logrv','suffix_high','suffix_low']:good&=x.eligible.to_numpy(bool)
    return np.flatnonzero(good)[-window:]

def scaler(a):
    active=[];seen=set()
    for k in range(a.shape[1]):
      v=a[:,k];finite=np.isfinite(v)
      if finite.sum()<max(8,int(len(v)*.15)):continue
      med=np.nanmedian(v);filled=np.where(finite,v,med);s=np.std(filled)
      if not np.isfinite(s) or s<1e-12:continue
      key=np.round((filled-filled.mean())/s,10).tobytes()
      if key in seen:continue
      seen.add(key);active.append(k)
    a=a[:,active];med=np.nanmedian(a,axis=0);a=np.where(np.isfinite(a),a,med);center=a.mean(axis=0);sd=a.std(axis=0);return active,med,center,sd
def design(a,st):
    k,m,c,s=st;z=(np.where(np.isfinite(a[...,k]),a[...,k],m)-c)/s
    return np.c_[np.ones(len(z)),np.clip(z,-5,5)] if z.ndim==2 else np.r_[1.,np.clip(z,-5,5)]
def ridge(a,y,test,penalty):
    st=scaler(a);X=design(a,st);b=np.linalg.solve(X.T@X+np.diag([0.]+[penalty]*(X.shape[1]-1)),X.T@y)
    mu=X@b;v=design(test,st)@b
    return v,mu,dict(active=st[0],median=st[1],center=st[2],sd=st[3],coef=b,penalty=penalty)
def fit(a,y,test,nested=True,penalty=125.,tree=False):
    a=np.asarray(a,float);y=np.asarray(y,float);test=np.asarray(test,float)
    validation=[];p=penalty
    cut=max(32,int(len(y)*.8));stop=cut-1
    if nested and len(y)-cut>=8:
      for pp in PENALTIES:
        z,_,_=ridge(a[:stop],y[:stop],a[cut:],pp);validation.append((float(np.mean((y[cut:]-z)**2)),pp))
      p=min(validation)[1]
    v,mu,state=ridge(a,y,test,p);res=y-mu
    if tree:
      from sklearn.tree import DecisionTreeRegressor
      st=scaler(a);X=design(a,st)[:,1:];T=design(test,st)
      if X.shape[1]:
        tr=DecisionTreeRegressor(max_depth=2,min_samples_leaf=max(20,len(y)//6),random_state=SEED);tr.fit(X,y)
        tv=tr.predict(T[None,1:] if T.ndim==1 else T[:,1:]);v=.5*v+.5*(tv[0] if T.ndim==1 else tv);mu=.5*mu+.5*tr.predict(X);res=y-mu;state['tree']=dict(children_left=tr.tree_.children_left,children_right=tr.tree_.children_right,feature=tr.tree_.feature,threshold=tr.tree_.threshold,value=tr.tree_.value)
    inflation=1.
    if validation:
      inflation=float(np.clip(np.sqrt(min(validation)[0]/max(np.mean(res*res),1e-12)),1.,2.))
    res=res*inflation;state.update(validation=validation,residual_inflation=inflation,n=len(y))
    return float(v) if np.ndim(v)==0 else v,res,state
def atoms(mu,res,key):
    a=mu+np.quantile(res,Q)
    return np.exp(np.clip(a,-25,1)) if key in ['logrv','logrange','suffix_logrv'] else np.expm1(a)

def score(a,y,seed=0):
    a=np.sort(np.asarray(a,float));n=len(a);mean=float(a.mean());p=float((a>0).mean());pe=np.clip(p,1e-6,1-1e-6);qs=np.quantile(a,[.025,.05,.1,.25,.5,.75,.9,.95,.975]);crps=np.mean(np.abs(a-y))-np.dot(a,2*np.arange(n)-n+1)/n**2
    u=np.random.default_rng(SEED+seed).random();pit=float(((a<y).sum()+u*(a==y).sum())/n)
    out=dict(actual=float(y),mean=mean,median=float(qs[4]),p_up=p,brier=(p-(y>0))**2,log_loss=-np.log(pe if y>0 else 1-pe),correct=int((p>=.5)==(y>0)),mae=abs(qs[4]-y),mean_ae=abs(mean-y),sq_error=(mean-y)**2,bias=mean-y,crps=float(crps),pit=pit)
    for level,lo,hi in [(50,qs[3],qs[5]),(80,qs[2],qs[6]),(90,qs[1],qs[7]),(95,qs[0],qs[8])]:
      alpha=1-level/100;out.update({f'lo{level}':lo,f'hi{level}':hi,f'cover{level}':int(lo<=y<=hi),f'width{level}':hi-lo,f'is{level}':hi-lo+2/alpha*(max(lo-y,0)+max(y-hi,0))})
    for tau in [.1,.25,.5,.75,.9]:
      z=y-np.quantile(a,tau);out['pinball'+str(tau)]=max(tau*z,(tau-1)*z)
    if y>0 and mean>0:out['qlike']=y/mean-np.log(y/mean)-1
    return out

def one(x,y,i,key,cols,kind='ridge',window=MAX_TRAIN,full=False):
    ii=indices(x,y,i,key,window);yy=y[key].to_numpy();a=x.reindex(columns=cols).to_numpy(float)
    if len(ii)<MIN_TRAIN:return None
    state={};res=None
    if kind in ['historical','frequency','neutral']:
      mu=float(np.median(yy[ii]));res=yy[ii]-mu
      if kind=='neutral' and key not in ['logrv','logrange','suffix_logrv']:
        ab=np.quantile(np.abs(yy[ii]),(np.arange(80)+.5)/80);law=np.expm1(np.r_[ab,-ab]);return law,ii,state,0.,np.r_[ab,-ab]
    elif kind in ['momentum','reversal']:
      mu=.22*float(x.price_r1.iloc[i])*(1 if kind=='momentum' else -1);res=yy[ii]-np.median(yy[ii])
    elif kind in ['latestGIFT','basisGIFT'] and key=='gap':
      g=x.gift_latest.to_numpy();ii=ii[np.isfinite(g[ii])]
      if not np.isfinite(g[i]) or len(ii)<MIN_TRAIN:return None
      res=yy[ii]-g[ii];bias=np.median(res);mu=float(g[i]+(.85*bias if kind=='basisGIFT' else 0));res=res-bias
    elif kind in ['Gaussian','Student']:
      mu=np.mean(yy[ii]);sd=np.std(yy[ii]);law=mu+sd*(norm.ppf(Q) if kind=='Gaussian' else student.ppf(Q,6)*np.sqrt(4/6));return (np.exp(law) if key in ['logrv','logrange','suffix_logrv'] else np.expm1(law)),ii,dict(sd=sd),mu,law-mu
    else:
      mu,res,state=fit(a[ii],yy[ii],a[i],tree=kind=='tree');state['cols']=cols
    return atoms(mu,res,key),ii,state,mu,res
