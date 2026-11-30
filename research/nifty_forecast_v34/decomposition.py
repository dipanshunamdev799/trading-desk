"""Track A exact replay, gap-only controls and explicitly recipe-specific component attribution."""
from .common import *
from .fit import fit_many,weights
from research.nifty_forecast_v33.fit import one as old_one,columns as old_columns,score
import math

def wquant(v,w,q):
    ix=np.argsort(v);v=np.asarray(v)[ix];w=np.asarray(w)[ix];F=np.cumsum(w)/np.sum(w);return np.interp(q,F,v)
def a2law(g,yy,ii,current):
    if not np.isfinite(current):return np.quantile(yy[ii],Q)
    jj=ii[np.isfinite(g[ii])&(np.sign(g[ii])==np.sign(current))]
    if len(jj)<15:return np.quantile(yy[ii],Q)
    values=np.r_[yy[jj],yy[ii]];w=np.r_[np.ones(len(jj)),np.full(len(ii),20/len(ii))];return wquant(values,w,Q)
def track():
    assert (OUT/'candidate-registration.json').exists() and not (OUT/'decomposition/scores.csv').exists()
    x=read(V33/'database/panel.csv.gz');x=x[x.clock.eq('0855')].sort_values('i').reset_index(drop=True);y=read(V33/'database/targets.csv');m=read(prior(25)/'database/daily-observations.csv',index_col=0);old=read(V33/'models/core-scores.csv.gz');old=old[old.clock.eq('0855')&old.model.eq('control')&old.day.gt(DEV_END)];daily=old[old.target.eq('daily')].set_index('day');gaps=old[old.target.eq('gap')].set_index('day');z=np.load(V33/'laws/core-laws.npz');off=z['offsets'];aa=z['atoms'];rows=[];laws=[];index=[];fits=[];checks=[];factor=[]
    G=y.gap.to_numpy();R=y.regular.to_numpy();D=y.daily.to_numpy();g=x.gift_latest.to_numpy();fullcols=old_columns(x);giftcols=['gift_latest','gift_cash_basis','gift_past_bias']
    for day,parent in daily.iterrows():
      i=int(parent.i);ii=np.flatnonzero((np.arange(len(y))<i)&(y.mature_ns.to_numpy()<x.decision_ns.iloc[i])&np.isfinite(D))[-252:];ir=np.flatnonzero((np.arange(len(y))<i)&(y.mature_ns.to_numpy()<x.decision_ns.iloc[i])&np.isfinite(R))[-252:];gaprow=gaps.loc[day];glog=np.log1p(aa[off[int(gaprow.law)]:off[int(gaprow.law)+1]]);parentlaw=aa[off[int(parent.law)]:off[int(parent.law)+1]].copy();re=old_one(x,y,i,'daily',fullcols)[0];checks.append(dict(day=day,n_train=len(ii),maximum_atom_error=float(np.max(np.abs(re-parentlaw)))))
      n=512;donor=ii[np.floor((np.arange(n)+.5)/n*len(ii)).astype(int)];params={};joint={}
      for name,cs in [('full',fullcols),('GIFT_only',giftcols)]:
        X=x.reindex(columns=cs).to_numpy(float);mu,res,st=fit_many(X[ii],np.c_[G[ii],R[ii]],y.i.to_numpy()[ii],X[i:i+1]);j=np.floor((np.arange(n)+.5)/n*len(ii)).astype(int);joint[name]=(mu[0,0]+res[j,0],mu[0,1]+res[j,1],mu[0],res[j]);params[name]=dict(columns=cs,**st)
      rbank=np.quantile(R[ir],Q);ab=np.quantile(np.abs(R[ir]),(np.arange(80)+.5)/80);symmetric=np.r_[ab,-ab];a5=[];bandwidth=max(.75*np.std(G[ii]),.0005)
      for gg in glog:
        w=np.exp(-.5*((G[ii]-gg)/bandwidth)**2)+30/len(ii);a5.append(gg+wquant(R[ii],w,Q))
      lawslog={'A0_neutral':np.r_[np.maximum(np.quantile(abs(D[ii]),(np.arange(80)+.5)/80),1e-12),-np.maximum(np.quantile(abs(D[ii]),(np.arange(80)+.5)/80),1e-12)],'A1_history':np.quantile(D[ii],Q),'A2_GIFT_sign':a2law(g,D,ii,g[i]),'A3_gap_neutral_RTH':(glog[:,None]+symmetric).ravel(),'A4_gap_historical_RTH':(glog[:,None]+rbank).ravel(),'A5_gap_conditioned_RTH':np.array(a5).ravel(),'A6_exact_V33':np.log1p(parentlaw),'A7_joint':joint['full'][0]+joint['full'][1]}
      for name,law in lawslog.items():
        atoms=np.expm1(law);s=score(atoms,np.expm1(D[i]),i);k=len(laws);laws.append(atoms);index.append(dict(law=k,day=day,model=name,n_atoms=len(atoms)));rows.append(dict(day=day,i=i,model=name,segment=segment(day),observed_GIFT=bool(np.isfinite(g[i])),n_train=len(ii),close_mean_error=m.previous_close.iloc[i]*(s['mean']-s['actual']),close_absolute_error=m.previous_close.iloc[i]*s['mean_ae'],**s))
      fits.append(dict(day=day,training=ii,regular_training=ir,component_parameters=params,A5_bandwidth=bandwidth,source_parent_law=int(parent.law),source_gap_law=int(gaprow.law)))
      #32controlled interventions on A7; does not pretend A6 has a unique causal decomposition.
      for mask in range(32):
        S,M,L,C,P=[bool(mask&(1<<k)) for k in range(5)];gg,rr,mu,res=joint['full' if P else 'GIFT_only'];gg=gg.copy();rr=rr.copy()
        if not M:gg*=max(np.mean(abs(G[ii])),1e-6)/max(np.mean(abs(gg)),1e-6)
        if not S:gg=np.abs(gg)*np.where(np.arange(n)%2,1,-1)
        if not L:rr-=np.median(rr)
        if not C:rr=rr[(np.arange(n)*149+37)%n]
        a=np.expm1(gg+rr);sc=score(a,np.expm1(D[i]),i);factor.append(dict(day=day,mask=mask,brier=sc['brier'],accuracy=sc['correct'],crps=sc['crps']))
    f=pd.DataFrame(rows);write('decomposition/scores.csv',f);write('decomposition/law-index.csv',pd.DataFrame(index));np.savez_compressed(target('decomposition/laws.npz'),atoms=np.concatenate(laws),offsets=np.r_[0,np.cumsum([len(q) for q in laws])]);save('decomposition/fits.json',fits);write('replay/V33-exact-replay.csv',pd.DataFrame(checks));assert len(checks)==217 and max(r['maximum_atom_error'] for r in checks)<1e-12
    write('decomposition/factorial.csv.gz',pd.DataFrame(factor));sh=[];F=pd.DataFrame(factor)
    for day,q in F.groupby('day'):
      q=q.set_index('mask')
      for k,name in enumerate(['opening_sign','opening_magnitude','regular_location','gap_regular_dependence','other_price']):
        value=0.;acc=0.
        for mask in range(32):
          if mask&(1<<k):continue
          size=mask.bit_count();w=math.factorial(size)*math.factorial(4-size)/math.factorial(5);value+=w*(q.loc[mask,'brier']-q.loc[mask|(1<<k),'brier']);acc+=w*(q.loc[mask|(1<<k),'accuracy']-q.loc[mask,'accuracy'])
        sh.append(dict(day=day,component=name,Brier_skill_contribution=value,accuracy_contribution=acc))
    write('decomposition/Shapley.csv',pd.DataFrame(sh));save('decomposition/receipt.json',dict(utc=now(),original_confirmation_dates=217,common_observed_GIFT=int(f[f.model.eq('A6_exact_V33')].observed_GIFT.sum()),exact_max_error=max(r['maximum_atom_error'] for r in checks),factorial='32A7interventions,512pairedatoms; Shapleysum is A7all-switches versusdefinedall-offbaseline. Not causal percentages ofA6accuracy.',sourceprotected_recipe_unchanged=True))
    #Keep all protected references visible, with original target/clock/sample identities.
    for name in ['V16-opening.csv','V17-opening.csv','V27-risk.csv','weekly-monthly-protected.csv']:write('replay/'+name,read(V33/'replay'/name))
    print('Exact217V33control, A0–A7 and32component diagnostics completed',flush=True)
if __name__=='__main__':track()
