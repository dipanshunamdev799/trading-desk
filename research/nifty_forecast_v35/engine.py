"""Six fixed hypotheses, shared-design conditional worlds and explicit strong controls."""
from .common import *
from scipy.special import ndtr

EVENTS=['expansion','contraction','magnitude50','direction']
NEW=dict(volstate=VOL,conditional=VOL+COMP+CONTEXT,derivatives=VOL+COMP+FO,direction=['ret5','ret15','prefix_return','trend_agreement','p_expansion','p_contraction','state_ret5','state_ret15'])
def load():
    d=frame();p=read(OUT/'database/parent-forecasts.csv.gz');d=d.merge(p,on='case',validate='one_to_one');old=read(OUT/'database/V34-classifier-probabilities.csv.gz');old=old.pivot(index='case',columns=['model','event'],values='probability');
    for model,event in old.columns:d[model+'_'+event]=d.case.map(old[(model,event)])
    raw=read(V34/'scores/actual.csv.gz',usecols=['case','target','model','p_up']);raw=raw[raw.target.eq('return')&raw.model.eq('control')].set_index('case');d['raw_direction']=d.case.map(raw.p_up);d['direction']=(d.fixed_log>0).astype(float);d['state_cut']=np.nan;keys=cells(d)
    for key,idx in d.groupby(keys).groups.items():
      idx=np.array(idx);s=d.p_expansion.iloc[idx];cut=s.shift().rolling(60,min_periods=20).quantile(.75).to_numpy().copy();cut[d.day.iloc[idx].gt(DEV_END)]=s[d.day.iloc[idx].le(DEV_END)].quantile(.75);d.loc[idx,'state_cut']=cut
    d['high_state']=(d.p_expansion>=d.state_cut)&d.state_cut.notna();d['state_ret5']=d.ret5*d.p_expansion;d['state_ret15']=d.ret15*d.p_expansion;return d

def mapping(d,worlds):
    dates=sorted(d.day.unique());keys=cells(d);pattern=d.groupby('day').apply(lambda x:'|'.join(sorted((x.clock+'_'+x.horizon.astype(str)+np.where(x.parent_valid&x.median_range21.notna(),'+','-')).tolist())),include_groups=False).to_dict();lookup={(r.day,r.clock,r.horizon):r.case for r in d[['day','clock','horizon','case']].itertuples(index=False)};out=[]
    for w in worlds:
      if not w:out.append(np.arange(len(d)));continue
      rng=np.random.default_rng(SEED+101*w);mp={day:day for day in dates};groups={}
      for day in dates:groups.setdefault((day<=DEV_END,pattern[day]),[]).append(day)
      L=21 if w%2 else 42
      for days in groups.values():
        a=np.array(days);rot=int(rng.integers(len(a)));b=np.roll(a,rot);chunks=[b[j:j+L] for j in range(0,len(b),L)];rng.shuffle(chunks);mp.update(dict(zip(a,np.roll(np.concatenate(chunks),-rot))))
      out.append(np.array([lookup[(mp[r.day],r.clock,r.horizon)] for r in d[['day','clock','horizon']].itertuples(index=False)]))
    return np.stack(out,axis=1)

def pit(a,y,seed):
    rng=np.random.default_rng(seed);less=np.sum(a<y[:,None],axis=1);equal=np.sum(a==y[:,None],axis=1);return np.clip((less+rng.random(len(a))*equal+.5)/(a.shape[1]+1),.5/(a.shape[1]+1),1-.5/(a.shape[1]+1))
def inverse(a,u):
    q=np.sort(a,axis=1);j=np.clip(np.floor(u*q.shape[1]).astype(int),0,q.shape[1]-1);return q[np.arange(len(a))[:,None],j]

