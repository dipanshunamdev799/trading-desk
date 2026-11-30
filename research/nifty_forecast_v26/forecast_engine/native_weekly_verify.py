"""Focused chronology and complete-law checks for the repaired weekly chain."""
from .common import *
from .native_weekly import HOME,save_local
from .native_weekly_proxy import forecast_means,proxy_only

def run(day):
    from .native_core import Decision
    ctx=Decision.make(day,5);home=HOME/'preparations'/day
    p=dict(np.load(home/'component-panel-current.npz',allow_pickle=False));f=forecast_means(ctx,p)
    days=pd.Index(p['days']);start=pd.read_csv(HOME/'v21-proxy-features.csv').day.max()
    p['cohort5']=np.array(['included' if c or d>start else '' for c,d in zip(p['cohort5'],days)],dtype='U8')
    # Reuse the exact dated sector simplex weights already reconstructed by the
    # generation gate, recomputing only additional cash-date rows locally.
    from research.nifty_forecast_v21.reconstruction import simplex
    from research.nifty_forecast_v21.common import SECTORS
    weights=np.load(root_for(21)/'tracking-factors.npz',allow_pickle=False)['sector_weights'];n0=len(weights)
    w=np.full((len(days),weights.shape[1]),np.nan);w[:n0]=weights
    # The proxy does not use the unscored current target or reconstruction
    # basis. The current sector weights are sufficient for the sentinel query.
    # Full sector target-horizon predictions require only the observed daily
    # tape; use V21's sector-weights reconstruction from current source receipts.
    from .native_core import prepare
    data=prepare(ctx);r=data['official'].reindex(days).pct_change(fill_method=None);a=r[list(SECTORS.values())].to_numpy(float);m=r.nifty50.to_numpy(float);prior=np.full(a.shape[1],1/a.shape[1])
    for i in range(n0,len(days)):
        t=np.flatnonzero(np.isfinite(a[:i]).all(axis=1)&np.isfinite(m[:i]))[-140:];w[i]=simplex(a[t],m[t],prior)
    sample=pd.read_csv(root_for(21)/'daily-index-reconstruction.csv');refs=pd.read_csv(root_for(21)/'protected-return-cases.csv.gz')
    recipes,before=proxy_only(p,f,sample,refs,w)
    malicious={k:np.array(v,copy=True) for k,v in p.items()};future=malicious['end5']>=day
    for k in ('target5','sector_target5','index5'):malicious[k][future]=12345.
    f2=forecast_means(ctx,malicious);np.testing.assert_array_equal(f['mean5'],f2['mean5'])
    recipes2,after=proxy_only(malicious,f2,sample,refs,w)
    np.testing.assert_array_equal(before,after)
    n=0
    for filename in ('weekly-correction-laws.npz','newly-matured-price-reaction-laws.npz','newly-matured-omitted-parent-laws.npz','newly-matured-v21-asymmetry-laws.npz','v21-v22-v23-domestic-laws.npz','newly-matured-v22-domestic-laws.npz'):
        book=np.load(home/filename,allow_pickle=False);o=book['offsets'];a=book['atoms'];q=book['weights'];assert len(a)==len(q)==o[-1] and np.isfinite(a).all() and np.isfinite(q).all() and (q>=0).all()
        np.testing.assert_allclose(np.add.reduceat(q,o[:-1]),1,atol=2e-12,rtol=0);n+=len(o)-1
    base=read('pipeline/weekly/current-generation-status.json');v21=read('pipeline/weekly/proxy-current-receipt.json');v22=read('pipeline/weekly/domestic-current-generation.json');fits=[]
    for key in ('newly_matured_price_reaction_parents','newly_matured_omitted_parents'):fits+=base[key]
    fits+=v21['newly_matured_v21_parents']+v22['newly_matured_v22_parents']
    assert all(r['last_mature']<r['day'] and all(d<r['day'] for d in r['training_days']) for r in fits)
    assert all(r['last_mature']<day for r in v22['fitted_states'].values()) and v21['last_mature']<day
    receipt=dict(verified_at_utc=now(),decision=day,complete_laws_checked=n,dated_additional_fit_states_checked=len(fits),future_target_sentinel_rows=int(future.sum()),future_target_proxy_sentinel='exactly unchanged after replacing all not-yet-matured stock/sector/index targets with12345',proxy_rows=len(before),historical_replay_laws=read('pipeline/weekly/historical-replay.json')['laws'],new_issues=0)
    save_local('current-verification.json',receipt);print('Verified weekly current laws and future-label sentinel:',receipt)
    return receipt

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--decision-date',required=True);run(parser.parse_args().decision_date)
