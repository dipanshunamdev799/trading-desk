"""Complete protected controls and reconstruct the ungated version of the SAME direction fit."""
from .engine import *
def run():
    d=load();parent=event_parents(d);legacy=read(V34/'secondary/classifications.csv.gz');probs={}
    for model in ['history','tree_base','tree_rich']:
      a=legacy[legacy.model.eq(model)];out=np.full((len(d),4),np.nan)
      for k,event in enumerate(['expansion','narrow','magnitude50']):
        q=a[a.event.eq(event)].set_index('case');out[q.index.to_numpy(int),k]=q.probability
      out[:,3]=d.raw_direction.fillna(.5);probs['V34_'+model]=out
    old=read(V34/'scores/simple.csv.gz',usecols=['case','target','model','p_up']);old=old[old.target.eq('return')&old.model.eq('history')].set_index('case');out=np.full((len(d),4),np.nan);out[:,3]=d.case.map(old.p_up);probs['V34_direction_history']=out
    proofs=[]
    for p in sorted((OUT/'models').glob('*-predictions.npz')):
      stage=p.name.removesuffix('-predictions.npz');zf=np.load(p);a={k:zf[k] for k in zf.files};zf.close();ids=a['case_ids'];W=len(a['worlds']);new=np.full((len(ids),W,4),np.nan);states=json.loads((OUT/f'models/{stage}-fits.json').read_text())
      for st in states:
        if st['model']!='direction':continue
        pos=np.flatnonzero(d.day.iloc[ids].str[:7].eq(st['month']).to_numpy()&np.isfinite(a['direction']).all(axis=(1,2)));jj=ids[pos];X=d[st['columns']].to_numpy(float);mu=design(X[jj],st)@np.array(st['coef']);pr=np.clip(mu.reshape(len(jj),W,4)+parent[jj,None,:],.002,.998);new[pos]=pr;gate=d.high_state.iloc[jj].to_numpy();err=np.nanmax(abs(pr[gate,:,3]-a['direction'][pos[gate],:,3])) if gate.any() else 0.;proofs.append(dict(stage=stage,month=st['month'],conditional_state_max_error=err));assert err<1e-10
      a['unconditional_direction']=new;emp=np.stack([d.p_expansion,d.p_contraction,d.p_magnitude,d.raw_direction],axis=1);a['HAR_empirical']=np.broadcast_to(emp[ids,None,:],(len(ids),W,4)).copy()
      for name,pp in probs.items():a[name]=np.broadcast_to(pp[ids,None,:],(len(ids),W,4)).copy()
      neutral=np.full((len(ids),W,4),np.nan);neutral[:,:,3]=.5;a['neutral']=neutral;np.savez_compressed(target(p.relative_to(OUT).as_posix()),**a)
    write('audit/ungated-direction-reconstruction.csv',pd.DataFrame(proofs));save('audit/control-completion.json',dict(utc=now(),protected_history_and_trees_restored=True,direction_unconditional='Exactly same fitted coefficients, without the pre-outcome gate; no new search or fitting',neutral_probability=.5,thresholds_unchanged=True,reason='Required strongest-control and matched-coverage comparisons; added controls may only make qualification harder.'))
if __name__=='__main__':run()
