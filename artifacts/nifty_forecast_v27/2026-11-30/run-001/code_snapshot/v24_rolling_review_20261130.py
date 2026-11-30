"""Exact stateless V24 rolling endpoint adapter, staged only; no scheduler integration.

This recovers shape_rolling_median_idr, not rolling_frequency or a calibrated error law.
Caller must supply the exact contemporaneous parent and complete source-bound donor table.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .review_20261130 import ROOT, OLD, OUT, AUDIT, csv, save, stamp, sha
from research.nifty_forecast_v24.laws import Law, shape_map


def rolling_law(day, target_day, parent, donors):
    if day < '2025-01-01' or target_day > '2026-12-31' or target_day < day:
        raise ValueError('Outside authorized 2025-2026 forecast universe')
    needed={'day','target_day','mature_ns','ret'}
    if not needed.issubset(donors):
        raise ValueError('Complete donor identities, maturities and returns required')
    if donors.day.duplicated().any():
        raise ValueError('Duplicate donor origins are not permitted')
    cut=pd.Timestamp(day+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value
    table=donors.sort_values('day')
    table=table[table.day.ge('2025-01-01')&table.ret.notna()&table.mature_ns.lt(cut)]
    if len(table)<30:
        raise ValueError('Original minimum 30 fully matured donors not met')
    recent=table.iloc[-126:]
    if not recent.target_day.lt(day).all() or not np.isfinite(recent.ret.to_numpy(float)).all():
        raise ValueError('Donor target not complete before the decision')
    donor=Law.build(recent.ret.to_numpy(float))
    law=shape_map(donor,parent,'median_idr')
    return law,dict(model='shape_rolling_median_idr',horizon=21,decision_day=day,target_day=target_day,
        cutoff_ns=int(cut),donors=len(recent),donor_days=recent.day.tolist(),
        donor_target_days=recent.target_day.tolist(),latest_mature_ns=int(recent.mature_ns.max()),
        donor_return_sha256=__import__('hashlib').sha256(recent.ret.to_numpy('<f8').tobytes()).hexdigest(),
        mapping='log-return median/interdecile map to exact anchor_aggregate_position parent; endpoint law only',
        stage='historical replay verified; caller still responsible for current parent and donor source provenance')


def main():
    dest=AUDIT/'v24-rolling-replay.json'
    if dest.exists():
        raise RuntimeError('Preserve completed rolling adapter replay')
    from research.nifty_forecast_v24.data import inputs
    from research.nifty_forecast_v24.common import OUT as V24
    from research.nifty_forecast_v24.laws import score
    f,parents,_,donors,_,_=inputs(21)
    allcases=pd.read_csv(V24/'probability-cases.csv.gz')
    ref=allcases[allcases.horizon.eq(21)&allcases.model.eq('shape_rolling_median_idr')].set_index('day')
    with np.load(V24/'probability-laws.npz') as z:
        atoms,weights,offsets=z['atoms'],z['weights'],z['offsets']
    rows=[]
    generated=[]
    max_atom=max_weight=0.
    for i,c in enumerate(f.itertuples()):
        law,receipt=rolling_law(c.day,c.target,parents[i],donors)
        row=ref.loc[c.day]
        k=int(row.law)
        a,w=atoms[offsets[k]:offsets[k+1]],weights[offsets[k]:offsets[k+1]]
        assert a.shape==law.atoms.shape and w.shape==law.weights.shape
        ae=float(np.max(np.abs(a-law.atoms)))
        we=float(np.max(np.abs(w-law.weights)))
        assert ae<3e-12 and we<2e-12
        max_atom=max(max_atom,ae);max_weight=max(max_weight,we)
        s=score(law,float(c.actual),21)
        assert abs(s['crps']-row.crps)<3e-12 and abs(s['brier']-row.brier)<3e-12
        # Future-donor poison: invisible donors must not affect the current law.
        poisoned=donors.copy()
        future=poisoned.mature_ns.ge(receipt['cutoff_ns'])
        poisoned.loc[future,'ret']=poisoned.loc[future,'ret']*17+.5
        lp,_=rolling_law(c.day,c.target,parents[i],poisoned)
        assert np.array_equal(law.atoms,lp.atoms) and np.array_equal(law.weights,lp.weights)
        rows.append(dict(day=c.day,target_day=c.target,atom_error=ae,weight_error=we,
            brier=s['brier'],crps=s['crps'],future_donor_sentinel_passed=True,**{k:receipt[k] for k in ['donors','latest_mature_ns','cutoff_ns']}))
        generated.append(receipt)
    t=pd.DataFrame(rows)
    csv('v24-rolling-replay-cases.csv',t)
    save('v24-rolling-donor-recipes.json',generated)
    source_paths=[Path(__file__),ROOT/'research/nifty_forecast_v24/experiment.py',
                  ROOT/'research/nifty_forecast_v24/laws.py',V24/'probability-cases.csv.gz',V24/'probability-laws.npz']
    save('v24-rolling-replay.json',dict(verified_at_utc=stamp(),cases=len(t),
        max_atom_error=max_atom,max_weight_error=max_weight,brier=float(t.brier.mean()),crps=float(t.crps.mean()),
        future_donor_sentinel_cases=int(t.future_donor_sentinel_passed.sum()),
        source_hashes={str(p.relative_to(ROOT)):sha(p) for p in source_paths},
        exact_registered_id='V24 shape_rolling_median_idr',
        current_issuance_status='STAGED ADAPTER ONLY. Not added to the prospective panel; exact current parent and current completed donor sources not verified by this historical replay.',
        no_new_issues=True,no_predecessor_writes=True))
    print('V24 rolling adapter reproduced',len(t),'laws; CRPS',t.crps.mean(),'Brier',t.brier.mean(),flush=True)


if __name__=='__main__':
    main()
