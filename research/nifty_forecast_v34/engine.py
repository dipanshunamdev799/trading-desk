"""Monthly date-clustered pooled heads; exact same implementation for actual and null worlds."""
from .fit import *
import gzip

def source_columns(d,groups,ii):
    cols=list(BASE)
    for g in groups:
      fs=GROUPS[g];valid=d.iloc[ii][fs].notna().any(axis=1).to_numpy();n=d.i.iloc[ii].to_numpy()[valid];n=len(np.unique(n))
      if n>=MIN_DATES:cols+=fs
    return list(dict.fromkeys(cols))

def run(worlds,development_only=False):
    d=frame();worlds=np.asarray(worlds,int);W=len(worlds);P=permutations(d,worlds);YR=d.y_return.to_numpy()[P];YV=d.y_risk.to_numpy()[P];HARX=har_features(d,YV);F=folds(d,development_only);prim=primary(d).to_numpy();keys=cells(d);dates=d.i.to_numpy();eff=d.duration.to_numpy()/375
    models=['control']+list(GROUPS);lossR={k:np.full((len(d),W),np.nan) for k in models};lossV={k:np.full((len(d),W),np.nan) for k in ['HAR','static']+models};PH=np.full((len(d),W),np.nan);states=[];recipes=[];actual=bool(W==1 and worlds[0]==0);stage='development' if development_only else ('actual' if actual else f'worlds-{worlds[0]:03}-{worlds[-1]+1:03}')
    def retain(st,month,model,kind,ii):
      states.append(dict(month=month,model=model,target=kind,training_first=d.day.iloc[ii[0]],training_last=d.day.iloc[ii[-1]],training_case_ids=ii if actual else None,worlds=worlds,**st))
    def evaluate(mu,banks,jj,kind,model,month,extra_scale=None,offset=None):
      out=np.full((len(jj),W),np.nan);record=[]
      for key in keys.iloc[jj].unique():
        pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ids=jj[pos];b=banks[key];center=mu[pos] if offset is None else mu[pos]+offset[pos];scale=np.ones((len(ids),W)) if extra_scale is None else extra_scale[pos];logatoms=center[:,None,:]+b[None,:,:]*scale[:,None,:]
        if kind=='return':p=(logatoms>0).mean(axis=1);out[pos]=(p-(YR[ids]>0))**2
        else:
          logmean=center+np.log(np.mean(np.exp(np.clip(b,-30,20)),axis=0))[None,:];ratio=np.exp(np.clip(YV[ids]-logmean,-30,30));out[pos]=ratio-np.log(ratio)-1
        if actual:
          # Store all laws by compact exact recipes, not millions of duplicated atoms.
          record.append(dict(cell=key,case_ids=ids,mu=center[:,0],scale=scale[:,0],residual_quantiles=b[:,0]))
      if actual:
        save(f'laws/{stage}/{kind}-{model}-{month}.json',dict(month=month,model=model,target=kind,quantiles=Q,records=record,return_units='Normalizedpercent; multiply bysqrt(duration/375)/100 beforeexpm1',variance_units='Normalizedlogvariance; expthenmultiplyduration/375'))
      return out
    for month,ii,jjall in F:
      # HAR lags and fits are rebuilt for every world; same-date labels are excluded.
      mu=np.zeros((len(jjall),W));res=np.zeros((len(ii),W))
      for w in range(W):
        a,e,st=fit_many(HARX[ii,w,:],YV[ii,w,None],dates[ii],HARX[jjall,w,:]);mu[:,w]=a[:,0];res[:,w]=e[:,0]
        if actual:retain(st,month,'HAR','risk',ii)
      banks=donor_quantiles(d,ii,res,jjall);har_loss=evaluate(mu,banks,jjall,'risk','HAR',month);lossV['HAR'][jjall]=har_loss
      for key in keys.iloc[jjall].unique():
        pos=np.flatnonzero(keys.iloc[jjall].eq(key).to_numpy());PH[jjall[pos]]=mu[pos]+np.log(np.mean(np.exp(np.clip(banks[key],-30,20)),axis=0))[None,:]
      jj=jjall if actual else jjall[prim[jjall]]
      # Risk scale is common to all return heads; no feature head gets a private risk advantage.
      scale=np.ones((len(jj),W))
      for key in keys.iloc[jj].unique():
        pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());hist=ii[keys.iloc[ii].eq(key).to_numpy()]
        if len(hist):scale[pos]=np.clip(np.sqrt(np.exp(PH[jj[pos]])/np.mean(np.exp(YV[hist]),axis=0)[None,:]),.5,2.)
      risktrain=ii[np.isfinite(PH[ii]).all(axis=1)];enough=len(np.unique(dates[risktrain]))>=MIN_DATES
      for model in models:
        groups=[] if model=='control' else [model];cols=source_columns(d,groups,ii);X=d[cols].to_numpy(float);mu,res,st=fit_many(X[ii],YR[ii],dates[ii],X[jj]);retain(st,month,model,'return',ii);banks=donor_quantiles(d,ii,res,jj);lossR[model][jj]=evaluate(mu,banks,jj,'return',model,month,extra_scale=scale)
        if enough:
          cols=source_columns(d,groups,risktrain);X=d[cols].to_numpy(float);response=YV[risktrain]-PH[risktrain];mu,res,st=fit_many(X[risktrain],response,dates[risktrain],X[jj]);retain(st,month,model,'risk',risktrain);banks=donor_quantiles(d,risktrain,res,jj);lossV[model][jj]=evaluate(mu,banks,jj,'risk',model,month,offset=PH[jj])
        else:lossV[model][jj]=lossV['HAR'][jj]
      if enough:
        response=YV[risktrain]-PH[risktrain];banks=donor_quantiles(d,risktrain,response,jj);lossV['static'][jj]=evaluate(np.zeros((len(jj),W)),banks,jj,'risk','static',month,offset=PH[jj])
      else:lossV['static'][jj]=lossV['HAR'][jj]
      print(stage,month,'fit',len(np.unique(dates[ii])),'dates',len(ii),'rows',flush=True)
    # Equal-date / equal primary-cell development nomination, not a full-confirmation choice.
    dev=prim&d.day.le(DEV_END).to_numpy();nominations={};screen=[]
    for kind,losses in [('return',lossR),('risk',lossV)]:
      chosen=[]
      for w,world in enumerate(worlds):
        gains=[]
        for model in GROUPS:
          mask=dev&np.isfinite(losses['control'][:,w])&np.isfinite(losses[model][:,w]);v=losses['control'][mask,w]-losses[model][mask,w];gain=float(pd.Series(v,index=d.day[mask]).groupby(level=0).mean().mean());gains.append((gain,model));screen.append(dict(world=int(world),target=kind,group=model,gain=gain,control_loss=float(pd.Series(losses['control'][mask,w],index=d.day[mask]).groupby(level=0).mean().mean())))
        chosen.append([name for value,name in sorted(gains,key=lambda q:(-q[0],q[1]))[:2] if value>0])
      nominations[kind]=chosen
    write(f'models/{stage}-development.csv',pd.DataFrame(screen));save(f'models/{stage}-nominations.json',nominations)
    if not development_only:
      lossR['combination']=np.full((len(d),W),np.nan);lossV['combination']=np.full((len(d),W),np.nan)
      registered=json.loads((OUT/'candidate-registration.json').read_text()) if actual else None
      for kind in ['return','risk']:
        if actual:assert nominations[kind][0]==registered['nominated'][kind]
        for groups in sorted(set(tuple(g) for g in nominations[kind])):
          ww=np.array([w for w,g in enumerate(nominations[kind]) if tuple(g)==groups]);out=lossR if kind=='return' else lossV
          for month,ii,jjall in F:
            if month<='2025-12':continue
            jj=jjall if actual else jjall[prim[jjall]];train=ii if kind=='return' else ii[np.isfinite(PH[ii]).all(axis=1)]
            if len(np.unique(dates[train]))<MIN_DATES:out['combination'][jj[:,None],ww]=out['control'][jj[:,None],ww];continue
            cols=source_columns(d,list(groups),train);X=d[cols].to_numpy(float);Y=YR[train][:,ww] if kind=='return' else (YV[train]-PH[train])[:,ww];mu,res,st=fit_many(X[train],Y,dates[train],X[jj]);states.append(dict(month=month,model='combination',target=kind,groups=groups,worlds=worlds[ww],training_first=d.day.iloc[train[0]],training_last=d.day.iloc[train[-1]],training_case_ids=train if actual else None,**st))
            banks=donor_quantiles(d,train,res,jj);result=np.zeros((len(jj),len(ww)))
            record=[]
            for key in keys.iloc[jj].unique():
              pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ids=jj[pos];bank=banks[key];s=np.ones((len(ids),len(ww)));center=mu[pos]
              if kind=='return':
                hist=ii[keys.iloc[ii].eq(key).to_numpy()];s=np.clip(np.sqrt(np.exp(PH[ids][:,ww])/np.mean(np.exp(YV[hist][:,ww]),axis=0)[None,:]),.5,2.) if len(hist) else s;p=(center[:,None,:]+bank[None,:,:]*s[:,None,:]>0).mean(axis=1);result[pos]=(p-(YR[ids][:,ww]>0))**2
              else:center=center+PH[ids][:,ww];lm=center+np.log(np.mean(np.exp(np.clip(bank,-30,20)),axis=0))[None,:];ratio=np.exp(np.clip(YV[ids][:,ww]-lm,-30,30));result[pos]=ratio-np.log(ratio)-1
              if actual:record.append(dict(cell=key,case_ids=ids,mu=center[:,0],scale=s[:,0],residual_quantiles=bank[:,0]))
            out['combination'][jj[:,None],ww]=result
            if actual:save(f'laws/{stage}/{kind}-combination-{month}.json',dict(month=month,model='combination',target=kind,quantiles=Q,records=record))
          print(stage,'combination',kind,groups,'worlds',len(ww),flush=True)
    save(f'models/{stage}-fits.json',states)
    keep=np.arange(len(d)) if actual else np.flatnonzero(prim)
    np.savez_compressed(target(f'models/{stage}-losses.npz'),case_ids=keep,worlds=worlds,**{'return_'+k:v[keep] for k,v in lossR.items()},**{'risk_'+k:v[keep] for k,v in lossV.items()})
    if actual:np.savez_compressed(target(f'models/{stage}-HAR-mean.npz'),logmean=PH[:,0])
    return d,lossR,lossV,nominations

