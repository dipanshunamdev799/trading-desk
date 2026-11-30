"""Reuse saved calibration-null fits for exact joint-law RV null scores."""
from .common import *
from .core import *
def coeff(model,p):
 ell,d,g=p;c=np.zeros(5);c[0]=1
 if model.startswith('B1'):c[1]=.25*np.tanh(ell/.35)
 elif model.startswith('B2'):c[3]=.25*np.tanh(np.log(d)/np.log(1.35))
 elif model.startswith('B3') or model.startswith('conditional'):c[[1,2]]=[.25*np.tanh(ell/.35),.25*np.tanh(np.log(d)/np.log(1.35))]
 elif model.startswith('B4'):c[4]=.25*np.tanh(g/.2)
 return c
def main():
 z=dict(np.load(OUT/'models/conditional-designs.npz'));states=[dict(np.load(OUT/f'calibration-nulls/states/world-{w:03}.npz')) for w in range(99)];banks={p.stem:dict(np.load(p)) for p in (OUT/'parents').glob('*.npz')};rows=[];maxerror=0.
 for parent,clock in CELLS:
  kk=parent+'|'+clock+'|21';map21={day:j for j,day in enumerate(z[kk+'|days'])}
  for hh,h in enumerate(H):
   key=parent+'|'+clock+'|'+str(h);days=z[key+'|days'];models=MODELS+['conditional_B3'];loss=np.zeros((99,len(models),len(days)))
   for j,day in enumerate(days):
    a=banks[day][parent];t,_=directions(a);x=np.sqrt(a[:,hh,2]);ix=np.argsort(x);x=x[ix];B=np.c_[np.ones(len(x)),t[ix]]/len(x);K=B.T@(x[:,None]*(2*np.cumsum(B,axis=0)-B));y=np.sqrt(np.array([s[key+'|null_y'][j] for s in states]));L=(abs(x[None,:]-y[:,None])+x[None,:])@B
    for k,model in enumerate(models):
     C=[]
     for world,s in enumerate(states):
      ji=map21.get(day);p=np.array([0.,1.,0.]) if ji is None else s[kk+'|rules'][ji,0 if model.endswith('frozen') else 1].copy()
      if model=='conditional_B3' and ji is not None:p[0]=np.clip(p[0]+s[kk+'|prediction'][ji],-.35,.35)
      C.append(coeff(model,p))
     C=np.array(C);loss[:,k,j]=np.sum(C*L,axis=1)-np.einsum('bi,ij,bj->b',C,K,C)
     if j==len(days)//2 and k in [0,3,9]:
      w=B@C[0];maxerror=max(maxerror,abs(loss[0,k,j]-crps(x,w,y[0])))
   means=loss.mean(axis=2);best=means[:,:len(MODELS)].min(axis=1)
   for world in range(99):
    for k,model in enumerate(models):rows.append(dict(world=world,parent=parent,clock=clock,horizon=h,model=model,representation='joint',rv_crps=means[world,k],gain=means[world,0]-means[world,k],gain_vs_best_static=best[world]-means[world,k]))
 assert maxerror<1e-10;write('validation/joint-nulls.csv',pd.DataFrame(rows));save('verification/joint-null-kernel.json',dict(utc=now(),rows=len(rows),max_explicit_score_error=maxerror,refits='Reuseexactexisting99worldfittedstaticrules/conditionalheads; noadditionalworlds',formula='ExactquadraticweightedCRPSonfourprojectedprobabilitydirections',limitation='Parent-calibratedoutcome-null conditionaloneachlaw; preservesblockrankdependence,notacoherentgenerativedailymarketpath acrossoverlappingtargets.'))
 print('ExactjointRVnulls',len(rows),flush=True)
if __name__=='__main__':main()
