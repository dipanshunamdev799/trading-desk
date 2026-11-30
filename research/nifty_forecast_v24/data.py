"""As-of forecast cases, fully matured donor outcomes and observable states."""
from .common import *
from .laws import load,piece

PARENT={5:'V23/component_location_only',21:'V22/anchor_aggregate_position'}
FEATURES=['FII_index_futures_d21','index_futures_detail_hhi_z','domestic_rotation_finance','allEQ_advance','reaction_mean','trailing_vol']

def inputs(h):
    cases=pd.read_csv(OUT/'benchmark-cases.csv.gz')
    frame=cases[cases.horizon.eq(h)&cases.model.eq(PARENT[h])].sort_values('day').reset_index(drop=True)
    shape=cases[cases.horizon.eq(h)&cases.model.eq('V23/component_historical_shape_only')].set_index('day').reindex(frame.day).reset_index()
    books=load('benchmark-laws.npz')
    laws=[piece(books,int(i)) for i in frame.law]
    shapes=[piece(books,int(i)) for i in shape.law]
    f=pd.read_csv(ROOT/'artifacts/nifty_forecast_v20/2026-11-25/run-001/asof-features.csv.gz')
    f=f[f.cutoff.eq('preauction_0855')].set_index('day')
    state=f.reindex(frame.day)
    assert (pd.to_datetime(state.decision,utc=True).dt.as_unit('ns').astype('int64').to_numpy()<frame.issue_ns.to_numpy()).all()
    target=pd.read_csv(V22/'international-target-panel.csv.gz')
    target=target[target.code.eq('india')&target.horizon.eq(h)&target.ret.notna()].sort_values('day').reset_index(drop=True)
    feature=pd.read_csv(V22/'international-feature-panel.csv.gz')
    feature=feature[feature.code.eq('india')].set_index('row')
    target['raw_daily_sigma']=target.row.map(feature.raw_daily_sigma)
    target['mom21']=target.row.map(feature.mom21)
    for name in FEATURES:
        target[name]=target.day.map(f[name])
    point=pd.read_csv(V22/'india-protected-point-risk-cases.csv.gz')
    point=point[point.horizon.eq(h)&point.model.eq('raw_iv' if h==5 else 'GJR')].set_index('day').reindex(frame.day)
    assert len(frame)==(265 if h==5 else 217)
    np.testing.assert_allclose(point.actual_vol, np.sqrt(252)*0+target.set_index('day').realized_vol.reindex(frame.day),atol=2e-10,rtol=0)
    return frame,laws,shapes,target,state,point
