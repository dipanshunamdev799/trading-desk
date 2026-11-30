"""Exact distribution scores and fixed simple competitors, kept on identical target clocks."""
from .fit import *

def metrics(atoms,y,risk=False):
    a=np.sort(np.asarray(atoms,float),axis=1);y=np.asarray(y,float);n=a.shape[1];mu=a.mean(axis=1);p=(a>0).mean(axis=1);pclip=np.clip(p,.5/n,1-.5/n);out={}
    out['mean']=mu;out['actual']=y;out['crps']=np.abs(a-y[:,None]).mean(axis=1)-(a@(2*np.arange(1,n+1)-n-1))/n**2
    out['mean_ae']=abs(mu-y);out['mean_se']=(mu-y)**2;out['median_ae']=abs(np.median(a,axis=1)-y);out['pit']=((a<y[:,None]).sum(axis=1)+.5*(a==y[:,None]).sum(axis=1))/n
    for level in [80,90]:
      q=np.quantile(a,[(1-level/100)/2,(1+level/100)/2],axis=1);out[f'cover{level}']=((y>=q[0])&(y<=q[1])).astype(float);out[f'width{level}']=q[1]-q[0]
    if risk:
      z=y/np.maximum(mu,1e-16);out['qlike']=z-np.log(np.maximum(z,1e-30))-1;out['log_mse']=(np.log(np.maximum(mu,1e-16))-np.log(np.maximum(y,1e-16)))**2
    else:
      truth=y>0;out['p_up']=p;out['brier']=(p-truth)**2;out['logloss']=-(truth*np.log(pclip)+(~truth)*np.log1p(-pclip));out['correct']=((p>=.5)==truth).astype(float)
      for t in [.0025,.005,.0075]:
        prob=(abs(a)>=t).mean(axis=1);actual=(abs(y)>=t).astype(float);out[f'magnitude{int(t*10000)}_prob']=prob;out[f'magnitude{int(t*10000)}_brier']=(prob-actual)**2
      out['E_abs']=abs(a).mean(axis=1);out['E_square']=(a*a).mean(axis=1);out['absolute_error']=abs(abs(a).mean(axis=1)-abs(y));out['absolute_crps']=np.abs(abs(a)-abs(y[:,None])).mean(axis=1)-(np.sort(abs(a),axis=1)@(2*np.arange(1,n+1)-n-1))/n**2
    return out

def recipe_scores(d,rec,kind,model):
    out=[]
    for r in rec['records']:
      ii=np.array(r['case_ids'],int);center=np.asarray(r['mu']);scale=np.asarray(r['scale']);bank=np.asarray(r['residual_quantiles']);z=center[:,None]+scale[:,None]*bank[None,:];eff=d.duration.iloc[ii].to_numpy()/375
      a=np.exp(z)*eff[:,None] if kind=='risk' else np.expm1(z*np.sqrt(eff[:,None])/100);y=d.rv.iloc[ii].to_numpy() if kind=='risk' else np.expm1(d.fixed_log.iloc[ii].to_numpy());s=metrics(a,y,kind=='risk');f=d.loc[ii,['case','day','clock','horizon','duration','segment','special']].copy();f['model']=model;f['target']=kind;f=pd.concat([f,pd.DataFrame(s,index=f.index)],axis=1)
      out.append(f)
    return pd.concat(out,ignore_index=True) if out else pd.DataFrame()

