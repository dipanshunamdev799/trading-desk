"""Read-only exact original-target replays; never relabel old targets as new evidence."""
from .common import *

def main():
    import research.nifty_forecast_v17.residual as legacy
    f=read(prior(17)/'intraday-feature-panel.csv.gz');y=read(prior(17)/'intraday-target-panel.csv.gz');original_setup=legacy.setups;rows=[];summ=[]
    legacy.setups=lambda clock,k:[a for a in original_setup(clock,k) if a.name in ['native_control','frozen_parent_residual_history','surprise_direct','surprise_residual','gap_size_only']]
    for clock in ['09:25','10:20']:
      e=legacy.Engine(f[f.cutoff.eq(clock)].set_index('day'),y[y.cutoff.eq(clock)].set_index('day'),clock)
      for k in ['r15','r30','regular_residual']:e.run(k)
      new=pd.DataFrame(e.rows);old=read(prior(17)/('residual-'+clock.replace(':','')+'-scores.csv.gz'));a=new.merge(old,on=['day','cutoff','target','model'],suffixes=('_new','_old'),validate='one_to_one');assert len(a)==len(new)
      for r in a.itertuples():rows.append(dict(version=17,day=r.day,clock=clock,target=r.target,model=r.model,brier_error=abs(r.brier_new-r.brier_old),crps_error=abs(r.crps_new-r.crps_old),p_error=abs(r.p_new-r.p_old)))
      summ.append(dict(version=17,clock=clock,forecasts=len(a),max_brier_error=max(abs(a.brier_new-a.brier_old)),max_crps_error=max(abs(a.crps_new-a.crps_old))));write('replay/V17-'+clock.replace(':','')+'-recomputed.csv.gz',new);print('V17 original surprise replay',clock,len(a),flush=True)
    legacy.setups=original_setup
    from research.nifty_forecast_v33.models import yframe
    from research.nifty_forecast_v33.fit import one,columns,score
    pan=read(V33/'database/panel.csv.gz');targets=read(V33/'database/targets.csv');old=read(V33/'secondary/remaining-and-nextsession.csv.gz');pre=pan[pan.clock.eq('0855')].sort_values('i');new=[]
    for c in ['0925','1020']:
      x=pan[pan.clock.eq(c)].sort_values('i').reset_index(drop=True);yy=yframe(x,targets);x['extra_open_surprise']=x.observed_gap-(pre.gift_latest.to_numpy()+.85*pre.gift_past_bias.to_numpy())
      for r in old[old.clock.eq(c)&old.model.eq('open_surprise')&old.target.isin(['remaining','suffix_logrv'])].itertuples():
        i=int(x.index[x.day.eq(r.day)][0]);law,*_=one(x,yy,i,r.target,columns(x)+['extra_open_surprise']);actual=np.exp(yy[r.target].iloc[i]) if r.target=='suffix_logrv' else np.expm1(yy[r.target].iloc[i]);s=score(law,actual,i);rows.append(dict(version=33,day=r.day,clock=c,target=r.target,model=r.model,brier_error=abs(s['brier']-r.brier),crps_error=abs(s['crps']-r.crps),p_error=abs(s['p_up']-r.p_up)));new.append(dict(day=r.day,clock=c,target=r.target,model=r.model,**s))
    a=pd.DataFrame(rows);assert a.brier_error.max()<1e-10 and a.crps_error.max()<1e-10;write('replay/opening-surprise-exact-checks.csv.gz',a);write('replay/V33-surprise-recomputed.csv.gz',pd.DataFrame(new));save('replay/opening-surprise-receipt.json',dict(utc=now(),V17_forecasts=int(a.version.eq(17).sum()),V33_forecasts=int(a.version.eq(33).sum()),max_brier_error=a.brier_error.max(),max_crps_error=a.crps_error.max(),source_recipes_unchanged=True,old_targets_preserved=True,old_outputs_written=False,scope='V17 original09:25/10:20 r15/r30/regular_residual withfivecontrols/heads; V33sameclocks open_surprise remaining/suffix_logrv. Original targets, populations and inner-fold behavior preserved; V34 new models alone use corrected min32inner dates.'))
if __name__=='__main__':main()
