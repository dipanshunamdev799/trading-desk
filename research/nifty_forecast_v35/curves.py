"""Coherent bridge curves preserve each parent endpoint, hence p(up) and E arithmetic return."""
from .engine import *
from .data import book
from research.nifty_forecast_v34.paths import rv5
FACTORS=np.array([.8,.9,1.,1.1,1.2])
FIELDS=['range_log','range','dd_log','drawdown','true_upward','runup_log','high','low','variance','rv5_offset','dd_envelope_lower','dd_envelope_upper','high_from_mark','low_from_mark','close_from_mark']

def transform(a,h,l,factor,H):
    cash=a[:,:H+1];line=np.linspace(0,1,H+1)[None,:]*cash[:,-1,None];z=factor*cash+(1-factor)*line;u=np.maximum(factor*h+(1-factor)*line[:,1:],np.maximum(z[:,:-1],z[:,1:]));lo=np.minimum(factor*l+(1-factor)*line[:,1:],np.minimum(z[:,:-1],z[:,1:]));full=np.c_[z,a[:,-1]] if a.shape[1]>H+1 else z;return full,u,lo

def functional(a,u,lo,H,lag):
    hi=np.maximum(u.max(axis=1),np.maximum(0,a[:,-1]));low=np.minimum(lo.min(axis=1),np.minimum(0,a[:,-1]));ran=hi-low;dd=np.max(np.maximum.accumulate(a,axis=1)-a,axis=1);up=np.max(a-np.minimum.accumulate(a,axis=1),axis=1);v=np.sum(np.diff(a[:,:H+1],axis=1)**2,axis=1);running=np.maximum.accumulate(np.c_[np.zeros(len(a)),u],axis=1);lb=np.maximum(np.max(running[:,:-1]-lo,axis=1),dd);ub=np.maximum(np.max(running[:,1:]-lo,axis=1),dd)
    return np.stack([ran,np.expm1(ran),dd,-np.expm1(-dd),np.expm1(hi),up,np.expm1(hi),np.expm1(low),v,rv5(a[:,:H+1]),lb,ub,np.expm1(lag+hi),np.expm1(lag+low),np.expm1(lag+a[:,-1])],axis=-1)

def run():
    d=load();keys=cells(d);z=np.load(OUT/'laws/HAR-atoms.npz');donors=z['donors'];scale=z['scale'];idx=read(V34/'database/path-index.csv');flat=np.load(V34/'database/future-close-paths.npz')['logs'];b=book();cache={};rows=[];atoms=[];checks=[];examples=[];convergence=[];foldmap={month:ii for month,ii,jj in folds(d)}
    def profiles(ids):
      ps=[];hs=[];ls=[]
      for ident in ids:
        ident=int(ident)
        if ident not in cache:
          r=d.iloc[ident];o=int(idx.offset.iloc[ident]);n=int(idx.length.iloc[ident]);a=flat[o:o+n];start=int((r.target_start_ns-b[r.day]['start'])//60_000_000_000);q=b[r.day]['ohlc'][start:start+int(r.duration)];cache[ident]=(a,np.log(q[:,1]/r.start_price_label),np.log(q[:,2]/r.start_price_label))
        a,h,l=cache[ident];ps.append(a);hs.append(h);ls.append(l)
      return np.stack(ps),np.stack(hs),np.stack(ls)
    sample=set(d.loc[primary(d)&d.day.gt(DEV_END)].groupby(['clock','horizon']).head(2).case)
    for i in np.flatnonzero(primary(d)&d.parent_valid):
      r=d.iloc[i];H=int(r.duration);ds=donors[i];a,h,l=profiles(ds);a=a*scale[i];h=h*scale[i];l=l*scale[i];lag=d.lag_log.iloc[ds].to_numpy()*scale[i];aa=[]
      for factor in FACTORS:
        p,u,lo=transform(a,h,l,factor,H);f=functional(p,u,lo,H,lag);aa.append(f);checks.append(dict(case=i,factor=factor,endpoint_error=np.max(abs(p[:,-1]-a[:,-1])),cash_endpoint_error=np.max(abs(p[:,H]-a[:,H])),arithmetic_mean_error=abs(np.expm1(p[:,-1]).mean()-np.expm1(a[:,-1]).mean()),p_up_error=abs((p[:,-1]>0).mean()-(a[:,-1]>0).mean()),geometry_violations=int((u<np.maximum(p[:,:H],p[:,1:H+1])-1e-12).sum()+(lo>np.minimum(p[:,:H],p[:,1:H+1])+1e-12).sum()),minimum_variance=f[:,8].min(),probability_sum=1.))
      atoms.append(np.stack(aa));rows.append(dict(case=i,day=r.day,clock=r.clock,horizon=r.horizon,duration=H,donors=ds,scale=scale[i]));
      if len(examples)<6:examples.append(dict(case=i,day=r.day,clock=r.clock,horizon=r.horizon,parent_close_paths=a[:8],parent_upper=h[:8],parent_lower=l[:8],lag=lag[:8],factors=FACTORS))
      if i in sample:
        ii=foldmap[r.day[:7]];hist=ii[keys.iloc[ii].eq(keys.iloc[i]).to_numpy()&d.duration.iloc[ii].eq(H).to_numpy()&~d.special.iloc[ii].to_numpy()]
        for count in [64,128,256]:
          ids=hist[np.floor((np.arange(count)+.5)/count*len(hist)).astype(int)];ca,ch,cl=profiles(ids);ca*=scale[i];ch*=scale[i];cl*=scale[i];cg=d.lag_log.iloc[ids].to_numpy()*scale[i]
          for factor in [.8,1,1.2]:
            p,u,lo=transform(ca,ch,cl,factor,H);f=functional(p,u,lo,H,cg);s=score(f[None,:,1],[r.arithmetic_range]);convergence.append(dict(case=i,day=r.day,clock=r.clock,horizon=r.horizon,N=count,factor=factor,range_crps=s['crps'][0],mean_range=f[:,1].mean(),mean_variance=f[:,8].mean()))
      if len(rows)%500==0:print('Coherent bridge laws',len(rows),flush=True)
    ids=np.array([r['case'] for r in rows]);a=np.stack(atoms);oldR=np.expm1(z['logrange'][ids]);assert np.max(abs(a[:,2,:,1]-oldR))<1e-12;np.savez_compressed(target('laws/bridge-curves.npz'),case_ids=ids,atoms=a,factors=FACTORS,fields=np.array(FIELDS));save('laws/bridge-recipes.json',rows);save('laws/bridge-examples.json',examples);write('audit/bridge-coherence.csv.gz',pd.DataFrame(checks));write('evidence/scenario-convergence.csv',pd.DataFrame(convergence));save('laws/bridge-receipt.json',dict(utc=now(),case_count=len(ids),grid=FACTORS,scenarios_per_law=N,primary_parent_factor=1.,V34parent_reconstruction_error=float(np.max(abs(a[:,2,:,1]-oldR))),constraints='Same cash endpoint and official endpoint per scenario. Hence unchanged p_up and E arithmetic return exactly; same one-minute unreported lag. Valid high/low projections; nonnegative cashQV; no intrabar ordering.',T5='True high/initial excursion differs from separately retained trough-to-peak runup. Cash vs official closing reconciliation kept distinct.',new_observations_created=0))
    print('Coherent curve construction complete',len(rows),flush=True)
if __name__=='__main__':run()
