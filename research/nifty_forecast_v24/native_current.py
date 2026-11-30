"""Read-only fresh domestic inputs and exact saved-phase forecasting.

Old raw observations and states are read without modification. New observations
and actual acquisition times live only in V24 and cannot be backdated.
"""
import time
import joblib
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from .common import *
from .forward import credential, capture
from .laws import Law, store
from .pipeline import V12, V13,native_v14
from research.nifty_forecast_v12.common import matrix
from research.nifty_forecast_v5.data import load as frozen_raw

V5=ROOT/'artifacts/nifty_forecast_v5/2026-11-18/run-001'
V8=ROOT/'artifacts/nifty_forecast_v8/2026-11-20/run-001'

def native_features(data,columns,aggregate_start):
    price=data['nifty_spot'];c=price.close.astype(float);r=c.pct_change(fill_method=None)
    x=pd.DataFrame(index=c.index)
    for h in [1,3,5,10,21,63]:x[f'p_ret{h}']=c.pct_change(h,fill_method=None)
    for h in [5,21,63]:x[f'p_rv{h}']=r.rolling(h).std()
    x['p_trend']=c/c.ewm(span=21,adjust=False).mean()-1
    x['p_range']=price.high/price.low-1
    x['p_acceleration']=x.p_ret5-x.p_ret21/4
    x['p_vix']=data['india_vix'].close.reindex(c.index)
    keep=[k for k in data if not k.startswith(('g_','s_')) and k not in ['nifty_spot','india_vix','niftybees'] and not any(t in k.lower() for t in ['midcap','smallcap'])]
    # I03 recomputed aggregate internals AFTER the original p_ret63 warm-up.
    # Reproduce that missingness boundary, including its first ten sessions.
    aggregate_index=c.index[c.index>=aggregate_start]
    ret={k:data[k].close.reindex(aggregate_index).astype(float).pct_change(5,fill_method=None) for k in keep}
    for k in keep:
        for h in [5,21]:x[f'i_{k}_rel{h}']=data[k].close.reindex(c.index).pct_change(h,fill_method=None)-c.pct_change(h,fill_method=None)
    sr=pd.DataFrame(ret)
    x['i_participation']=sr.gt(0).sum(axis=1)/sr.notna().sum(axis=1).replace(0,np.nan)
    x['i_dispersion']=sr.std(axis=1);x['i_acceleration']=x.i_participation.diff(5)
    x['i_concentration']=sr.abs().max(axis=1)/sr.abs().sum(axis=1).replace(0,np.nan)
    x['i_leadership_persistence']=sr.rank(axis=1).corrwith(sr.shift(5).rank(axis=1),axis=1)
    x['i_defensive_cyclical']=(x.i_nifty_fmcg_rel5+x.i_nifty_pharma_rel5-x.i_nifty_auto_rel5-x.i_nifty_metal_rel5)/2
    return x[columns]

def phase_laws(cache,feature,labels):
    large,small=cache['outer'],cache['inner']
    a=np.c_[np.ones(len(feature)),large['scale'].transform(feature)@large['basis']]
    yy=labels.loc[cache['validation'],'return'].to_numpy(float)
    hist=labels.loc[cache['pool'],'return'].to_numpy(float)
    active=sorted(set(large['phases'])&set(small['phases']))
    residual=[yy-small['phases'][k]['prediction'] for k in active]
    atoms=np.concatenate([(a@large['phases'][k]['beta'])[:,None]+e[None,:] for k,e in zip(active,residual)],axis=1)
    w=np.r_[np.full(atoms.shape[1],.65/atoms.shape[1]),np.full(len(hist),.35/len(hist))]
    return [Law.build(np.maximum(np.r_[v,hist],-.999999),w) for v in atoms]

def grid(law):
    # V13 uses a step inverse CDF, not linearly interpolated quantiles.
    ix=np.searchsorted(np.cumsum(law.weights),(np.arange(512)+.5)/512,side='left').clip(max=len(law.atoms)-1)
    m,s=law.moments()
    return law.atoms[ix],m,float(np.sqrt(s))