def simple():
    d=frame();keys=cells(d);out=[]
    for month,ii,jj in folds(d):
      books={k:[] for k in ['history','neutral','gap_conditional','momentum','reversal','TOD','prefix_rate','ATR','IV']}
      for key in keys.iloc[jj].unique():
        ids=jj[keys.iloc[jj].eq(key).to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()];hist=hist if len(hist)>=20 else ii[d.horizon.iloc[ii].eq(d.horizon.iloc[ids[0]]).to_numpy()];eff=d.duration.iloc[ids].to_numpy()/375
        ret=d.y_return.iloc[hist].to_numpy();rv=d.y_risk.iloc[hist].to_numpy();rq=np.quantile(ret,Q);vq=np.quantile(rv,Q);sd=max(np.std(ret),.01)
        def append(name,mu,bank,scale=None):books[name].append(dict(cell=key,case_ids=ids,mu=np.broadcast_to(mu,(len(ids),)),scale=np.ones(len(ids)) if scale is None else scale,residual_quantiles=bank))
        append('history',0.,rq);absq=np.maximum(abs(np.quantile(ret,(np.arange(80)+.5)/80)),1e-12);append('neutral',0.,np.r_[absq,-absq])
        # Gap-conditioned probabilities have no post-opening sector or indicator information.
        for sign in np.unique(np.sign(d.gap.iloc[ids].to_numpy())):
          ks=ids[np.sign(d.gap.iloc[ids].to_numpy())==sign];hs=hist[np.sign(d.gap.iloc[hist].to_numpy())==sign];hs=hs if len(hs)>=20 else hist;bank=np.quantile(d.y_return.iloc[hs],Q);books['gap_conditional'].append(dict(cell=key,case_ids=ks,mu=np.zeros(len(ks)),scale=np.ones(len(ks)),residual_quantiles=bank))
        impulse=d.ret5.iloc[ids].fillna(0).to_numpy()*100/np.sqrt(5/375);impulse=np.clip(impulse,-sd,sd)*.25
        append('momentum',impulse,rq-np.median(rq));append('reversal',-impulse,rq-np.median(rq));append('TOD',0.,vq)
        mean=np.mean(np.exp(vq));prefix=np.exp(d.log_prefix_rate.iloc[ids].to_numpy())*375;prefix=np.where(np.isfinite(prefix),prefix,mean);append('prefix_rate',np.log(np.maximum(prefix,1e-12)/mean),vq)
        atrhist=d.price_atr.iloc[hist].to_numpy();ratio=np.nanmedian(np.exp(rv)/np.maximum(atrhist**2,1e-12));pred=d.price_atr.iloc[ids].to_numpy()**2*ratio;pred=np.where(np.isfinite(pred),pred,mean);append('ATR',np.log(np.maximum(pred,1e-12)/mean),vq)
        iv=d.iv_prev.iloc[ids].to_numpy();ivh=d.iv_prev.iloc[hist].to_numpy();ratio=np.nanmedian(np.exp(rv)/np.maximum(ivh**2,1e-12));pred=iv**2*ratio;pred=np.where(np.isfinite(pred),pred,mean);append('IV',np.log(np.maximum(pred,1e-12)/mean),vq)
      for model,rs in books.items():
        kind='risk' if model in ['TOD','prefix_rate','ATR','IV'] else 'return';rec=dict(month=month,model=model,target=kind,records=rs);save(f'laws/simple/{kind}-{model}-{month}.json',rec);out.append(recipe_scores(d,rec,kind,model))
      print('Simple competitors',month,flush=True)
    write('scores/simple.csv.gz',pd.concat(out,ignore_index=True))

def actual():
    d=frame();out=[]
    for p in sorted((OUT/'laws/actual').glob('*.json')):
      rec=json.loads(p.read_text());out.append(recipe_scores(d,rec,rec['target'],rec['model']))
    a=pd.concat(out,ignore_index=True);allmodels=['control','static']+list(GROUPS)+['combination']
    har=a[a.target.eq('risk')&a.model.eq('HAR')]
    for model in allmodels:
      have=set(a.loc[a.target.eq('risk')&a.model.eq(model),'case']);missing=har[~har.case.isin(have)].copy()
      if model=='combination':missing=missing[missing.day.gt(DEV_END)]
      missing['model']=model;out.append(missing)
    write('scores/actual.csv.gz',pd.concat(out,ignore_index=True));print('Actual laws scored',flush=True)

if __name__=='__main__':
    import sys
    simple() if sys.argv[1]=='simple' else actual()