def outcomes(d,worlds):
    P=mapping(d,worlds);z=np.load(OUT/'laws/HAR-atoms.npz');range_=z['logrange'];abs_=z['absolute'];valid=d.parent_valid.to_numpy()&d.median_range21.notna().to_numpy();cleanR=np.where(np.isfinite(range_),range_,0);cleanA=np.where(np.isfinite(abs_),abs_,0);u=pit(cleanR,d.range.to_numpy(),SEED+1);ua=pit(cleanA,d.absolute_return.to_numpy(),SEED+2);R=inverse(cleanR,u[P]);A=inverse(cleanA,ua[P]);R[:,np.asarray(worlds)==0]=d.range.to_numpy()[:,None];A[:,np.asarray(worlds)==0]=d.absolute_return.to_numpy()[:,None];parentp=d.raw_direction.fillna(.5).to_numpy();truth=d.direction.to_numpy();rng=np.random.default_rng(SEED+3);udir=np.where(truth>0,1-parentp+rng.random(len(d))*parentp,rng.random(len(d))*(1-parentp));D=(udir[P]>1-parentp[:,None]).astype(float);D[:,np.asarray(worlds)==0]=truth[:,None]
    assert valid[P[valid]].all();Y=np.stack([(R>1.5*d.median_range21.to_numpy()[:,None]).astype(float),(R<.75*d.median_range21.to_numpy()[:,None]).astype(float),(A>=.005).astype(float),D],axis=2);Y[~valid]=np.nan;return Y,R,P

def event_parents(d):
    q=np.stack([d.p_expansion,d.p_contraction,d.p_magnitude,d.raw_direction.fillna(.5)],axis=1);return np.clip(q,.002,.998)

def run(worlds,development=False):
    d=load();W=len(worlds);Y,R,P=outcomes(d,worlds);parent=event_parents(d);K=len(EVENTS);models=['HAR','history','rolling21','rolling63','pooled','gap_frequency','HAR_static','volstate','conditional','derivatives','direction'];pred={name:np.full((len(d),W,K),np.nan) for name in models};pred['HAR']=np.broadcast_to(parent[:,None,:],(len(d),W,K)).copy();pred['HAR'][~d.parent_valid.to_numpy()]=np.nan;shape=np.full((len(d),W),np.nan);states=[];keys=cells(d);dates=d.i.to_numpy();actual=W==1 and worlds[0]==0;stage='development' if development else ('actual' if actual else f'worlds-{worlds[0]:03}-{worlds[-1]+1:03}');z=np.load(OUT/'laws/HAR-atoms.npz');rl=z['logrange']
    for factor in [.8,1.2]:
      central=np.nanmean(np.log(np.maximum(rl,1e-12)),axis=1);cal=np.exp(central[:,None]+factor*(np.log(np.maximum(rl,1e-12))-central[:,None]));probs=np.stack([(cal>1.5*d.median_range21.to_numpy()[:,None]).mean(axis=1),(cal<.75*d.median_range21.to_numpy()[:,None]).mean(axis=1),parent[:,2],parent[:,3]],axis=1);pred['HAR_disp'+str(factor)]=np.broadcast_to(probs[:,None,:],(len(d),W,K)).copy()
    for name in ['logit_base','logit_rich']:
      pr=np.stack([d[name+'_expansion'],d[name+'_contraction'],d[name+'_magnitude50'],d.raw_direction.fillna(.5)],axis=1);pred['V34_'+name]=np.broadcast_to(pr[:,None,:],(len(d),W,K)).copy()
    for month,ii,jj in folds(d,development):
      ii=ii[np.isfinite(Y[ii]).all(axis=(1,2))&d.parent_valid.iloc[ii].to_numpy()];jj=jj[d.parent_valid.iloc[jj].to_numpy()&np.isfinite(Y[jj]).all(axis=(1,2))]
      if len(np.unique(dates[ii]))<40 or not len(jj):continue
      for key in keys.iloc[jj].unique():
        ks=jj[keys.iloc[jj].eq(key).to_numpy()];hist=ii[keys.iloc[ii].eq(key).to_numpy()];hist=hist if len(hist)>=20 else ii
        for name,train in [('history',hist),('rolling21',hist[-21:]),('rolling63',hist[-63:]),('pooled',ii)]:pred[name][ks]=np.mean(Y[train],axis=0)[None,:,:]
        for sign in [-1,0,1]:
          ss=ks[np.sign(d.gap.iloc[ks])==sign];hh=hist[np.sign(d.gap.iloc[hist])==sign];hh=hh if len(hh)>=20 else hist
          if len(ss):pred['gap_frequency'][ss]=np.mean(Y[hh],axis=0)[None,:,:]
        bias=np.mean(Y[hist]-parent[hist,None,:],axis=0);pred['HAR_static'][ks]=np.clip(parent[ks,None,:]+bias[None,:,:],.002,.998)
      for model,cols in NEW.items():
        X=d[cols].to_numpy(float);response=(Y[ii]-parent[ii,None,:]).reshape(len(ii),-1);mu,res,st=fit_many(X[ii],response,dates[ii],X[jj]);p=np.clip(mu.reshape(len(jj),W,K)+parent[jj,None,:],.002,.998)
        if model=='direction':p[~d.high_state.iloc[jj].to_numpy(),:,3]=parent[jj[~d.high_state.iloc[jj].to_numpy()],None,3]
        pred[model][jj]=p;states.append(dict(month=month,model=model,columns=cols,worlds=worlds,training_case_ids=ii,**st))
      X=d[VOL+COMP+TECH+CONTEXT].to_numpy(float);response=np.log(np.maximum(R[ii],1e-12)/d.parent_range_logmean.iloc[ii].to_numpy()[:,None]);mu,res,st=fit_many(X[ii],response,dates[ii],X[jj]);shape[jj]=np.array([.8,.9,1.,1.1,1.2])[np.argmin(abs(np.exp(np.clip(mu,-1,1))[:,:,None]-np.array([.8,.9,1,1.1,1.2])[None,None,:]),axis=2)];states.append(dict(month=month,model='shape',columns=VOL+COMP+TECH+CONTEXT,worlds=worlds,training_case_ids=ii,**st));print(stage,month,'event/shape',len(np.unique(dates[ii])),'dates',flush=True)
    save('models/'+stage+'-fits.json',states);keep=np.arange(len(d)) if actual or development else np.flatnonzero(primary(d));np.savez_compressed(target('models/'+stage+'-predictions.npz'),case_ids=keep,worlds=np.array(worlds),Y=Y[keep],logrange=R[keep],shape=shape[keep],permutation_case_ids=P,**{name:a[keep] for name,a in pred.items()});return d,pred,Y,shape