def neutral_replay_and_current():
    """Reconstruct old neutral fits before creating the same November-fold law."""
    home=ROOT/'artifacts/nifty_forecast_v10/2026-11-24/run-001'
    checks=[];laws=[]
    with np.load(V13/'prior-endpoint-quantiles.npz') as z:
        prior={(int(h),n,d):(v,m,s) for (h,n,d),v,m,s in zip(z['keys'],z['values'],z['means'],z['sd'])}
    for h in HORIZONS:
        labels=matrix(f'labels-{h}.csv')
        for path in sorted((home/'models').glob(f'base-{h}-*-NEUTRAL.joblib')):
            cache=joblib.load(path);hist=labels.loc[cache['pool'],'return'].to_numpy(float)
            law=Law.build(np.r_[-np.maximum(abs(hist),1e-9),np.maximum(abs(hist),1e-9)])
            for day in cache['query']:
                if (h,'NEUTRAL',day) not in prior:continue
                a,mu,sd=prior[h,'NEUTRAL',day];v,m,s=grid(law)
                np.testing.assert_allclose(v,a,atol=2e-12,rtol=0)
                assert abs(m-mu)<2e-12 and abs(s-sd)<2e-12
                checks.append(dict(horizon=h,day=day,max_grid_difference=float(abs(v-a).max()),state_sha256=sha(path)))
        # First reference close in the November issue fold is October30. This
        # is the same freeze-within-fold pool policy as the original engine.
        pool=labels.index[labels.endpoint.notna()&labels.endpoint.lt('2026-10-30')&labels['return'].notna()][-252:]
        hist=labels.loc[pool,'return'].to_numpy(float)
        laws.append(Law.build(np.r_[-np.maximum(abs(hist),1e-9),np.maximum(abs(hist),1e-9)]))
    store('pipeline/current-neutral-laws.npz',laws)
    save('pipeline/neutral-replay.json',dict(checked_at_utc=now(),historical_laws=len(checks),checks=checks,
        current_laws=2,fold_cutoff='2026-10-30',policy='November fold; last252 fully matured outcomes, exactly mirrored magnitudes; original historical numerical replay first.',new_issues=0))
    return laws

def option_surface_replay_and_current(cash):
    from research.nifty_forecast_v12.options import expiry_surface,Method
    from research.nifty_forecast_v12.alignment import term_iv,calendar
    table=pd.read_csv(V12/'surface-quality.csv',low_memory=False)
    raw=pd.read_csv(V12/'sources/nifty-udiff.csv.gz',low_memory=False)
    source_day='2026-11-17';f=raw[raw.day.eq(source_day)]
    qc=[]
    for expiry,g in f[f.kind.eq('IDO')].groupby('expiry'):
        wanted=table[table.day.eq(source_day)&table.expiry.eq(expiry)&table.method.eq('TRADE')]
        if wanted.empty or wanted.iv_status.iloc[0]!='accepted':continue
        fut=f[f.kind.eq('IDF')&f.expiry.eq(expiry)&f.volume.gt(0)].sort_values('volume').tail(1)
        q,_,_=expiry_surface(g,float(g.spot.iloc[0]),float(fut.close.iloc[0]) if len(fut) else np.nan,Method('TRADE'))
        assert q['iv_status']=='accepted'
        error=abs(q['atm_iv']-float(wanted.atm_iv.iloc[0]));assert error<2e-12
        qc.append(dict(source_day=source_day,expiry=expiry,atm_iv_difference=error))
    assert qc
    source_day='2026-11-23';path=V23/f'forward/native-inputs/NIFTY-FO-{source_day}.csv.gz'
    f=pd.read_csv(path);f=f.rename(columns={'TradDt':'day','FinInstrmTp':'kind','FininstrmActlXpryDt':'expiry','StrkPric':'strike','OptnTp':'side','ClsPric':'close','SttlmPric':'settlement','TtlTradgVol':'volume','OpnIntrst':'oi'})
    spot=float(cash.at[source_day,'close']);qcs=[]
    for expiry,g in f[f.kind.eq('IDO')].groupby('expiry'):
        dte=(pd.Timestamp(expiry)-pd.Timestamp(source_day)).days
        if not 2<=dte<=72:continue
        fut=f[f.kind.eq('IDF')&f.expiry.eq(expiry)&f.volume.gt(0)].sort_values('volume').tail(1)
        q,_,_=expiry_surface(g,spot,float(fut.close.iloc[0]) if len(fut) else np.nan,Method('TRADE'))
        qcs.append(q)
    surface=pd.DataFrame(qcs);surface.to_csv(OUT/'pipeline/current-option-surface.csv',index=False)
    g=surface[surface.iv_status.eq('accepted')].sort_values('dte');g=g[g.expiry.gt('2026-11-25')]
    target=calendar('2026-11-25')[4];dte=(pd.Timestamp(target)-pd.Timestamp(source_day)).days
    bracket,lo,hi,status=term_iv(g,dte)
    selected=g.iloc[int(np.argmin(abs(g.dte.to_numpy()-dte)))]
    iv=float(selected.atm_iv)
    assert np.isfinite(iv) and np.isfinite(bracket)
    alignment=pd.read_csv(V12/'horizon-alignment.csv',low_memory=False)
    replay=[]
    for h in HORIZONS:
        for row in alignment[alignment.horizon.eq(h)&alignment.version.eq('TRADE')&alignment.status.eq('ok')].iloc[::75].itertuples():
            eligible=table[table.day.eq(row.option_source_day)&table.method.eq('TRADE')&table.iv_status.eq('accepted')&table.expiry.gt(row.origin)].sort_values('dte')
            closest=eligible.iloc[int(np.argmin(abs(eligible.dte.to_numpy()-row.target_dte_at_source)))]
            reconstructed,*_=term_iv(eligible,row.target_dte_at_source)
            assert abs(float(closest.atm_iv)-row.iv_nearest)<2e-12
            assert abs(reconstructed-row.iv_bracket)<2e-12
            replay.append(dict(horizon=h,origin=row.origin,nearest_error=float(closest.atm_iv-row.iv_nearest),bracket_error=float(reconstructed-row.iv_bracket)))
    save('pipeline/current-option-replay.json',dict(checked_at_utc=now(),historical_checks=qc,source_day=source_day,reference_close_day='2026-11-25',
        hypothetical_issue='2026-11-26T09:10:00+05:30',target_session=target,target_dte_at_source=dte,iv_nearest=iv,selected_expiry=str(selected.expiry),iv_bracket=bracket,lower_expiry=lo,upper_expiry=hi,alignment_status=status,historical_alignment_checks=replay,
        source_file=str(path.relative_to(ROOT)),source_sha256=sha(path),
        policy='Exact inherited TRADE curve, lag ONE source session before reference-close day. Weekly iv_nearest is nearest expiry ATM; monthly iv_bracket interpolates total variance. Acquired source time is not backdated.',new_issues=0))
    return float(iv)

