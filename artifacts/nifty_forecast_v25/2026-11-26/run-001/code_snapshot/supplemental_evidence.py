"""Inspectable reporting tables; no model fitting or forecast selection."""
import joblib
from .common import *
from .evidence import summary
from research.nifty_forecast_v24.evidence import reliability

def main():
    primary=pd.read_csv(OUT/'primary/cases.csv.gz');bench=pd.read_csv(OUT/'reproduction/benchmark-cases.csv.gz')
    daily=pd.read_csv(OUT/'daily/cases.csv.gz');gap=pd.read_csv(OUT/'gap-controls/cases.csv.gz')
    original=pd.concat([primary,bench,gap],ignore_index=True);bins=[];decomposition=[];moments=[]
    for population,f,groups in [('original',original,['horizon','model']),('daily',daily,['model'])]:
        for key,g in f.groupby(groups):
            key=key if isinstance(key,tuple) else (key,);identity=dict(zip(groups,key));identity['population']=population
            for n in [5,10]:
                d,r=reliability(g,n);decomposition.append(identity|d)
                bins.extend([identity|dict(bin_count=n,**x) for x in r])
            moments.append(identity|dict(mean_forecast_return=float(g['mean'].mean()),median_forecast_return=float(g['median'].mean()),median_absolute_error=float(abs(g['median']-g.actual).mean()),mean_absolute_error=float(abs(g['mean']-g.actual).mean()),actual_mean=float(g.actual.mean()),pit_mean=float(g.pit.mean()),lower_miss80=float(g.miss_low80.mean()),upper_miss80=float(g.miss_high80.mean())))
    write('analysis/calibration-bins.csv',pd.DataFrame(bins));write('analysis/calibration-decomposition.csv',pd.DataFrame(decomposition));write('analysis/forecast-return-moments.csv',pd.DataFrame(moments))
    allend=pd.read_csv(OUT/'analysis/original-horizon-comparison.csv');combined=allend[allend.scope.eq('combined')]
    daily_summary=pd.read_csv(OUT/'analysis/daily-comparison.csv');daily_summary=daily_summary[daily_summary.scope.eq('combined')]
    outputs={
      '01-daily-direction':daily_summary.sort_values('brier'),
      '02-daily-distribution':daily_summary.sort_values('crps'),
      '03-daily-innovation':pd.read_csv(OUT/'analysis/innovation-comparison.csv').sort_values('innovation_crps'),
      '04-dynamic-volatility':pd.read_csv(OUT/'analysis/daily-volatility-comparison.csv').sort_values('second_moment_qlike'),
      '05-weekly-direction':combined[combined.horizon.eq(5)].sort_values('brier'),
      '06-monthly-direction':combined[combined.horizon.eq(21)].sort_values('brier'),
      '07-weekly-distribution':combined[combined.horizon.eq(5)].sort_values('crps'),
      '08-monthly-distribution':combined[combined.horizon.eq(21)].sort_values('crps'),
      '09-dynamic-static':combined[combined.model.str.contains('ridge|state_|gas_|zero_')],
      '10-direct-iterated':combined,
      '11-market-paths':pd.read_csv(OUT/'analysis/full-path-matched-comparison.csv'),
      '12-parameter-uncertainty':pd.read_csv(OUT/'analysis/parameter-propagation-summary.csv')}
    for name,f in outputs.items():write('analysis/leaderboards/'+name+'.csv',f)
    late=[]
    for scope,name in [('original','cases.csv.gz'),('daily','daily-cases.csv.gz')]:
        f=pd.read_csv(OUT/'gap-controls'/name)
        for key,g in f.groupby(['horizon','model'] if scope=='original' else ['model']):
            key=key if isinstance(key,tuple) else (key,);cols=['horizon','model'] if scope=='original' else ['model']
            late.append(dict(zip(cols,key))|dict(population=scope,**summary(g)))
    write('analysis/known-gap-comparison.csv',pd.DataFrame(late))
    states=joblib.load(OUT/'models/preparation.joblib')['states'];rows=[]
    for i,s in states.items():
        for h,head in s['heads'].items():
            ix=np.asarray(head['training']);rows.append(dict(day=s['day'],horizon=str(h),labels=len(ix),distinct_dates=len(np.unique(ix)),features=len(head['model']['indices']),last_training_index=int(ix.max()),latest_mature_ns=s['latest_mature_ns']))
    write('analysis/label-learning-populations.csv',pd.DataFrame(rows))
    extreme_episodes(primary,bench)
    save('analysis/reporting-contract.json',dict(recorded_at_utc=now(),leaderboards=list(outputs),selection='Sorted tables describe point estimates only; no selected candidate is promoted or issued on their basis.',calibration='Bin counts5/10 and intercept/slope are retrospective diagnostics only, never transformations applied to historical forecasts.',known_gap='Late, already-exposed attribution controls, kept outside original33-law primary family andH11 null selector.'))

def extreme_episodes(primary,bench):
    """Outcome-defined episodes, independent of which forecast benefits most."""
    f=pd.read_csv(OUT/'database/daily-observations.csv');position={d:i for i,d in enumerate(f.day)};r=f.daily_log.to_numpy();rows=[];episodes=[]
    all_=pd.concat([primary,bench],ignore_index=True)
    for h in [5,21]:
        g=all_[all_.horizon.eq(h)];dates=sorted(g.day.unique());starts=np.array([position[d] for d in dates]);lo=int(starts.min());hi=int(starts.max())+h
        tape=r[lo:hi];squares=np.convolve(tape*tape,np.ones(5),mode='valid');sums=np.convolve(tape,np.ones(5),mode='valid')
        choices=[('largest_five_session_squared_return',lo+int(np.argmax(squares)),5),('worst_five_session_return',lo+int(np.argmin(sums)),5),('best_five_session_return',lo+int(np.argmax(sums)),5),('largest_absolute_daily_return',lo+int(np.argmax(abs(tape))),1)]
        refs=['V23_direction','V24_distribution'] if h==5 else ['V23_sign','V24_rolling']
        for label,start,length in choices:
            end=start+length-1;keep=(starts+h-1<start)|(starts>end)
            assert keep.sum()>h and (~keep).sum()>0
            episodes.append(dict(horizon=h,episode=label,first_session=f.day.iloc[start],last_session=f.day.iloc[end],removed_origins=int((~keep).sum()),retained_origins=int(keep.sum())))
            for metric in ['brier','crps']:
                mat=g.pivot(index='day',columns='model',values=metric).reindex(dates)
                for reference in refs:
                    for name in primary.model.unique():
                        delta=(mat[reference]-mat[name]).to_numpy()
                        rows.append(dict(horizon=h,episode=label,model=name,reference=reference,metric=metric,n=int(keep.sum()),gain=float(delta[keep].mean()),full_gain=float(delta.mean())))
    write('analysis/extreme-episode-sensitivity.csv.gz',pd.DataFrame(rows));write('analysis/extreme-episode-definitions.csv',pd.DataFrame(episodes))
    save('analysis/extreme-episode-contract.json',dict(recorded_at_utc=now(),classification='Retrospective sensitivity, no candidate selection or independent evidence.',selection='Episodes selected only from official realized returns inside the original evaluation target span, independently of model gains. Remove every forecast whose outcome window intersects the entire selected episode; do not leave partially exposed overlapping labels.',separate='Model-favorable block deletions and leave-month-out diagnostics remain separately preserved in original-stability.csv.gz.'))

if __name__=='__main__':main()