def dev():
    assert not (OUT/'candidate-registration.json').exists();d,p,Y,shape=run([0],True);mask=primary(d)&d.day.le(DEV_END);th={};summary=[]
    for k,H in enumerate(['H1','H2','H5','H6']):
      scores={}
      for name,a in p.items():
        if name in ['conditional','derivatives','direction']:continue
        valid=mask.to_numpy()&np.isfinite(a[:,0,k])&np.isfinite(Y[:,0,k]);s=pd.Series((a[valid,0,k]-Y[valid,0,k])**2,index=d.day[valid]).groupby(level=0).mean();scores[name]=s.mean();summary.append(dict(hypothesis=H,model=name,dates=len(s),brier=s.mean()))
      best=min(scores,key=scores.get);th[H]=dict(threshold=max(.0025,.01*scores[best]),development_best=best,development_loss=scores[best])
    shape_parent=np.load(OUT/'laws/HAR-atoms.npz')['logrange'];valid=mask.to_numpy()&np.isfinite(shape[:,0]);vals=score(np.expm1(shape_parent[valid]),d.arithmetic_range[valid].to_numpy())['crps'];mean=pd.Series(vals,index=d.day[valid]).groupby(level=0).mean().mean();th['H3']=dict(threshold=max(.00001,.02*mean),development_parent_crps=mean);th['H4']=dict(threshold_floor=.001,formula='max(.001,2%development strongest timing-parent loss), calculated from development-only bands before confirmation timing scoring')
    write('models/development-event-controls.csv',pd.DataFrame(summary));save('candidate-registration.json',dict(utc=now(),before_new_confirmation_candidate_scoring=True,primary_hypotheses=6,thresholds=th,source_additions_sha256=sha(OUT/'database/additions.csv.gz'),source_parent_sha256=sha(OUT/'database/parent-forecasts.csv.gz'),features=NEW,shape_grid=[.8,.9,1,1.1,1.2],state_rule='PredictedHARexpansion >past60observation75th percentile in development, frozen full-development75th percentile in2026; no realized future state used',null_refinement='Expansion and contraction are generated together by range-PIT inversion, preserving disjointness and the same protected HAR range law; refines the registered binary-PIT implementation without changing hypotheses or controls.',restrictions='No code mutates any predecessor or operational system. Secondary studies do not inherit primary significance.'))
    print('V35 development thresholds frozen',th,flush=True)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='development':dev()
    elif sys.argv[1]=='actual':assert (OUT/'candidate-registration.json').exists();run([0])
    else:run(list(range(int(sys.argv[1]),int(sys.argv[2]))))
