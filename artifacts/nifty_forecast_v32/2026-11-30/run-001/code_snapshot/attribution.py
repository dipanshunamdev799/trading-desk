from .common import *
from .core import *
def bounded_match(a,features,targets,prior=None):
 cell=(a[:,0,3]>0).astype(int)+2*(a[:,1,3]>0);F=np.c_[(cell[:,None]==np.arange(4)).astype(float),a[:,0,3],a[:,1,3]];T=np.c_[F,features];scale=np.maximum(np.sqrt(np.mean(T*T,axis=0)),1e-10);T=T/scale;prior=np.full(len(a),1/len(a)) if prior is None else prior;desired=np.r_[F.mean(axis=0),targets]/scale-prior@T;delta=T@np.linalg.pinv(T.T@T,rcond=1e-12)@desired;ratio=delta/np.maximum(prior,1e-15);factor=min(1.,.5/max(np.max(abs(ratio)),1e-12));w=prior+factor*delta;return w,factor
def main():
 pop=read_csv(OUT/'database/populations.csv');m=read_csv(OUT/'database/daily.csv',index_col=0);scales=read_csv(V31/'registration-frozen-scales.csv').set_index('horizon');work=[];rows=[];properties=[]
 for day in sorted(pop[pop.horizon.eq(21)].day):
  a=np.load(OUT/'parents'/f'{day}.npz')['Gaussian_EGARCH'];laws=np.load(V31/'laws'/f'{day}.npz');p=laws['Gaussian_EGARCH|1500|V30_path'];b=atoms(p);ww=laws['Gaussian_EGARCH|1500|V30_mean_restored|weights'];v=a[:,1,2];tv=b[:,1,2];tm=ww@tv;ts=ww@(tv*tv);work.append((day,a,b,ww,tm,ts));properties.append(dict(day=day,mean_ratio=tm/v.mean(),second_ratio=ts/np.mean(v*v)))
 globalratio=pd.DataFrame(properties)[['mean_ratio','second_ratio']].mean().to_numpy()
 for day,a,b,ww,tm,ts in work:
  v=a[:,1,2];d=a[:,1,1]/np.maximum(v,1e-15);bins=np.quantile(v,[.2,.4,.6,.8]);bucket=(v[:,None]<=bins).astype(float);tb=np.array([ww@(b[:,1,2]<=x) for x in bins]);controls={'parent':(np.full(len(a),1/len(a)),1.),'mean_restored':(ww,1.)}
  for label,features,values in [('match_mean',v[:,None],[tm]),('match_second',v[:,None]**2,[ts]),('match_both',np.c_[v,v*v],[tm,ts]),('match_CDF_buckets',bucket,tb),('match_allocation',d[:,None],[ww@(b[:,1,1]/np.maximum(b[:,1,2],1e-15))]),('unconditional_mean',v[:,None],[v.mean()*globalratio[0]]),('unconditional_both',np.c_[v,v*v],[v.mean()*globalratio[0],np.mean(v*v)*globalratio[1]])]:controls[label]=bounded_match(a,features,values)
  wmean=controls['match_mean'][0];wsecond=controls['match_second'][0];controls['mean_then_second']=bounded_match(a,np.c_[v,v*v],[wmean@v,ts],wmean);controls['second_then_mean']=bounded_match(a,np.c_[v,v*v],[tm,wsecond@(v*v)],wsecond)
  for model,(w,factor) in controls.items():
   bank=b if model=='mean_restored' else a
   for hh,h in enumerate(H):
    if not ((pop.day==day)&(pop.horizon==h)).any():continue
    i=m.index.get_loc(day);rr=m.daily_log.iloc[i+1:i+h+1].to_numpy();y=np.array([252*np.mean(np.maximum(rr,0)**2),252*np.mean(np.minimum(rr,0)**2),252*np.mean(rr**2),np.expm1(rr.sum())]);sc=risk_score(bank[:,hh,2],w,y[2],SEED+h,anchor=np.mean(a[:,hh,2]));sc.update(joint_score(bank[:,hh],w,y,h,scales.loc[h,['up_scale','down_scale']].to_numpy(float)));rows.append(dict(day=day,parent='Gaussian_EGARCH',clock='1500',horizon=h,model=model,bound_shrink=factor,target_mean21=tm,achieved_mean21=w@bank[:,1,2],target_second21=ts,achieved_second21=w@(bank[:,1,2]**2),**sc))
 write('attribution/cases.csv.gz',pd.DataFrame(rows));save('attribution/definition.json',dict(utc=now(),exposed=True,selection_eligible=False,global_ratios=globalratio,matching='Boundedminimumnormprobabilitycorrection preservingparentjointsigncellsandarithmeticmeans; eachstepsweightchange<=.5priorweight. Partialtargetmatchesexplicitlyrecorded.',order='Actualmean-thensecondmomentandreverseorder,retainfirstachievedmomentatsecondstep; boundsmakeorderdependencepossible. NotuniquecausalShapleydecomposition. Initialmixturecontrolsretaineddevelopmentonly.'))
 print('V31attributioncontrols',len(rows),flush=True)
if __name__=='__main__':main()
