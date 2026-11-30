"""Clear inapplicable generic positive-variable scores; retain variance QLIKE definitions."""
from .evaluate import *
def main():
    valid=['logrv','suffix_logrv','next_logrv','rv5','suffix_rv','overnight_variance','squared_daily']
    paths=[*[(OUT/f'models/{s}-scores.csv.gz') for s in ['core','clocks','groups']],*[(OUT/p) for p in ['secondary/remaining-and-nextsession.csv.gz','secondary/ablations-and-placebos.csv.gz','secondary/options-increment.csv.gz','secondary/broad-source-models.csv.gz','secondary/domestic-single-scores.csv.gz']]]
    for path in paths:
      a=read(path)
      if 'qlike' in a:a.loc[~a.target.isin(valid),'qlike']=np.nan;write(path.relative_to(OUT).as_posix(),a)
    a=read(OUT/'scenarios/scores.csv.gz');a.loc[~a.target.isin(valid+['realized_vol']),'qlike']=np.nan;z=np.load(OUT/'scenarios/laws.npz');cols=z['columns'].tolist();V=z['atoms'][:,:,cols.index('realized_vol')];ev=np.mean(V*V,axis=1);use=a.target.eq('realized_vol');ratio=a.loc[use,'actual'].to_numpy()**2/ev[a.loc[use,'law'].to_numpy(int)];a.loc[use,'qlike']=ratio-np.log(ratio)-1;write('scenarios/scores.csv.gz',a)
    # Existing summary rows can be scoped without changing any forecasts or valid scores.
    for path in (OUT/'evaluation').glob('*.csv'):
      a=read(path)
      if 'qlike' in a and 'target' in a:a.loc[~a.target.isin(valid+['realized_vol']),'qlike']=np.nan;write(path.relative_to(OUT).as_posix(),a)
    core=read(OUT/'models/core-scores.csv.gz');core=core[core.day.gt(DEV_END)&core.model.eq('control')];rows=[]
    for (c,k),s in core.groupby(['clock','target']):rows.append(dict(clock=c,target=k,n=len(s),nonoverlap_count=s.day.nunique(),outcome_ESS=ess(s.actual),proper_loss_ESS=ess(s.brier if k in ['gap','regular','daily','remaining'] else s.crps),caution='Initial-positive-autocorrelation diagnostic; not proof of independence'))
    write('evaluation/nonoverlap-and-ESS.csv',pd.DataFrame(rows));save('audit/metric-scope.json',dict(utc=now(),change='Generic positive-variable score helper also produced multiplicative losses for some positive return/range observations. Canonical QLIKE now restricted to explicitly named variance targets; realizedvol row uses actualRV²/EforecastRV².',forecast_atoms_fits_selection_and_Brier_CRPS_unchanged=True,valid_variance_targets=valid,predecessors_untouched=True));print('Metric scope and daily ESS recorded',flush=True)
if __name__=='__main__':main()
