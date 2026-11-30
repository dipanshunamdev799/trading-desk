"""Frozen family walk-forward distributions, fitted-state and donor-index archive."""
import gzip
from .fit import *

def yframe(x,y):
    y=y.copy()
    for k in ['remaining','suffix_logrv','suffix_high','suffix_low','suffix_drawdown','suffix_upward']:y[k]=x[k]
    return y

def keys(c):return ['remaining','daily','suffix_logrv','logrange'] if c in INTRA else TARGETS
def parent_key(k):return dict(remaining='regular',suffix_logrv='logrv').get(k,k)

def candidate_models(x,key,reg):
    groups=reg['nominated'][parent_key(key)];single=groups[:1]
    return dict(selected_ridge=(columns(x,groups),'ridge'),selected_tree=(columns(x,groups),'tree'),best_single=(columns(x,single),'ridge'))

def run(mode='core'):
    reg=json.loads((OUT/'candidate-registration.json').read_text());pan=read(OUT/'database/panel.csv.gz');targets=read(OUT/'database/targets.csv');vr=read(OUT/'models/variance-states.csv');rows=[];atomslist=[];fits=[];donors=[];receipt=[]
    clocks=CORE if mode=='core' else ([c for c in CLOCKS if c not in CORE] if mode=='clocks' else ['0855'])
    for c in clocks:
      x=pan[pan.clock.eq(c)].sort_values('i').reset_index(drop=True);y=yframe(x,targets);ist=x.decision_ns.to_numpy(); delay=2 if c=='previous_1700' else 1
      for key in keys(c):
        risk=key.startswith('log') or key=='suffix_logrv';ky=parent_key(key);yy=y[key].to_numpy();colbase=columns(x);mods=candidate_models(x,key,reg)
        if mode=='groups':mods={g:(columns(x,[g]),'ridge') for g in GROUPS}
        elif mode=='clocks':mods={'selected_ridge':mods['selected_ridge']}
        ids=np.flatnonzero(x.eligible&np.isfinite(yy))
        for i in ids:
          ii=indices(x,y,i,key)
          if len(ii)<MIN_TRAIN:continue
          actual=np.exp(yy[i]) if risk else np.expm1(yy[i]);base=one(x,y,i,key,colbase)
          if base is None:continue
          forecasts=dict(control=base)
          if mode!='groups':
            for name,kind in [('historical','historical'),('neutral','neutral'),('momentum','momentum'),('reversal','reversal'),('Gaussian','Gaussian'),('Student','Student')]:
              if risk and name in ['neutral','momentum','reversal']:continue
              forecasts[name]=one(x,y,i,key,[],kind)
            forecasts['price']=one(x,y,i,key,columns(x,gift=False))
            if key=='gap':
              for name in ['latestGIFT','basisGIFT']:forecasts[name]=one(x,y,i,key,[],name)
            if key in ['regular','remaining']:
              gc=[q for q in ['observed_gap','gift_latest','price_r1','price_logsig'] if q in x];forecasts['gap_conditional']=one(x,y,i,key,gc)
            if risk:
              forecasts['HAR']=one(x,y,i,key,[q for q in ['hf_logrv','hf_logrv5','hf_logrv21','prefix_rv'] if q in x])
              if np.isfinite(x.iv_prev.iloc[i]):
                iv=x.iv_prev.to_numpy();iv=iv/(100 if np.nanmedian(iv)>2 else 1);ivvar=(iv*iv)/252
                good=ii[np.isfinite(ivvar[ii])&(ivvar[ii]>0)]
                if len(good)>=MIN_TRAIN:
                  lr=yy[good]-np.log(ivvar[good]);mu=float(np.log(max(ivvar[i],1e-12))+np.median(lr));res=lr-np.median(lr);forecasts['raw_IV_mapped']=(atoms(mu,res,key),good,dict(unit_mapping='past-only median log(target variance_or_range / IVdailyvariance), not protected original rawIV target'),mu,res)
            for kind in ['GARCH','Gaussian_EGARCH','Student_EGARCH']:
              v=vr[vr.i.eq(i)&vr.delay.eq(delay)&vr.model.eq(kind)]
              if not len(v):continue
              var=float(v.variance.iloc[0]);pastdaily=y.daily.to_numpy()[ii];normal=max(float(np.nanmean(pastdaily**2)),1e-8)
              if risk:
                # Target-specific historical ratio is essential: RTH RV != daily squared return != log range.
                ratio=np.exp(yy[ii])/normal;mean=max(var*np.mean(ratio),1e-12);res=yy[ii]-np.mean(yy[ii]);mu=np.log(mean)-np.log(np.mean(np.exp(res)));law=atoms(mu,res,key)
              else:
                sd=np.sqrt(var*max(np.mean(yy[ii]**2)/normal,.001));mu=float(np.mean(yy[ii]));z=student.ppf(Q,6)*np.sqrt(4/6) if kind.startswith('Student') else norm.ppf(Q);law=np.expm1(mu+sd*z);res=sd*z
              forecasts[kind]=(law,ii,dict(variance=var,mapped_to=key),mu,res)
          for name,(cols,kind) in mods.items():forecasts[name]=one(x,y,i,key,cols,kind)
          if mode=='core':
            z=forecasts['selected_ridge'];b=forecasts['control'];forecasts['equal_pool']=(np.r_[z[0],b[0]],ii,dict(pool=['selected_ridge','control']),0.,np.array([]))
          for name,z in forecasts.items():
            if z is None:continue
            law,train,st,mu,res=z;sc=score(law,actual,int(i));lawid=len(atomslist);atomslist.append(np.asarray(law,np.float64));donors.append(np.asarray(train,np.int16))
            row=dict(law=lawid,day=x.day.iloc[i],i=i,clock=c,target=key,model=name,segment=x.segment.iloc[i],n_train=len(train),train_first=x.day.iloc[train[0]],train_last=x.day.iloc[train[-1]],latest_label_ns=int(y.mature_ns.iloc[train].max()),decision_ns=int(x.decision_ns.iloc[i]),known_prefix=bool(c in INTRA),**sc)
            row['primary_loss']=(np.log(max(np.mean(law),1e-12))-yy[i])**2 if risk else sc['brier'];rows.append(row)
            if name in ['control','price','selected_ridge','selected_tree','best_single'] or (mode=='groups' and x.day.iloc[i]>= '2026-01-01'):
              fits.append(dict(law=lawid,target=key,clock=c,model=name,day=x.day.iloc[i],mu=mu,training=train,**st))
        print(mode,c,key,'scored',flush=True)
    write(f'models/{mode}-scores.csv.gz',pd.DataFrame(rows));offset=np.r_[0,np.cumsum([len(z) for z in atomslist])];np.savez_compressed(target(f'laws/{mode}-laws.npz'),atoms=np.concatenate(atomslist),offsets=offset)
    off=np.r_[0,np.cumsum([len(z) for z in donors])];np.savez_compressed(target(f'models/{mode}-training.npz'),origins=np.concatenate(donors),offsets=off)
    with gzip.open(target(f'models/{mode}-fits.ndjson.gz'),'wt',encoding='utf-8',compresslevel=2) as out:
      for s in fits:out.write(json.dumps(clean(s),allow_nan=False)+'\n')
    save(f'models/{mode}-receipt.json',dict(utc=now(),forecasts=len(rows),atoms=int(offset[-1]),fitted_states=len(fits),candidate_registration_sha256=sha(OUT/'candidate-registration.json')))
if __name__=='__main__':
    import sys;run(sys.argv[1] if len(sys.argv)>1 else 'core')
