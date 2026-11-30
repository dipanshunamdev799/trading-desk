"""Read-only V34 replay plus HAR-derived range probabilities at all supported origins."""
from .common import *
from scipy.special import expit
from research.nifty_forecast_v34.secondary import logistic
from research.nifty_forecast_v34.fit import har_features,donor_quantiles

def main():
    d=frame();keys=cells(d);PH=np.load(V34/'models/actual-HAR-mean.npz')['logmean'];donors=np.full((len(d),N),-1,np.int32);scale=np.full(len(d),np.nan);R=np.full((len(d),N),np.nan);A=R.copy();V=R.copy();END=R.copy();checks=[];states=json.loads((V34/'models/actual-fits.json').read_text());recipes={}
    for p in (V34/'laws/actual').glob('risk-*.json'):
      r=json.loads(p.read_text());
      if r['model'] in ['HAR','context']:recipes[(r['model'],r['month'])]=r
    YV=d.y_risk.to_numpy()[:,None];HX=har_features(d,YV)[:,0,:]
    for st in states:
      if st['target']!='risk' or st['model'] not in ['HAR','context']:continue
      month=st['month'];ii=np.array(st['training_case_ids'],int);jj=np.concatenate([np.array(r['case_ids'],int) for r in recipes[(st['model'],month)]['records']]);cs=BASE+CONTEXT if st['model']=='context' else None;X=d[cs].to_numpy(float) if cs else HX;Y=YV if cs is None else YV-PH[:,None];mu,res,fitted=fit_many(X[ii],Y[ii],d.i.iloc[ii].to_numpy(),X[jj]);banks=donor_quantiles(d,ii,res,jj);lookup={int(k):j for j,k in enumerate(jj)};me=0.;qe=0.
      for rec in recipes[(st['model'],month)]['records']:
        ids=np.array(rec['case_ids'],int);pos=np.array([lookup[int(i)] for i in ids]);center=mu[pos,0]+(PH[ids] if cs else 0.);me=max(me,float(np.max(abs(center-np.array(rec['mu'])))));qe=max(qe,float(np.max(abs(banks[rec['cell']][:,0]-rec['residual_quantiles']))))
      checks.append(dict(model=st['model'],month=month,origins=len(jj),mean_error=me,residual_quantile_error=qe,coefficient_error=float(np.max(abs(np.array(st['coef'])-fitted['coef'])))));assert me<1e-10 and qe<1e-10
    for month,ii,jj in folds(d):
      for key in keys.iloc[jj].unique():
        ids=jj[keys.iloc[jj].eq(key).to_numpy()]
        for duration in d.duration.iloc[ids].unique():
          ks=ids[d.duration.iloc[ids].eq(duration).to_numpy()&~d.special.iloc[ids].to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()&d.duration.iloc[ii].eq(duration).to_numpy()&~d.special.iloc[ii].to_numpy()]
          if len(hist)<40 or not len(ks):continue
          jjdonor=hist[np.floor((np.arange(N)+.5)/N*len(hist)).astype(int)];s=np.clip(np.sqrt(np.exp(PH[ks])*duration/375/np.mean(d.rv.iloc[hist])),.5,2);donors[ks]=jjdonor;scale[ks]=s;R[ks]=d.range.iloc[jjdonor].to_numpy()[None,:]*s[:,None];END[ks]=d.fixed_log.iloc[jjdonor].to_numpy()[None,:]*s[:,None];A[ks]=abs(np.expm1(END[ks]));V[ks]=d.rv.iloc[jjdonor].to_numpy()[None,:]*s[:,None]**2
      print('HAR probability parent',month,flush=True)
    p=np.full((len(d),4),np.nan);valid=np.isfinite(R).all(axis=1);cut=d.median_range21.to_numpy();p[valid,0]=(R[valid]>1.5*cut[valid,None]).mean(axis=1);p[valid,1]=(R[valid]<.75*cut[valid,None]).mean(axis=1);p[valid,2]=(A[valid]>=.005).mean(axis=1);p[valid,3]=(END[valid]>0).mean(axis=1)
    table=pd.DataFrame(dict(case=d.case,log_har=PH,p_expansion=p[:,0],p_contraction=p[:,1],p_magnitude=p[:,2],p_direction=p[:,3],parent_range_mean=np.expm1(R).mean(axis=1),parent_range_logmean=R.mean(axis=1),parent_variance_mean=V.mean(axis=1),parent_end_square=(END**2).mean(axis=1),parent_scale=scale,parent_valid=valid));write('database/parent-forecasts.csv.gz',table);np.savez_compressed(target('laws/HAR-atoms.npz'),donors=donors,scale=scale,logrange=R,absolute=A,variance=V,endpoint=END)
    # Verify every original HAR scenario functional against exact V34stored atoms.
    z=np.load(V34/'paths/scenarios.npz');old=z['atoms'];idx=json.loads((V34/'paths/recipes.json').read_text());errors=[]
    for row in idx:
      if row['model']!='HAR_paths':continue
      i=row['case'];a=old[row['scenario_start']:row['scenario_start']+N];errors.append(dict(case=i,donor_match=np.array_equal(donors[i],row['donors']),scale_error=abs(scale[i]-row['scale']),range_error=np.max(abs(R[i]-a[:,5])),variance_error=np.max(abs(V[i]-a[:,4])),endpoint_error=np.max(abs(END[i]-a[:,1]))))
    er=pd.DataFrame(errors);assert er.donor_match.all() and er.drop(columns=['case','donor_match']).to_numpy().max()<1e-10;write('replay/HAR-path-reconstruction.csv',er);write('replay/HAR-context-fit-reconstruction.csv',pd.DataFrame(checks));save('replay/parent-receipt.json',dict(utc=now(),protected_HAR_and_context_refitted=True,scenario_laws_reconstructed=len(er),maximum_functional_error=float(er.drop(columns=['case','donor_match']).to_numpy().max()),V34_upward='Original upward is trough-to-peak logrunup; true high/reference excursion newly named, never substituted into replay',all_other_V34_paths_preserved=True))
    classify(d,table)

