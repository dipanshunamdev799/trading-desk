"""Materialize every null HAR parent state and prequential mean, with exact saved-loss checks."""
from .engine import *

def run():
    d=frame();keys=cells(d);dates=d.i.to_numpy();receipts=[]
    for p in sorted((OUT/'models').glob('worlds-*-losses.npz')):
      z=np.load(p);worlds=z['worlds'];P=permutations(d,worlds);YV=d.y_risk.to_numpy()[P];X=har_features(d,YV);PH=np.full_like(YV,np.nan);states=[];loss=np.full_like(YV,np.nan)
      for month,ii,jj in folds(d):
        mu=np.zeros((len(jj),len(worlds)));res=np.zeros((len(ii),len(worlds)))
        for w,world in enumerate(worlds):
          a,e,st=fit_many(X[ii,w,:],YV[ii,w,None],dates[ii],X[jj,w,:]);mu[:,w]=a[:,0];res[:,w]=e[:,0];states.append(dict(month=month,world=int(world),target='risk',model='HAR',training_case_ids=ii,**st))
        bank=donor_quantiles(d,ii,res,jj)
        for key in keys.iloc[jj].unique():
          pos=np.flatnonzero(keys.iloc[jj].eq(key).to_numpy());ids=jj[pos];PH[ids]=mu[pos]+np.log(np.mean(np.exp(np.clip(bank[key],-30,20)),axis=0))[None,:];rat=np.exp(np.clip(YV[ids]-PH[ids],-30,30));loss[ids]=rat-np.log(rat)-1
      error=np.nanmax(abs(loss[z['case_ids']]-z['risk_HAR']));assert error<1e-10,error;stage=p.name.removesuffix('-losses.npz');save('models/'+stage+'-HAR-fits.json',states);np.savez_compressed(target('models/'+stage+'-HAR-parent.npz'),logmean=PH,permutation_case_ids=P,worlds=worlds);receipts.append(dict(stage=stage,worlds=len(worlds),states=len(states),maximum_loss_error=error));print('Null parent states materialized',stage,error,flush=True)
    write('audit/null-parent-states.csv',pd.DataFrame(receipts))
if __name__=='__main__':run()
