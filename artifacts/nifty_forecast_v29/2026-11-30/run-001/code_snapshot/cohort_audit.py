"""Control horizon-cohort composition and cluster multi-clock losses by date."""
from .common import *
from .summarize import interval

def main():
    l=read_csv(OUT/'lifetimes/cases.csv.gz');rows=[]
    for kind,g in l.groupby('kind'):
        sets=[set(t.day) for _,t in g[g.signal.eq('baseline')].groupby(['clock','horizon'])];days=set.intersection(*sets)
        q=g[g.day.isin(days)]
        for (h,clock,signal),t in q.groupby(['horizon','clock','signal']):rows.append(dict(kind=kind,horizon=h,clock=clock,signal=signal,n=len(t),brier=t.brier.mean(),qlike=t.qlike.mean(),return_mse=t.return_mse.mean()))
    write('comparison/lifetime-matched-cohort-metrics.csv',pd.DataFrame(rows))
    out=[]
    for file,model,parent,metrics,label in [('endpoints/cases.csv.gz','clock_update','no_update',['brier','crps'],'direction_update'),('risk/cases.csv.gz','prefix_bridge','Gaussian_no_update',['rv_crps','variance_qlike'],'risk_update')]:
        t=read_csv(OUT/file);t=t[t.clock.isin(LATE)]
        for h,g in t.groupby('horizon'):
            p=g[g.model.eq(parent)].set_index(['day','clock']);c=g[g.model.eq(model)].set_index(['day','clock']);z=c.join(p[metrics],rsuffix='_parent',how='inner')
            for metric in metrics:
                diff=(z[metric+'_parent']-z[metric]).groupby(level='day').mean().sort_index();r=dict(horizon=h,track=label,metric=metric,date_clusters=len(diff),clock_rows=len(z),mean_gain=diff.mean())
                for block in [21,42]:r[f'low{block}'],r[f'high{block}']=interval(diff,block)
                out.append(r)
    write('comparison/date-clustered-multiclock-intervals.csv',pd.DataFrame(out))
    save('verification/matched-cohort-audit.json',dict(lifetime='Intersectoriginaleligibleorigin dates acrossallavailablehorizons/bothclockswithin eachoutcomekind, thencomputeunchangedforecastlosses. Noextra fitting orhorizonselection.',multiclock='Averagepairedclocklossdifferenceswithineachdatebefore21/42resampling; clockrowsarenotindependentdates.'))
    print('Matched horizon cohorts and multi-clock date clusters saved',flush=True)

if __name__=='__main__':main()