def development():
    assert not (OUT/'candidate-registration.json').exists();d,ret,risk,n=run([0],True);screen=read(OUT/'models/development-development.csv');thresholds={}
    for kind,loss in [('return',ret['control']),('risk',risk['HAR'])]:
      for c in PRIMARY_CLOCKS:
        for h in PRIMARY_H:
          m=primary(d)&d.day.le(DEV_END)&d.clock.eq(c)&d.horizon.eq(h)&np.isfinite(loss[:,0]);base=float(loss[m,0].mean());thresholds[f'{kind}_{c}_{h}']=max(.0025,.01*base) if kind=='return' else max(.01,.02*base)
    save('candidate-registration.json',dict(utc=now(),before_confirmation_scoring=True,source_features_sha256=sha(OUT/'database/features.csv.gz'),source_cases_sha256=sha(OUT/'database/cases.csv.gz'),groups=GROUPS,base=BASE,nominated={k:v[0] for k,v in n.items()},primary_cells='13heads(controlcomparisons include12fixedgroups+combination) x16clock/H x2functionals=416newcells plusA7daily; control andHARnotnewcandidates',thresholds=thresholds,inner='>=32distincttrainingdates,>=6validationdates,onewholedateembargo',date_equal_weights=True,training='Min40distinctdates,max252,monthlyfirsteligiblefit,strictlypriordateslabels18:00mature',baseline_gates='Directionbeatcontrol,historical,neutral,gapconditional,momentum/reversal;indicatorrawhistoryanddelay/randomizedcontrols. RiskbeatHAR,staticcalibration,TOD,prefixrate,ATR,eligibleIV. PositiveproperCRPSconfirmation;no>0.02coverageerrorincrease,width<=1.25,practical,later>0,>=.6positivequarters,21/42paired95%lower>0,familymaxp<=.05,sourceandnumericalchecks. Primarysupportregular;specialseparate.',nulls='99fullimplementedselectionrefitsconditionalonfixedauthenticsourcefeatures. RebuildnullHARtargetlags,monthlyHARstates andprequentialcalibrationerrors;repeatnestedpenalties,allgroups,develnomination,combinationrefits,and416cellmax. Dateblock21/42randomrotationswithsupportstrata;notrawmarketacquisitionrefit. TrackAcomponentnullsconditionalonprotectedopeninglaw separate.',models_primary='Dateweightedridgeempiricalreturn andHARoffsetriskheads;logistic/treeexposedsecondary andcannotqualifythroughprimaryranks',A='A0..A7and32factorialdiagnosticsasintake;A6exactprotected,onlyA7potentialnewcandidate,all217andcommonobservedGIFTsupport;directionthreshold.0025,CRPS.00005.'))
    print('V34 primary family frozen; nominations',n,flush=True)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='development':development()
    elif sys.argv[1]=='actual':run([0],False)
    else:run(list(range(int(sys.argv[1]),int(sys.argv[2]))),False)
