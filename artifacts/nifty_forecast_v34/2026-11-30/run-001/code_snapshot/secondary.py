"""Bounded secondary controls. These cannot inherit the primary family's significance ranks."""
from .engine import source_columns
from .scoring import *
from scipy.special import expit

def logistic(X,Y,dates,T):
    w=weights(dates);st=normalize(X,w);A=design(X,st);B=design(T,st);coef=np.zeros((A.shape[1],Y.shape[1]));rate=np.clip(np.average(Y,axis=0,weights=w),.001,.999);coef[0]=np.log(rate/(1-rate));reg=np.diag([.5]+[85.]*(len(coef)-1))
    for _ in range(10):
      pp=expit(A@coef)
      for k in range(Y.shape[1]):coef[:,k]-=np.linalg.solve((A.T*(w*np.maximum(pp[:,k]*(1-pp[:,k]),1e-5)))@A+reg,A.T@(w*(pp[:,k]-Y[:,k]))+reg@coef[:,k])
    st['coef']=coef;st['penalty']=85.;st['iterations']=10;return expit(B@coef),st

def classifications():
    from sklearn.tree import DecisionTreeRegressor
    d=frame();keys=cells(d);labels=['magnitude25','magnitude50','magnitude75','trend','range_bound','reversal'];Y=d[labels].to_numpy(float);extra=[]
    for key in keys.unique():
      ids=np.flatnonzero(keys.eq(key));v=d.range.iloc[ids].shift().rolling(21,min_periods=10).median();extra.append((ids,v.to_numpy()))
    med=np.full(len(d),np.nan)
    for ids,v in extra:med[ids]=v
    # These labels use only the preceding21same-clock/H ranges to define expansion.
    d['expansion']=(d.range.to_numpy()>1.5*med).astype(float);d['narrow']=(d.range.to_numpy()<.75*med).astype(float);d.loc[~np.isfinite(med),['expansion','narrow']]=np.nan;labels+=['expansion','narrow'];Y=d[labels].to_numpy(float);out=[];states=[];reg=json.loads((OUT/'candidate-registration.json').read_text());rich=list(dict.fromkeys(BASE+sum([GROUPS[k] for k in sorted(set(sum(reg['nominated'].values(),[])))],[])))
    save('secondary/registration.json',dict(utc=now(),role='Exploratory secondary models; no primary qualification or selection-adjusted p-value applies',classifiers='Fixed penalty85 IRLS10 and depth2 multioutput regression tree; dateweights; no hyperparameter search',features={'base':BASE,'rich':rich},labels=labels,expansion='Future range >1.5 times preceding21sameclock/H median; narrow <.75. All class labels are overlapping, not a partition.',ablations='MTF/domestic/structure/F&O/global/surprise addedsource delayedonewholetradingdate or assignedseededpast-date snapshot atsameclock; developmentnominatedcombination removeonegroup; memorywindows1/5/21 versus registered7schemes. Bufferedmark and nextpublishedminute labels refit separately.'))
    for month,ii,jj in folds(d):
      ii=ii[np.isfinite(Y[ii]).all(axis=1)];jj=jj[(d.day.iloc[jj]>DEV_END).to_numpy()&primary(d).iloc[jj].to_numpy()]
      if not len(jj) or len(np.unique(d.i.iloc[ii]))<40:continue
      for model,cols in [('base',BASE),('rich',rich)]:
        X=d[cols].to_numpy(float);p,st=logistic(X[ii],Y[ii],d.i.iloc[ii].to_numpy(),X[jj]);states.append(dict(month=month,model='logit_'+model,labels=labels,columns=cols,training_case_ids=ii,**st));s=normalize(X[ii],weights(d.i.iloc[ii]));A=design(X[ii],s)[:,1:];T=design(X[jj],s)[:,1:];tree=DecisionTreeRegressor(max_depth=2,min_samples_leaf=max(50,len(ii)//12),random_state=SEED);tree.fit(A,Y[ii],sample_weight=weights(d.i.iloc[ii]));pt=tree.predict(T);states.append(dict(month=month,model='tree_'+model,scaler=s,columns=cols,training_case_ids=ii,children_left=tree.tree_.children_left,children_right=tree.tree_.children_right,feature=tree.tree_.feature,threshold=tree.tree_.threshold,value=tree.tree_.value))
        for name,pr in [('logit_'+model,p),('tree_'+model,pt)]:
          for k,label in enumerate(labels):
            prob=np.clip(pr[:,k],1e-6,1-1e-6);a=d.iloc[jj][['case','day','clock','horizon','segment']].copy();a['model']=name;a['event']=label;a['actual']=Y[jj,k];a['probability']=prob;a['brier']=(prob-Y[jj,k])**2;a['logloss']=-(Y[jj,k]*np.log(prob)+(1-Y[jj,k])*np.log1p(-prob));out.append(a)
      for key in keys.iloc[jj].unique():
        ids=jj[keys.iloc[jj].eq(key).to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()];hist=hist if len(hist)>=20 else ii;rate=Y[hist].mean(axis=0)
        for k,label in enumerate(labels):
          a=d.iloc[ids][['case','day','clock','horizon','segment']].copy();a['model']='history';a['event']=label;a['actual']=Y[ids,k];a['probability']=rate[k];a['brier']=(rate[k]-Y[ids,k])**2;pc=np.clip(rate[k],1e-6,1-1e-6);a['logloss']=-(Y[ids,k]*np.log(pc)+(1-Y[ids,k])*np.log1p(-pc));out.append(a)
      print('Secondary class probabilities',month,flush=True)
    write('secondary/classifications.csv.gz',pd.concat(out,ignore_index=True));save('secondary/classifier-fits.json',states)

def controls():
    d=frame();keys=cells(d);PH=np.load(OUT/'models/actual-HAR-mean.npz')['logmean'];out=[];states=[];reg=json.loads((OUT/'candidate-registration.json').read_text());days=sorted(d.day.unique());position={v:i for i,v in enumerate(days)};rng=np.random.default_rng(SEED+17);randomday={day:days[int(rng.integers(0,position[day]))] if position[day] else day for day in days};first=d.drop_duplicates(['day','clock']).set_index(['day','clock']);variants={}
    for group in ['surprise','MTF','structure','domestic','derivatives','global']:
      for mode in ['delay1','past_random']:
        f=d.copy(deep=False);fs=GROUPS[group];mapping={day:(days[max(0,position[day]-1)] if mode=='delay1' else randomday[day]) for day in days};ix=pd.MultiIndex.from_arrays([d.day.map(mapping),d.clock]);f[fs]=first.reindex(ix)[fs].to_numpy();variants[group+'_'+mode]=(f,[group])
    for kind,groups in reg['nominated'].items():
      for g in groups:variants[f'{kind}_remove_{g}']=(d,[k for k in groups if k!=g])
    # Use exactly the same source memory series and past shifts as the seven-day comparison.
    memory=read(OUT/'database/seven-session-memory.csv').set_index('day');one=d.drop_duplicates(['day','clock']).copy()
    # A seven-weight exponential is invertible to the one-day observations after warm-up.
    # Do not pretend inversion gives authentic missing observations: use underlying daily sources instead.
    daily=read(prior(25)/'database/daily-observations.csv',index_col=0);hf=read(prior(27)/'database/daily-realized-measures.csv',index_col=0);old=read(V33/'database/panel.csv.gz');old=old[old.clock.eq('0855')].sort_values('i');pre=read(V33/'models/core-scores.csv.gz');pre=pre[pre.clock.eq('0855')&pre.target.eq('gap')&pre.model.eq('control')].set_index('day');raw=pd.DataFrame(index=daily.index);raw['gaperror']=np.expm1(daily.overnight_log)-pre['mean'].reindex(daily.index);raw['basis']=old.gift_cash_basis.diff().to_numpy();raw['rth']=daily.regular_log;raw['closing']=old.close_location.to_numpy();raw['risk']=np.log(hf.rv_5m_ss.clip(lower=1e-12));raw['semivar']=np.log((hf.rs_pos_5m+1e-10)/(hf.rs_neg_5m+1e-10));raw['futures']=old.FII_index_futures_d1.to_numpy();raw['global']=old.global_us_r1.to_numpy()
    for n in [1,5,21]:
      f=d.copy(deep=False);hist=raw.shift().rolling(n,min_periods=n).mean();fs=[]
      for col in raw:dest=f'memory_window_{col}';f[dest]=d.day.map(hist[col]);fs.append(dest)
      variants[f'memory_window{n}']=(f,fs)
    for label,col in [('buffered','buffered_log'),('next_reported_minute','lag_log')]:
      variants[label]=(d,[])
    for month,ii,jj in folds(d):
      jj=jj[(d.day.iloc[jj]>DEV_END).to_numpy()&primary(d).iloc[jj].to_numpy()];trainrisk=ii[np.isfinite(PH[ii])]
      if not len(jj):continue
      for model,(f,groups) in variants.items():
        for kind in ['return','risk']:
          if model in ['buffered','next_reported_minute'] and kind=='risk':continue
          if model.startswith('return_remove') and kind!='return' or model.startswith('risk_remove') and kind!='risk':continue
          ids=ii if kind=='return' else trainrisk
          if len(np.unique(d.i.iloc[ids]))<40:continue
          cols=BASE+groups if model.startswith('memory_window') else source_columns(f,groups,ids);X=f[cols].to_numpy(float);response=d.y_return.to_numpy() if kind=='return' else d.y_risk.to_numpy()-PH
          if model in ['buffered','next_reported_minute']:response=100*d['buffered_log' if model=='buffered' else 'lag_log'].to_numpy()/np.sqrt(d.duration.to_numpy()/375)
          mu,res,st=fit_many(X[ids],response[ids,None],d.i.iloc[ids].to_numpy(),X[jj]);banks=donor_quantiles(d,ids,res,jj);records=[]
          for key in keys.iloc[jj].unique():
            pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ks=jj[pos];center=mu[pos,0];scale=np.ones(len(ks))
            if kind=='return':
              hist=ii[keys.iloc[ii].eq(key).to_numpy()];scale=np.clip(np.sqrt(np.exp(PH[ks])/np.mean(np.exp(d.y_risk.iloc[hist]))),.5,2.)
            else:center=center+PH[ks]
            records.append(dict(cell=key,case_ids=ks,mu=center,scale=scale,residual_quantiles=banks[key][:,0]))
          rec=dict(month=month,model=model,target=kind,records=records);save(f'laws/secondary/{kind}-{model}-{month}.json',rec);sc=recipe_scores(d,rec,kind,model)
          if model in ['buffered','next_reported_minute']:
            # Recompute against the separately fitted label, not against fixed-future outcomes.
            altered=d.copy();altered['fixed_log']=d['buffered_log' if model=='buffered' else 'lag_log'];sc=recipe_scores(altered,rec,kind,model);sc['target']=model
          out.append(sc);states.append(dict(month=month,model=model,target=kind,columns=cols,training_case_ids=ids,**st))
      print('Source controls, memory and clock target sensitivity',month,flush=True)
    write('secondary/controls.csv.gz',pd.concat(out,ignore_index=True));save('secondary/control-fits.json',states)

if __name__=='__main__':
    import sys
    classifications() if sys.argv[1]=='classes' else controls()
