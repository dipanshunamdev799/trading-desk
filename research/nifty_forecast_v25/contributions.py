"""Dated guarded-snapshot contribution proxies, never official divisor attribution."""
import sqlite3
from .common import *

def main():
    source=root_for(21)/'equity-panel.npz'
    with np.load(source) as z:
        days=z['days'];symbols=z['symbols'];weights=z['weight_lag5'];vintage=z['vintage_lag5'];returns=z['return_adjusted'];eligible=z['eligible']
    a,b=np.where(weights>0)
    assert all(FIRST<=str(d)<=FREEZE for d in days) and all(not v or str(v)<str(d) for v,d in zip(vintage,days))
    data=pd.DataFrame(dict(day=days[a],symbol=symbols[b],weight_snapshot_day=vintage[a],guarded_lag_sessions=5,snapshot_weight=weights[a,b],observed_adjusted_return=returns[a,b],
        constituent_eligible=eligible[a,b],contribution_proxy=weights[a,b]*returns[a,b]))
    write('database/dated-constituent-contribution-proxies.csv.gz',data)
    summary=data.assign(known_weight=lambda x:x.snapshot_weight.where(x.observed_adjusted_return.notna(),0)).groupby('day',as_index=False).agg(members=('symbol','size'),snapshot_weight_sum=('snapshot_weight','sum'),known_return_weight=('known_weight','sum'),snapshot_contribution_sum=('contribution_proxy',lambda x:x.sum(min_count=1)))
    write('database/constituent-contribution-coverage.csv',summary)
    with sqlite3.connect(OUT/'database/daily-innovations.sqlite') as con:data.to_sql('dated_contribution_proxies',con,if_exists='replace',index=False)
    save('database/contribution-source.json',dict(created_at_utc=now(),source=str(source.relative_to(ROOT)),sha256=sha(source),rows=len(data),covered_sessions=len(summary),total_sessions=len(days),
        identity='Authentic dated monthly snapshot weights, delayed5sessions, multiplied by observed adjusted stock returns. These are snapshot-weight contribution PROXIES, not official daily freefloat/divisor index-point contributions. Weights not renormalized when quotes missing.',
        vintage='Same historical guarded weights asV21, retained independently from any future company return forecast. Same-session realized contributions are outcomes, never native predictors.',
        model_inputs='Companion table only; root frozen six-field dailyinputCSV and primary/H11 modelstates unchanged.',
        missing='Daily official freefloat,divisor and every constituent-action attribution remain unavailable. Empty early weight snapshots remain missing coverage, not zero contributions.'))
    print('Dated snapshot-weight contribution proxies:',len(data),'rows;',len(summary),'covered sessions.',flush=True)

if __name__=='__main__':main()