def main():
    data,_=frozen_raw()
    home=sorted((ROOT/'artifacts/nifty_forecast_v8').glob('*/run-*'))[-1]
    frozen=pd.read_csv(home/'native.csv',index_col=0)
    names=['nifty_spot','india_vix']+[k for k in data if any(c.startswith('i_'+k+'_rel') for c in frozen)]
    data={k:data[k].copy() for k in names}
    old=native_features(data,list(frozen),frozen.index[0])
    np.testing.assert_allclose(old.reindex(frozen.index),frozen,atol=2e-12,rtol=0,equal_nan=True)
    print('Exact native feature replay',len(frozen),'rows x',len(frozen.columns),'columns',flush=True)
    identities=read('requested-universe.json',V5)['identities']
    auth=credential()
    if not auth:raise RuntimeError('Read-only analytics credential unavailable')
    def fetch(name):
        local=OUT/f'pipeline/domestic-extensions/{name}.json'
        if local.exists():return name,json.loads(local.read_text())
        url='https://api.upstox.com/v3/historical-candle/'+quote(identities[name]['key'],safe='')+'/days/1/2026-11-25/2026-11-18'
        body,receipt=capture(url,'extension-'+name,{'Authorization':'Bearer '+auth,'Accept':'application/json'})
        doc=dict(name=name,receipt=receipt,candles=[] if body is None else body.get('data',{}).get('candles',[]))
        local.parent.mkdir(parents=True,exist_ok=True);local.write_text(json.dumps(doc),encoding='utf-8')
        time.sleep(.65)
        return name,doc
    with ThreadPoolExecutor(max_workers=2) as pool:received=list(pool.map(fetch,names))
    receipts=[]
    for name,doc in received:
        receipts.append(dict(name=name,**doc['receipt']))
        if not doc['candles']:continue
        f=pd.DataFrame(doc['candles'],columns=['ts','open','high','low','close','volume','oi'])
        f['day']=pd.to_datetime(f.ts,utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%Y-%m-%d')
        f=f[f.day.gt(FREEZE)&f.day.le('2026-11-25')].set_index('day').sort_index()
        vals=f[['open','high','low','close']].to_numpy(float)
        assert np.isfinite(vals).all() and (vals>0).all()
        assert (vals[:,1]>=vals.max(axis=1)).all() and (vals[:,2]<=vals.min(axis=1)).all()
        # Frozen prefix wins over any newly acquired revision.
        data[name]=pd.concat([data[name].loc[:FREEZE],f]).sort_index()
    features=native_features(data,list(frozen),frozen.index[0])
    features.to_csv(OUT/'pipeline/current-native-features.csv')
    data['nifty_spot'].to_csv(OUT/'pipeline/cash-with-separated-extensions.csv')
    expected=['2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-25']
    complete=all(set(expected)<=set(x.index) for x in data.values())
    states=[];laws=[];index=[];checks=[]
    with np.load(V13/'prior-endpoint-quantiles.npz') as z:
        prior={(int(h),n,d):(v,m,s) for (h,n,d),v,m,s in zip(z['keys'],z['values'],z['means'],z['sd'])}
    # The exact V14 weekly parent needs the five-session phase model. Monthly
    # V14 uses NEUTRAL, not the 21-session phase model (no November fit exists).
    for h in [5]:
        path=V12/f'models/phase/{h}-later-2026-11-native-all-recent.joblib'
        cache=joblib.load(path)
        labels=matrix(f'labels-{h}.csv')
        replay=phase_laws(cache,features.loc[cache['query']],labels)
        for day,law in zip(cache['query'],replay):
            values,m,s=grid(law)
            a,mu,sd=prior[h,'PH_NATIVE_PHASE_MIXTURE',day]
            np.testing.assert_allclose(values,a,atol=2e-12,rtol=0)
            assert abs(m-mu)<2e-12 and abs(s-sd)<2e-12
            checks.append(dict(horizon=h,origin=day,grid_max_difference=float(abs(values-a).max()),mean_difference=m-mu,sd_difference=s-sd))
        assert labels.loc[cache['training'],'endpoint'].max()<'2026-10-31'
        if complete:
            current=phase_laws(cache,features.loc[['2026-11-25']],labels)[0]
            index.append(dict(horizon=h,model='PH_NATIVE_PHASE_MIXTURE',origin='2026-11-25',law=len(laws),p=current.positive()))
            laws.append(current)
        states.append(dict(horizon=h,source=str(path.relative_to(ROOT)),sha256=sha(path),training=cache['training'],
            validation=cache['validation'],pool=cache['pool'],policy='Hold November outer/inner fit and residual pool fixed within fold; evaluate genuinely new completed-close feature row.',
            forecast_source_day='2026-11-25',would_issue='2026-11-26T09:10:00+05:30'))
    store('pipeline/current-phase-laws.npz',laws)
    write('pipeline/current-phase-index.csv',pd.DataFrame(index))
    save('pipeline/current-domestic-replay.json',dict(checked_at_utc=now(),classification='late current-data dry-run; never a historical issue',
        frozen_native_rows=len(frozen),native_features=len(frozen.columns),native_replay_tolerance=2e-12,
        complete_extensions=complete,needed=names,receipts=receipts,phase_replay_checks=checks,states=states,
        current_phase_laws=len(laws),new_issues=0,unresolved='Group-balanced multi-expert and monthly downstream feature/overlay dependencies require separate exact reconstruction.'))
    prior=OUT/'pipeline/current-v14-weekly-dry-run.json'
    failed=OUT/'pipeline/superseded-weekly-bracket-iv-dry-run.json'
    if prior.exists() and not failed.exists():
        save('pipeline/superseded-weekly-bracket-iv-dry-run.json',dict(classification='Superseded engineering dry-run: bracket IV was supplied where the frozen weekly formula requires nearest-expiry ATM IV; no forecast was issued.',original=json.loads(prior.read_text())))
    neutral_replay_and_current()
    iv=option_surface_replay_and_current(data['nifty_spot'])
    a,m,s=grid(laws[0])
    weekly,note=native_v14(5,a,m,s,iv,0.)
    store('pipeline/current-v14-weekly-law.npz',[weekly])
    save('pipeline/current-v14-weekly-dry-run.json',dict(classification='late current-data dry-run; never issued',generated_at_utc=now(),source_close='2026-11-25',
        native_identifier='V14/sign_shrinkage',p=weekly.positive(),mean=weekly.moments()[0],variance=weekly.moments()[1],
        notes=note,dependency_chain=['57 exact native features','November fixed phase mixture','exact step512 grid and moments','official lagged TRADE IV','exact replayed V14 formula'],
        remaining='New V18+ overlays and monthly domestic inputs have separate gates; this verified weekly core does not certify them.',new_issues=0))
    print('Current phase dry-run',len(laws),'laws; full dated sources retained; issued zero.',flush=True)

if __name__=='__main__':main()
