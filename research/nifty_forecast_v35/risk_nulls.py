"""Explicitly secondary follow-up: repeat the seven-HAR development nomination in199 worlds."""
from .engine import *
from research.nifty_forecast_v34.fit import donor_quantiles

def prepare():
    d=load();a=np.full((len(d),160),np.nan)
    for p in (V34/'laws/actual').glob('risk-HAR-*.json'):
      for r in json.loads(p.read_text())['records']:
        ids=np.array(r['case_ids'],int);a[ids]=np.exp(np.array(r['mu'])[:,None]+np.array(r['residual_quantiles'])[None,:])*d.duration.iloc[ids].to_numpy()[:,None]/375
    np.savez_compressed(target('laws/protected-HAR-direct-variance.npz'),atoms=a);save('secondary/HAR-followup-registration.json',dict(utc=now(),status='Exploratory follow-up registered AFTER secondary actual point scores were inspected; NOT a new primary or pristine confirmation.',motivation='2025nominated realized_range QLIKE improved in2026pointscore. Checkwhether static mean calibration or seven-model selection explains it.',models='Exact seven already specified HAR extensions; no added candidate family or retuned features',worlds=199,procedure='Conditional variancePIT rotated21/42dateblocks, fixed protected HAR160atomlaw and raw source covariates. Refit all7nestedmodels, repeat2025nomination then2026chosen scoring. Also compare confirmation best-of7 maximum as a selection diagnostic.',scope='No primary qualification inherited; post-hoc follow-up and all history remain exposed.'))

def run(worlds):
    d=load();d['time_square']=d.time_fraction**2;d['time_sine']=np.sin(np.pi*d.time_fraction);d['known_overnight_sq']=d.gap**2;d['negative_variation_share']=d.prefix_negative_rate/(d.prefix_positive_rate+d.prefix_negative_rate).clip(lower=1e-12);spec=json.loads((OUT/'secondary/specifications.json').read_text());groups=spec['HAR_extensions'];a=np.load(OUT/'laws/protected-HAR-direct-variance.npz')['atoms'];P=mapping(d,worlds);valid=d.parent_valid.to_numpy()&np.isfinite(a).all(axis=1);safe=np.where(np.isfinite(a),a,0);u=pit(safe,d.rv.to_numpy(),SEED+11);Y=inverse(safe,u[P]);Y[:,np.array(worlds)==0]=d.rv.to_numpy()[:,None];Y[~valid]=np.nan;PH=d.log_har.to_numpy();eff=d.duration.to_numpy()/375;response=np.log(np.maximum(Y/eff[:,None],1e-20))-PH[:,None];pred={k:np.full_like(Y,np.nan) for k in list(groups)+['static60','static_all']};loss={k:np.full_like(Y,np.nan) for k in list(groups)+['static60','static_all','HAR']};base=np.exp(PH)*eff;ratio=Y/base[:,None];loss['HAR']=ratio-np.log(ratio)-1;keys=cells(d);dates=d.i.to_numpy();states=[]
    for month,ii,jj in folds(d):
      ii=ii[valid[ii]];jj=jj[valid[jj]]
      if len(np.unique(dates[ii]))<40 or not len(jj):continue
      for name,added in groups.items():
        cs=list(dict.fromkeys(VOL+added));X=d[cs].to_numpy(float);mu,res,st=fit_many(X[ii],response[ii],dates[ii],X[jj]);banks=donor_quantiles(d,ii,res,jj)
        for key in keys.iloc[jj].unique():
          pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ids=jj[pos];ev=np.exp(PH[ids,None]+mu[pos])*np.exp(banks[key]).mean(axis=0)[None,:]*eff[ids,None];pred[name][ids]=ev;q=Y[ids]/ev;loss[name][ids]=q-np.log(q)-1
        states.append(dict(month=month,model=name,worlds=worlds,training_case_ids=ii,columns=cs,**st))
      for key in keys.iloc[jj].unique():
        ids=jj[keys.iloc[jj].eq(key).to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()];hist=hist if len(hist)>=20 else ii
        for name,hs in [('static60',hist[-60:]),('static_all',hist)]:
          ev=base[ids,None]*np.mean(Y[hs]/base[hs,None],axis=0)[None,:];pred[name][ids]=ev;q=Y[ids]/ev;loss[name][ids]=q-np.log(q)-1
      print('Secondary risk worlds',worlds[0],month,flush=True)
    mask=primary(d).to_numpy();records=[];dd=d.day.to_numpy();selected=[]
    for w,world in enumerate(worlds):
      dev=mask&(dd<=DEV_END)&np.isfinite(loss['realized_range'][:,w]);test=mask&(dd>DEV_END)&np.isfinite(loss['realized_range'][:,w]);scores={k:pd.Series(v[dev,w],index=dd[dev]).groupby(level=0).mean().mean() for k,v in loss.items() if k in groups};chosen=min(scores,key=scores.get);selected.append(chosen)
      for name,v in loss.items():
        lv=pd.Series(v[test,w],index=dd[test]).groupby(level=0).mean();records.append(dict(world=world,model=name,confirmation_loss=lv.mean(),development_loss=scores.get(name,np.nan),n_dates=len(lv),nominated=name==chosen))
    stage=f'{worlds[0]:03}-{worlds[-1]+1:03}';write('nulls/HAR-followup-'+stage+'.csv',pd.DataFrame(records));save('models/HAR-followup-'+stage+'-fits.json',states);keep=np.flatnonzero(mask);np.savez_compressed(target('models/HAR-followup-'+stage+'.npz'),case_ids=keep,worlds=worlds,actual=Y[keep],**{'loss_'+k:v[keep] for k,v in loss.items()},**{'mean_'+k:v[keep] for k,v in pred.items()})
    if 0 in worlds:
      w=worlds.index(0);original=read(OUT/'secondary/actual-HAR-scores.csv.gz');errors=[]
      for model,g in original.groupby('model'):
        ks=g.case.to_numpy(int);error=np.nanmax(abs(loss[model][ks,w]-g.qlike.to_numpy()));errors.append(dict(model=model,maximum_loss_error=error));assert error<1e-10,(model,error)
      write('audit/HAR-followup-world0.csv',pd.DataFrame(errors))

if __name__=='__main__':
    import sys
    prepare() if sys.argv[1]=='prepare' else run(list(range(int(sys.argv[1]),int(sys.argv[2]))))
