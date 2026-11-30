"""Conditional Track-A falsification. Protected opening laws remain fixed in every world."""
from .decomposition import *

def run():
    x=read(V33/'database/panel.csv.gz');x=x[x.clock.eq('0855')].sort_values('i').reset_index(drop=True);y=read(V33/'database/targets.csv');G=y.gap.to_numpy();R=y.regular.to_numpy();N=len(y);X=x[old_columns(x)].to_numpy(float);valid=np.flatnonzero(np.isfinite(G)&np.isfinite(R));center=np.zeros(N);stgen=[]
    # Preserve a past-estimated dependence on the actual gap in the null generator.
    # The actual gap is NEVER a premarket forecasting input.
    Z=np.c_[G,abs(G)]
    for i in range(N):
      ii=valid[valid<i][-252:]
      if len(ii)>=40:
        mu,_,st=fit_many(Z[ii],R[ii,None],y.i.to_numpy()[ii],Z[i:i+1]);center[i]=mu[0,0];stgen.append(dict(i=i,**st))
    resid=R-center;RR=np.tile(R[:,None],(1,100));perms=[]
    for w in range(1,100):
      rng=np.random.default_rng(SEED+707*w);p=np.arange(N);L=21 if w%2 else 42
      for dev in [True,False]:
        ids=np.array([i for i in valid if (y.day.iloc[i]<=DEV_END)==dev]);rot=int(rng.integers(len(ids)));a=np.roll(ids,rot);b=[a[k:k+L] for k in range(0,len(a),L)];rng.shuffle(b);p[ids]=np.roll(np.concatenate(b),-rot)
      RR[:,w]=center+resid[p];perms.append(dict(world=w,indices=p))
    index=read(OUT/'decomposition/law-index.csv');parent=read(OUT/'decomposition/scores.csv');out=[];states=[];gap_scores=read(V33/'models/core-scores.csv.gz');gap_scores=gap_scores[gap_scores.clock.eq('0855')&gap_scores.target.eq('gap')&gap_scores.model.eq('control')].set_index('day');zz=np.load(V33/'laws/core-laws.npz')
    for row in index[index.model.eq('A7_joint')].itertuples():
      i=int(y.index[y.day.eq(row.day)][0]);ii=valid[valid<i][-252:];ir=np.flatnonzero((np.arange(N)<i)&np.isfinite(R))[-252:];mu,res,st=fit_many(X[ii],np.c_[G[ii],RR[ii]],y.i.to_numpy()[ii],X[i:i+1]);j=np.floor((np.arange(512)+.5)/512*len(ii)).astype(int);a=mu[0,0]+res[j,0,None]+mu[0,1:][None,:]+res[j,1:];p=(a>0).mean(axis=0);truth=(G[i]+RR[i])>0;loss=(p-truth)**2
      # Retrieve the original gap law directly, not a deconvolution of A3.
      gs=gap_scores.loc[row.day]
      gap=np.log1p(zz['atoms'][zz['offsets'][int(gs.law)]:zz['offsets'][int(gs.law)+1]]);bank=np.quantile(RR[ir],Q,axis=0);pp=(gap[:,None,None]+bank[None,:,:]>0).mean(axis=(0,1));base=(pp-truth)**2;assert abs(base[0]-parent[parent.day.eq(row.day)&parent.model.eq('A4_gap_historical_RTH')].brier.iloc[0])<1e-12
      for w in range(100):out.append(dict(world=w,day=row.day,candidate_loss=loss[w],control_loss=base[w],gain=base[w]-loss[w]))
      actual=parent[parent.day.eq(row.day)&parent.model.eq('A7_joint')].iloc[0];assert abs(actual.brier-loss[0])<1e-12;states.append(dict(day=row.day,training=ii,**st))
    write('nulls/daily-components.csv.gz',pd.DataFrame(out));save('nulls/daily-generating-states.json',stgen);save('nulls/daily-fits.json',states);save('nulls/daily-permutations.json',perms)
    save('nulls/daily-receipt.json',dict(worlds=99,world0_exact=True,scope='Conditional on authentic premarket covariates, actual gaps and protected GIFT opening laws. Past-only actual-gap conditional RTH mean retained; residuals rotated in21/42dateblocks within development/confirmation; all A7 joint regressions and A4 RTH histories refit. Not an unconditional test of GIFT or a causal decomposition of A6.',primary_candidate='A7 vs A4, plus actual A3/A5/A6 strong-control gates',threshold=.0025))
    print('Track-A99conditional component worlds completed',flush=True)
if __name__=='__main__':run()