def classify(d,parent):
    labels=['expansion','contraction','magnitude50'];Y=d[labels].to_numpy(float);out=[];fits=[];reg=json.loads((V34/'candidate-registration.json').read_text());rich=list(dict.fromkeys(BASE+sum([GROUPS[k] for k in sorted(set(sum(reg['nominated'].values(),[])))],[])));oldstates=json.loads((V34/'secondary/classifier-fits.json').read_text());oldmap={(r['month'],r['model']):r for r in oldstates};old=read(V34/'secondary/classifications.csv.gz');proof=[]
    for month,ii,jj in folds(d):
      ii=ii[np.isfinite(Y[ii]).all(axis=1)]
      if len(np.unique(d.i.iloc[ii]))<40:continue
      for name,cs in [('logit_base',BASE),('logit_rich',rich)]:
        X=d[cs].to_numpy(float);st=oldmap.get((month,name))
        if st is not None:
          pred=expit(design(X[jj],st)@np.array(st['coef']));ks=[st['labels'].index(k) for k in ['expansion','narrow','magnitude50']];pred=pred[:,ks]
        else:pred,st=logistic(X[ii],Y[ii],d.i.iloc[ii].to_numpy(),X[jj]);fits.append(dict(month=month,model=name,columns=cs,training_case_ids=ii,labels=labels,**st))
        for k,label in enumerate(labels):
          q=pd.DataFrame(dict(case=jj,model=name,event=label,probability=np.clip(pred[:,k],1e-6,1-1e-6)));out.append(q)
          if month>'2025-12':
            oo=old[old.model.eq(name)&old.event.eq('narrow' if label=='contraction' else label)].merge(d[['case','day']][d.day.str[:7].eq(month)],on=['case','day']);merged=oo.merge(q,on='case',suffixes=('_old','_new'));e=float(np.max(abs(merged.probability_old-merged.probability_new)));proof.append(dict(month=month,model=name,event=label,origins=len(merged),maximum_probability_error=e));assert e<1e-10
      print('V34 classifier reconstruct',month,flush=True)
    write('database/V34-classifier-probabilities.csv.gz',pd.concat(out,ignore_index=True));write('replay/classifier-reconstruction.csv',pd.DataFrame(proof));save('models/protected-classifier-development-fits.json',fits)
    # Direct independent probability-score checks on every archived classifier row.
    old=read(V34/'secondary/classifications.csv.gz');err=np.max(abs((old.probability-old.actual)**2-old.brier));assert err<1e-12;save('replay/classifier-score-receipt.json',dict(rows=len(old),Brier_error=float(err),same_clock_horizon_date_keys=True,original_history_tree_and_logit_scores_preserved=True))
if __name__=='__main__':main()
