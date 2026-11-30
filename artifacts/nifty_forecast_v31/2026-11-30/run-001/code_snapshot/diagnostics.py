from .common import *
from .summarize import ci

def main():
    recipes=read_csv(OUT/'models/law-recipes.csv.gz');rows=[]
    for day,g in recipes.groupby('day'):
      laws=np.load(OUT/'laws'/f'{day}.npz')
      for q in g.itertuples():
       w=laws[q.parent+'|'+q.clock+'|'+q.model+'|weights'];n=len(w);rows.append(dict(day=day,parent=q.parent,clock=q.clock,model=q.model,ESS=1/np.sum(w*w),max_weight=w.max(),min_weight=w.min(),total_variation_from_uniform=.5*np.sum(abs(w-1/n)),KL_from_uniform=np.sum(w*np.log(np.maximum(n*w,1e-300)))))
    comp=pd.DataFrame(rows);write('verification/scenario-weight-composition.csv.gz',comp)
    scores=read_csv(OUT/'scores/C.csv.gz');scores=scores[scores.horizon.isin(PRIMARY)];merged=scores[['day','parent','clock','horizon','model']].merge(recipes,on=['day','parent','clock','model'],validate='many_to_one').merge(comp,on=['day','parent','clock','model'],validate='many_to_one');changes=[]
    for key,g in merged.groupby(['parent','clock','horizon']):
      h=key[2];base=g[g.model.eq('parent')].set_index('day');bmean=base['mean'+str(h)];bvar=base['variance'+str(h)]
      for model,t in g.groupby('model'):
       t=t.set_index('day');delta=t['mean'+str(h)]-bmean.reindex(t.index);dv=t['variance'+str(h)]-bvar.reindex(t.index);changes.append(dict(parent=key[0],clock=key[1],horizon=h,model=model,n=len(t),mean_return_shift=delta.mean(),max_abs_return_shift=delta.abs().max(),mean_variance_shift=dv.mean(),ESS_mean=t.ESS.mean(),ESS_min=t.ESS.min(),TV_mean=t.total_variation_from_uniform.mean(),KL_mean=t.KL_from_uniform.mean()))
    write('comparison/location-scale-composition.csv',pd.DataFrame(changes));associations=[];rep=read_csv(OUT/'replay/asymmetry-properties.csv')
    for (parent,clock,h),g in scores[scores.model.eq('V30_sign')].groupby(['parent','clock','horizon']):
      z=g.set_index('day');base=scores[scores.parent.eq(parent)&scores.clock.eq(clock)&scores.horizon.eq(h)&scores.model.eq('parent')].set_index('day');rp=rep[rep.parent.eq(parent)&rep.clock.eq(clock)].set_index('day').reindex(z.index)
      for metric in ['upvar_crps','downvar_crps','rv_crps','joint']:
       gain=base[metric].reindex(z.index)-z[metric]
       for quantity in ['change_mean'+str(h),'change_variance'+str(h)]:associations.append(dict(parent=parent,clock=clock,horizon=h,metric=metric,quantity=quantity,correlation=np.corrcoef(gain,rp[quantity])[0,1],note='Descriptive association; notcausalfraction'))
    write('comparison/mean-risk-associations.csv',pd.DataFrame(associations));rest=[]
    for (parent,clock,h),g in scores[scores.model.eq('V30_mean_restored')].groupby(['parent','clock','horizon']):
      t=g.set_index('day');strong='raw_IV' if h==5 else ('Gaussian_EGARCH' if clock=='1500' else 'refreshed_Gaussian')
      for label,b in [('V30_sign',scores[scores.parent.eq(parent)&scores.clock.eq(clock)&scores.horizon.eq(h)&scores.model.eq('V30_sign')]),('strong_parent',scores[scores.parent.eq(strong)&scores.clock.eq(clock)&scores.horizon.eq(h)&scores.model.eq('parent')])]:
       b=b.set_index('day').reindex(t.index)
       for metric in ['joint','energy','upvar_crps','downvar_crps','rv_crps','endpoint_crps']:
        diff=b[metric]-t[metric];row=dict(parent=parent,clock=clock,horizon=h,comparator=label,metric=metric,n=len(t),gain=diff.mean(),later_gain=diff[t.cohort.eq('later')].mean())
        for bl in [21,42]:row[f'low{bl}'],row[f'high{bl}']=ci(diff,bl)
        rest.append(row)
    write('comparison/V30-mean-restoration-paired.csv',pd.DataFrame(rest));print('Location/scale/scenario-composition diagnostics complete',len(rows),flush=True)

if __name__=='__main__':main()
