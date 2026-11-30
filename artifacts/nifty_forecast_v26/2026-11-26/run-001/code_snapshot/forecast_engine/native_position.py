"""Current participant state and exact monthly correction chain refits."""
import io,time
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from zipfile import ZipFile
from .native_core import *
from research.nifty_forecast_v19.database import participant_file,PARTICIPANTS,INSTRUMENTS
from research.nifty_forecast_v19.features import prior_z,innovations,POSITION,INNOV
from research.nifty_forecast_v16.model import fit
from research.nifty_forecast_v20.modeling import fit_slope

V19=root_for(19);V20=root_for(20);V21=root_for(21)

def participant_features(table,days):
    totals={k:table[table.kind.eq(k)].set_index(['day','instrument','participant']).sort_index() for k in ['open_interest','traded_volume']}
    out={}
    for instrument in table.instrument.unique():
        a=totals['open_interest'].xs(instrument,level='instrument');gross=a.gross_share.unstack('participant').reindex(days);net=a.net_market_share.unstack('participant').reindex(days)
        out[instrument+'_detail_hhi']=gross.pow(2).sum(axis=1,min_count=4);out[instrument+'_detail_hhi_z']=prior_z(out[instrument+'_detail_hhi']);out[instrument+'_disagree']=net.std(axis=1,ddof=0,skipna=False)
        for group in ['FII','DII','Pro','Client']:
            key=group+'_'+instrument;n=net[group]
            out[key+'_level']=n;out[key+'_own_ratio']=a.xs(group,level='participant').net_over_gross.reindex(days);out[key+'_gross_share']=gross[group]
            for lag in [1,5,21]:out[key+'_d'+str(lag)]=n.diff(lag)
            out[key+'_accel']=n.diff().diff();out[key+'_persist']=np.sign(n.diff()).rolling(5,min_periods=4).mean()
    vol=totals['traded_volume'].xs('index_futures',level='instrument')
    out['fii_gross_volume_share']=vol.xs('FII',level='participant').gross_share.reindex(days)
    out['participant_volume_z']=prior_z(vol.gross_contracts.groupby(level='day').sum().reindex(days).pipe(np.log1p))
    return pd.DataFrame(out,index=days)

def acquire_participants(ctx):
    tasks=[(day,kind,label) for day in ctx.new_sessions for kind,label in [('oi','open_interest'),('vol','traded_volume')]]
    def one(task):
        day,kind,label=task;path=OUT/f'pipeline/sources/participants/{day}-{kind}.csv'
        raw,receipt=get_bytes(f'https://nsearchives.nseindia.com/content/nsccl/fao_participant_{kind}_{pd.Timestamp(day):%d%m%Y}.csv',path)
        time.sleep(.45)
        if raw is None:raise PipelineFailure('BLOCKED BY DATA','Missing participant '+kind+' report '+day)
        a,header=participant_file(path,day);rows=[]
        for group in PARTICIPANTS:
            for instr,(long,short) in INSTRUMENTS.items():
                l=int(a.at[group,long]);s=int(a.at[group,short]);g=l+s;u=int(a.loc[list(PARTICIPANTS),[long,short]].to_numpy().sum())
                imbalance=int(a.loc[list(PARTICIPANTS),long].sum()-a.loc[list(PARTICIPANTS),short].sum())
                rows.append(dict(day=day,kind=label,participant=group,instrument=instr,gross_share=g/u if u else np.nan,net_market_share=(l-s)/u if u and abs(imbalance)/u<=.001 else np.nan,net_over_gross=(l-s)/g if g else np.nan,gross_contracts=g))
        return pd.DataFrame(rows),receipt|dict(kind=label,observation_day=day,header=header)
    with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(one,tasks))
    return pd.concat([f for f,r in result],ignore_index=True),[r for f,r in result]

def full_futures(ctx):
    frames=[];receipts=[]
    for day in ctx.new_sessions:
        path=OUT/f'pipeline/sources/fo/{day}.zip'
        payload,rec=get_bytes(f'https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{day.replace("-","")}_F_0000.csv.zip',path)
        receipts.append(rec)
        if payload is None:raise PipelineFailure('BLOCKED BY DATA','Full futures archive unavailable '+day)
        with ZipFile(io.BytesIO(payload)) as z:
            with z.open(z.namelist()[0]) as stream:f=pd.read_csv(stream,low_memory=False)
        f=f[f.TckrSymb.eq('NIFTY')&f.FinInstrmTp.eq('IDF')].copy()
        rename={'TradDt':'day','FininstrmActlXpryDt':'expiry','FinInstrmId':'id','ClsPric':'close','OpnIntrst':'oi','ChngInOpnIntrst':'oi_change','TtlTradgVol':'volume','NewBrdLotQty':'lot'}
        f=f.rename(columns=rename)[list(rename.values())]
        for k in ['day','expiry']:f[k]=pd.to_datetime(f[k],format='mixed').dt.strftime('%Y-%m-%d')
        if not f.day.eq(day).all() or f.id.duplicated().any():raise PipelineFailure('BLOCKED BY DATA','Futures identity/date failure')
        frames.append(f)
    return pd.concat(frames,ignore_index=True),receipts

def build_current(ctx,data):
    old=pd.read_csv(V19/'positioning-daily-features.csv.gz').set_index('day')
    prior=pd.read_csv(V19/'participants.csv.gz');fresh,receipts=acquire_participants(ctx)
    table=pd.concat([prior,fresh],ignore_index=True);days=old.index.append(pd.Index(ctx.new_sessions))
    observed=participant_features(table,days)
    np.testing.assert_allclose(observed.loc[old.index],old[observed.columns],atol=2e-12,rtol=0,equal_nan=True)
    future,rec=full_futures(ctx);receipts+=rec;official=data['official'];new=observed.loc[ctx.new_sessions].copy()
    sums=[]
    for day,g0 in future.groupby('day'):
        valid=g0.oi.mod(g0.lot).eq(0)&g0.oi_change.mod(g0.lot).eq(0)&g0.lot.gt(0)
        total=float((g0.oi/g0.lot).sum()) if valid.all() else np.nan
        g=g0[g0.expiry.gt(day)&g0.volume.gt(0)&g0.close.gt(0)].sort_values('expiry').drop_duplicates('expiry')
        if len(g)<2:raise PipelineFailure('BLOCKED BY DATA','Two active dated futures contracts required')
        a,b=g.iloc[0],g.iloc[1]
        new.at[day,'front_expiry']=a.expiry;new.at[day,'front_basis']=np.log(a.close/official.at[day,'nifty50']);new.at[day,'curve_30d']=np.log(b.close/a.close)*30/max(5,(pd.Timestamp(b.expiry)-pd.Timestamp(a.expiry)).days)
        new.at[day,'ordinary_oi']=total;new.at[day,'days_to_expiry']=(pd.Timestamp(a.expiry)-pd.Timestamp(day)).days
        state=align_one(day,5,official,data['surface'],ctx);new.at[day,'state_iv']=state['atm'];new.at[day,'state_skew']=state['iv_skew']
        sums.append(dict(day=day,contracts=len(g0),all_lot_units_reconcile=bool(valid.all()),ordinary_oi=total))
    combined=pd.concat([old,new]);oi=combined.ordinary_oi.where(combined.ordinary_oi.gt(0))
    combined['ordinary_oi_change']=np.log(oi).diff()
    log=np.log(official.nifty50);combined['cash_ret']=log.diff();combined['cash_momentum']=log.diff(5);combined['cash_breadth_change']=np.log(official.nifty500equalweight/official.nifty50).diff(5);combined['normalized_cash_vol']=combined.cash_ret.rolling(10,min_periods=8).std()
    combined['failed_breadth_crowding']=combined.index_futures_detail_hhi_z*combined.cash_breadth_change;combined['derivative_reduction_proxy']=combined.ordinary_oi_change.clip(upper=0)*combined.index_futures_detail_hhi_z
    calc,fits=innovations(combined)
    np.testing.assert_allclose(calc.loc[old.index],old[list(INNOV)],atol=2e-11,rtol=0,equal_nan=True)
    combined[list(INNOV)]=calc
    return combined,dict(participant_prefix_rows=len(old),participant_columns=len(observed.columns),innovation_prefix_replays=len(old)*5,source_receipts=receipts,futures_units=sums,innovation_fits=fits)

def asof_states(daily,decision_days):
    dates=daily.index.to_numpy();source=[]
    for day in decision_days:
        i=int(np.searchsorted(dates,day,side='left'))-1
        if i<0:raise PipelineFailure('BLOCKED BY DATA','No prior participant observation')
        source.append(dates[i])
    return daily.reindex(source).set_axis(pd.Index(decision_days)),source

def read_book(root,cases,book,model,h):
    f=pd.read_csv(root/cases);f=f[f.model.eq(model)&f.horizon.eq(h)].sort_values('day')
    if 'cutoff' in f and f.cutoff.nunique()>1:f=f[f.cutoff.eq('native_0910')]
    with np.load(root/book) as z:a,w,o=z['atoms'],z['weights'],z['offsets']
    laws={r.day:Law(a[o[int(r.law)]:o[int(r.law)+1]],w[o[int(r.law)]:o[int(r.law)+1]]) for r in f.itertuples(index=False)}
    return f,laws

def replay():
    """Refit every monthly V19/V20/V21 law; do not merely reapply a saved shift."""
    source=pd.read_csv(V20/'asof-features.csv.gz');f=source[source.cutoff.eq('preauction_0855')].set_index('day').sort_index()
    targets=pd.read_csv(V20/'multi-horizon-targets.csv').set_index('day').reindex(f.index)
    r=targets.return_0_21.to_numpy();end=targets.end_0_21.fillna('9999-12-31').to_numpy();days=f.index.to_numpy();ids=np.flatnonzero(targets.cohort_21.notna())
    native=pd.read_csv(V19/'v18-native-exact-replay.csv');native=native[native.horizon.eq(21)&native.model.eq('V14_exact')].set_index('day')
    basebook=np.load(V19/'v18-native-replayed-laws.npz');a,w,o=basebook['atoms'],basebook['weights'],basebook['offsets']
    err=np.full(len(f),np.nan);parents={}
    for i in ids:
        k=int(native.loc[days[i],'law_index']);parents[days[i]]=Law(a[o[k]:o[k+1]],w[o[k]:o[k+1]]);err[i]=r[i]-np.log1p(native.at[days[i],'mean'])
    fields=POSITION+INNOV;z=f[list(fields)].to_numpy(float)
    cal=pd.read_csv(V11/'official-index-closes.csv',index_col=0).index
    smooth=f[list(fields)].reindex(cal).rolling(5,min_periods=3).mean().reindex(f.index).to_numpy(float)
    references={};books={}
    for model in ['v19_position_native','smooth5']:
        refs,book=read_book(V20,'native-mechanism-cases.csv.gz','native-mechanism-laws.npz',model,21);references[model]=refs.set_index('day');books[model]=book
    refs21,book21=read_book(V21,'index-forecast-cases.csv.gz','index-forecast-laws.npz','anchor_aggregate_position',21);refs21=refs21.set_index('day')
    states=pd.read_csv(V21/'market-state-features.csv').set_index('day');mv=states.reindex(refs21.index)[['position_level','position_change21','position_concentration']].to_numpy(float)
    smoothref=references['smooth5'].reindex(refs21.index);errors=(smoothref.actual-smoothref['mean']).to_numpy();ends=smoothref.target_end.to_numpy();dates=smoothref.index.to_numpy()
    rows=[];fits=[];alllaws=[]
    for i in ids:
        day=days[i];past=np.flatnonzero((np.arange(len(f))<i)&(end<day)&np.isfinite(err))[-140:]
        parent=parents[day]
        for model,design in [('v19_position_native',z),('smooth5',smooth)]:
            tr=past[np.isfinite(design[past]).any(axis=1)]
            if model=='v19_position_native':tr=tr[f.innovation_5.to_numpy()[tr]==f.innovation_5.to_numpy()[tr]] if np.isfinite(f.innovation_5.iloc[i]) else tr[:0]
            fitted=fit(design[tr],err[tr],175) if len(tr)>=38 and np.isfinite(design[i]).any() else None
            shift=float(np.clip(.58*fitted.values(design[i]),-.012,.012)) if fitted is not None else 0.
            law=Law.build(np.expm1(np.log1p(parent.atoms)+shift),parent.weights)
            original=books[model][day];np.testing.assert_allclose(law.atoms,original.atoms,atol=3e-12,rtol=0);np.testing.assert_allclose(law.weights,original.weights,atol=2e-12,rtol=0)
            rows.append(dict(day=day,horizon=21,model=model,max_atom_error=float(abs(law.atoms-original.atoms).max()),law=len(alllaws),n=len(tr),last_mature=str(max(end[tr])) if len(tr) else None));alllaws.append(law)
            if fitted is not None:fits.append(dict(day=day,model=model,training=days[tr].tolist(),**fitted.receipt(list(fields))))
    for i,day in enumerate(dates):
        tr=np.flatnonzero((np.arange(len(dates))<i)&(ends<day))[-140:]
        model=fit(mv[tr],errors[tr],150) if len(tr)>=45 else None
        shift=float(np.clip(.55*(model.values(mv[i])-model.coefficient[0]),-.012,.012)) if model is not None else 0.
        base=books['smooth5'][day];law=Law.build(np.clip(base.atoms+shift,-.88,1.9),base.weights);old=book21[day]
        np.testing.assert_allclose(law.atoms,old.atoms,atol=3e-12,rtol=0);np.testing.assert_allclose(law.weights,old.weights,atol=2e-12,rtol=0)
        rows.append(dict(day=day,horizon=21,model='anchor_aggregate_position',max_atom_error=float(abs(law.atoms-old.atoms).max()),law=len(alllaws),n=len(tr),last_mature=str(max(ends[tr])) if len(tr) else None));alllaws.append(law)
        if model is not None:fits.append(dict(day=day,model='anchor_aggregate_position',training=dates[tr].tolist(),**model.receipt(['position_level','position_change21','position_concentration'])))
    home=OUT/'pipeline/monthly';home.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(home/'historical-refit-replay.csv',index=False);exact_law_store(home/'historical-refit-laws.npz',alllaws);emit(home/'historical-fitted-states.json',fits)
    receipt=dict(verified_at_utc=now(),state='VERIFIED',law_refits=len(rows),maximum_atom_error=max(r['max_atom_error'] for r in rows),models=3,classification='exact historical refit and complete-law replay; not genuine issuance')
    emit(home/'historical-replay.json',receipt);print('Replayed monthly correction laws',len(rows),flush=True)
    return receipt

def current_chain(ctx,data,daily):
    """Reconstruct missing matured forecast-error states before current refit.

    Original evaluation tables ended at the freeze. Newly matured unscored
    origins are replayed at their own old information cut, never fitted with
    their subsequently realized labels. They are not genuine historical issues.
    """
    raw=pd.read_csv(V20/'asof-features.csv.gz');f=raw[raw.cutoff.eq('preauction_0855')].set_index('day').sort_index()
    fields=list(POSITION+INNOV);new_days=[d for d in sessions(ctx.day) if FREEZE<d<=ctx.day]
    current,source=asof_states(daily,new_days)
    f=f.reindex(f.index.union(pd.Index(new_days))).sort_index()
    for name in fields:f.loc[new_days,name]=current[name].to_numpy()
    f=f.sort_index();calendar=pd.Index([d for d in sessions(ctx.day) if d<=ctx.day])
    design=f[fields].to_numpy(float);smooth=f[fields].reindex(calendar).rolling(5,min_periods=3).mean().reindex(f.index).to_numpy(float)
    basecases,basebook=read_book(V20,'native-mechanism-cases.csv.gz','native-mechanism-laws.npz','exact_v14',21)
    smoothcases,smoothbook=read_book(V20,'native-mechanism-cases.csv.gz','native-mechanism-laws.npz','smooth5',21)
    poscases,posbook=read_book(V21,'index-forecast-cases.csv.gz','index-forecast-laws.npz','anchor_aggregate_position',21)
    history=basecases.set_index('day')[['actual','target_end','origin','mean']].copy()
    cash=data['official'].nifty50
    extra=[];cal=sessions(ctx.day);dates=list(history.index)
    for day in f.index[f.index>history.index.max()]:
        if day>=ctx.day:continue
        i=cal.index(day)
        if i+20>=len(cal):continue
        end=cal[i+20]
        if end>=ctx.day or end not in cash.index:continue
        reference=cal[i-1]
        # All newly matured monthly forecast origins currently precede freeze;
        # if that changes, source refresh must support the entire old cutoff.
        if reference>FREEZE:raise PipelineFailure('BLOCKED BY REPLAY','Historical post-freeze parent for matured training label must be prepared at its own dated cutoff')
        parent,note=frozen_v14(reference,21)
        actual=float(cash.at[end]/cash.at[reference]-1)
        history.loc[day]=[actual,end,reference,parent.moments()[0]];basebook[day]=parent
        prior=history.index[(history.index<day)&history.target_end.lt(day)][-140:]
        error=np.log1p(history.loc[prior,'actual'].to_numpy())-np.log1p(history.loc[prior,'mean'].to_numpy())
        irow=f.index.get_loc(day);tr=f.index.get_indexer(prior)
        model=fit(smooth[tr],error,175) if len(tr)>=38 else None
        move=float(np.clip(.58*model.values(smooth[irow]),-.012,.012)) if model is not None else 0.
        smoothbook[day]=Law.build(np.expm1(np.log1p(parent.atoms)+move),parent.weights)
        extra.append(dict(day=day,reference_session=reference,target_end=end,actual=actual,v14_mean=parent.moments()[0],smooth5_mean=smoothbook[day].moments()[0],
            training_origins=prior.tolist(),last_training_end=history.loc[prior,'target_end'].max(),classification='causal historical reconstruction for matured error state; never genuine issuance',v14_state=note))
    history=history.sort_index();prior=history.index[history.target_end.lt(ctx.day)][-140:]
    tr=f.index.get_indexer(prior);irow=f.index.get_loc(ctx.day)
    errors=np.log1p(history.loc[prior,'actual'].to_numpy())-np.log1p(history.loc[prior,'mean'].to_numpy())
    parent=data['laws'][21];laws={};fits=[]
    for name,values in [('v19_position_native',design),('smooth5',smooth)]:
        fit_rows=np.isfinite(values[tr]).any(axis=1)
        if name=='v19_position_native':fit_rows&=np.isfinite(f.innovation_5.loc[prior].to_numpy())
        selected=tr[fit_rows]
        if len(selected)<38 or not np.isfinite(values[irow]).any():raise PipelineFailure('BLOCKED BY DATA','Current monthly positioning design unavailable')
        model=fit(values[selected],errors[fit_rows],175);move=float(np.clip(.58*model.values(values[irow]),-.012,.012))
        laws[name]=Law.build(np.expm1(np.log1p(parent.atoms)+move),parent.weights)
        fits.append(dict(model=name,training_origins=f.index[selected].tolist(),shift=move,last_mature=history.loc[f.index[selected],'target_end'].max(),**model.receipt(fields)))
    # V21 aggregate-position head has exactly three inputs. No constituent
    # simulation is needed to reproduce this algebraic branch.
    state_fields=['FII_index_futures_level','FII_index_futures_d21','index_futures_detail_hhi_z']
    positions=f.loc[prior,state_fields].to_numpy(float);query=f.loc[ctx.day,state_fields].to_numpy(float)
    y=history.loc[prior,'actual'].to_numpy()-np.array([smoothbook[d].moments()[0] for d in prior])
    model=fit(positions,y,150);move=float(np.clip(.55*(model.values(query)-model.coefficient[0]),-.012,.012))
    laws['anchor_aggregate_position']=Law.build(np.clip(laws['smooth5'].atoms+move,-.88,1.9),laws['smooth5'].weights)
    fits.append(dict(model='anchor_aggregate_position',training_origins=prior.tolist(),shift=move,last_mature=history.loc[prior,'target_end'].max(),**model.receipt(state_fields)))
    return laws,dict(fits=fits,newly_matured_parent_reconstructions=extra,training_policy='Append newly matured causally replayed forecast-error states to the original archive; no retrospective source receipt is treated as a genuine issue.',source_day=source[-1],source_release=ctx.day+'T08:15:00+05:30'),f

@lru_cache(maxsize=2)
def domestic_source(h):
    features=pd.read_csv(V22/'international-feature-panel.csv.gz');target=pd.read_csv(V22/'international-target-panel.csv.gz')
    t=features[features.code.eq('india')].merge(target[target.code.eq('india')&target.horizon.eq(h)][['row','target_day','mature_ns']],on='row',how='left').sort_values('day')
    with np.load(V22/'local-observed-paths.npz') as z:paths=z[f'path_{h}'][t.row.to_numpy()].astype(float)
    return t,paths

def domestic_analogue(day,h,current_sigma=None,data=None):
    """Exact V22 domestic-history donor selection, including mapped log paths."""
    from research.nifty_forecast_v22.analogues import matches,member_weights
    t,paths=domestic_source(h)
    if data is not None:
        t=t.copy();paths=paths.copy()
        book=pd.read_csv(V22/'international-daily-book.csv.gz');book=book[book.code.eq('india')].set_index('day')[['open','high','low','close']]
        extended=pd.concat([book,data['cash'].loc[data['cash'].index>FREEZE,['open','high','low','close']]])
        # Existing stored paths are the canonical float32 geometry. Verify that
        # the extended construction shares its frozen daily OHLC before adding
        # only the newly matured windows.
        r=np.log(extended.close).diff();sigma=np.sqrt(r.shift().pow(2).rolling(21,min_periods=16).mean()).clip(.002,.13)
        common=t.day[t.raw_daily_sigma.notna()]
        np.testing.assert_allclose(sigma.reindex(common),t.set_index('day').raw_daily_sigma.reindex(common),atol=2e-12,rtol=0)
        original_days=set(t.day)
        additions=[];newpaths=[]
        for j,date in enumerate(extended.index):
            if date in original_days or j==0 or j+h>len(extended):continue
            end=extended.index[j+h-1]
            p=np.log(extended.iloc[j:j+h].to_numpy(float)/extended.close.iloc[j-1]).astype(np.float32).astype(float)
            additions.append(dict(day=date,raw_daily_sigma=float(sigma.at[date]),target_day=end,
                issue_ns=pd.Timestamp(date+'T08:55:00+05:30').tz_convert('UTC').value,mature_ns=pd.Timestamp(end+'T16:30:00+05:30').tz_convert('UTC').value,row=-1))
            newpaths.append(p)
        # Frozen feature table already has origins with missing future paths.
        # Fill those path slots only when all h newly completed bars exist.
        for i,row in enumerate(t.itertuples(index=False)):
            if np.isfinite(paths[i]).all():continue
            j=extended.index.get_loc(row.day)
            if j==0 or j+h>len(extended):continue
            end=extended.index[j+h-1]
            paths[i]=np.log(extended.iloc[j:j+h].to_numpy(float)/extended.close.iloc[j-1]).astype(np.float32).astype(float)
            t.iloc[i,t.columns.get_loc('target_day')]=end;t.iloc[i,t.columns.get_loc('mature_ns')]=pd.Timestamp(end+'T16:30:00+05:30').tz_convert('UTC').value
        if additions:
            t=pd.concat([t,pd.DataFrame(additions)],ignore_index=True);paths=np.concatenate([paths,np.asarray(newpaths)])
        current_sigma=float(np.sqrt(r.loc[:data['cash'].index[-1]].tail(21).pow(2).mean()).clip(.002,.13))
    if current_sigma is None:
        current_sigma=float(t.loc[t.day.eq(day),'raw_daily_sigma'].iloc[0])
    cut=pd.Timestamp(day+'T08:55:00+05:30').tz_convert('UTC').value;issue=t.issue_ns.to_numpy(np.int64)
    known=pd.to_numeric(t.mature_ns,errors='coerce').fillna(np.iinfo('int64').max).to_numpy(np.int64)
    sig=t.raw_daily_sigma.to_numpy(float)
    good=np.isfinite(paths).all(axis=(1,2))&np.isfinite(sig)
    use=np.flatnonzero(good&(known<cut)&(issue<cut)&(issue>=cut-330*86400000000000))
    week=pd.to_datetime(t.day).dt.to_period('W-SUN').astype(str).to_numpy();code=np.full(len(t),'india');region=np.full(len(t),'South Asia')
    chosen=matches(np.arange(len(use))[::-1],use,code,region,week,max_per_week=2,max_per_region=48,n=48)
    distance=np.zeros(len(t));weights=member_weights(chosen,distance,week,False)
    terminal=np.expm1(paths[chosen,-1,3]*(current_sigma/sig[chosen]))
    # V22 compare() serializes members, normalizes weights, and V23 canonical
    # bank/piece applies its normalization. Preserve those exact handoffs.
    weights=weights/weights.sum();law=Law.build(terminal,weights)
    return law,dict(day=day,horizon=h,current_sigma=current_sigma,donor_days=t.day.iloc[chosen].tolist(),donor_maturities=known[chosen].tolist(),weights=weights.tolist(),latest_mature_ns=int(known[chosen].max()),snapshot_ns=int(cut),algorithm='V22 domestic_history:330-day eligible window,most recent48 capped market-week episodes,volatility-scaled float32 log-OHLC geometry')

def replay_shape():
    from research.nifty_forecast_v23.laws import logshape
    cases,parents=read_book(V22,'protected-india-return-cases.csv.gz','protected-india-return-laws.npz','anchor_aggregate_position',21)
    source=pd.read_csv(V24/'probability-cases.csv.gz');source=source[source.horizon.eq(21)&source.model.eq('v23_shape')].set_index('day')
    with np.load(V24/'probability-laws.npz') as z:a,w,o=z['atoms'],z['weights'],z['offsets']
    rows=[];sign_checks=[]
    signs=read_book(V24,'benchmark-cases.csv.gz','benchmark-laws.npz','V23/parent_with_domestic_sign_mass',21)[1]
    for day,parent in parents.items():
        donor,note=domestic_analogue(day,21);pm,ps,_=logshape(parent);dm,ds,_=logshape(donor)
        law=donor.transform(location=pm,scale=ps/max(ds,.001));k=int(source.at[day,'law']);original=Law(a[o[k]:o[k+1]],w[o[k]:o[k+1]])
        np.testing.assert_allclose(law.atoms,original.atoms,atol=3e-12,rtol=0);np.testing.assert_allclose(law.weights,original.weights,atol=2e-12,rtol=0)
        rows.append(dict(day=day,max_atom_error=float(abs(law.atoms-original.atoms).max()),n_donors=len(donor.atoms)))
        sign=parent.reweight_sign(law.positive());np.testing.assert_allclose(sign.atoms,signs[day].atoms,atol=3e-12,rtol=0);np.testing.assert_allclose(sign.weights,signs[day].weights,atol=2e-12,rtol=0)
        sign_checks.append(dict(day=day,max_weight_error=float(abs(sign.weights-signs[day].weights).max())))
    emit(OUT/'pipeline/monthly/shape-replay.json',dict(verified_at_utc=now(),state='VERIFIED',cases=len(rows),sign_reweight_replays=len(sign_checks),maximum_atom_error=max(r['max_atom_error'] for r in rows),maximum_sign_weight_error=max(r['max_weight_error'] for r in sign_checks),rows=rows,sign_checks=sign_checks))
    print('Replayed V23 monthly donor construction',len(rows),flush=True)

def replay_tail():
    from research.nifty_forecast_v22.analogues import weighted_quantile
    from research.nifty_forecast_v20.modeling import blend_laws
    atlas=pd.read_csv(V22/'analogue-law-atlas.csv');atlas=atlas[atlas.horizon.eq(21)&atlas.model.eq('foreign_nearest')].set_index('day')
    # The members CSV retains round-trip decimal floats. Pandas' default fast
    # parser changes their sum by2e-15 and moves exact10/90% CDF boundaries on
    # two dates. Parse round-trip values to recover the archived binary law.
    members=pd.read_csv(V22/'analogue-law-members.csv.gz',float_precision='round_trip');members={k:g for k,g in members.groupby('law')}
    cases=pd.read_csv(OUT/'pipeline/monthly/historical-refit-replay.csv');cases=cases[cases.model.eq('anchor_aggregate_position')]
    with np.load(OUT/'pipeline/monthly/historical-refit-laws.npz') as z:a,w,o=z['atoms'],z['weights'],z['offsets']
    originals=read_book(V22,'india-forecast-cases.csv.gz','india-forecast-laws.npz','parent_mixture_foreign_tail',21)[1]
    rows=[]
    for row in cases.itertuples(index=False):
        i=int(row.law);parent=Law(a[o[i]:o[i+1]],w[o[i]:o[i+1]])
        g=members[int(atlas.at[row.day,'law'])];log=np.log1p(g.mapped_terminal.to_numpy());weights=g.weight.to_numpy();lo,hi=weighted_quantile(log,weights,[.1,.9]);use=(log<=lo)|(log>=hi)
        log,weights=log[use],weights[use];weights=weights/weights.sum();tails=np.expm1(log-weights@log+parent.weights@np.log1p(parent.atoms))
        points,mass=blend_laws(parent.atoms,parent.weights,tails,weights,.12);law=Law.build(points,mass);rawold=originals[row.day];old=Law.build(rawold.atoms,rawold.weights)
        equal_shape=len(law.atoms)==len(old.atoms)
        error=float(abs(law.atoms-old.atoms).max()) if equal_shape else None
        weight_error=float(abs(law.weights-old.weights).max()) if equal_shape else None
        passed=bool(equal_shape and error<3e-12 and weight_error<2e-12)
        rows.append(dict(day=row.day,passed=passed,generated_support=len(law.atoms),original_support=len(old.atoms),max_atom_error=error,max_weight_error=weight_error))
    failures=[r for r in rows if not r['passed']]
    prior=OUT/'pipeline/monthly/foreign-tail-replay.json';superseded=OUT/'pipeline/monthly/foreign-tail-fast-parser-failure.json'
    if prior.exists() and not superseded.exists() and json.loads(prior.read_text()).get('failures',0):superseded.write_bytes(prior.read_bytes())
    emit(OUT/'pipeline/monthly/foreign-tail-replay.json',dict(verified_at_utc=now(),cases=len(rows),passed=len(rows)-len(failures),failures=len(failures),
        state='BLOCKED BY REPLAY' if failures else 'VERIFIED',current_state='VERIFIED2026-11-26current48donors and12percenttailhandoff' if (OUT/'pipeline/preparations/2026-11-26/foreign-tail/receipt.json').exists() else 'BLOCKED BY DATA: current verified foreign-nearest state and transfer inputs are not reconstructed',
        reason='Raw member-table tail selection/normalization has not reproduced every original tail support; preserve original arrays and do not substitute a reconstruction under the originalID.' if failures else 'Historical laws reproduced using lossless round-trip decimal parsing; original fast-parser failure retained separately',rows=rows))
    print('V22 foreign-tail replay passed',len(rows)-len(failures),'/',len(rows),'current state gated',flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['replay','current','shape-replay','tail-replay']);parser.add_argument('--decision-date',default='2026-11-26');args=parser.parse_args()
    if args.mode=='replay':replay();return
    if args.mode=='shape-replay':replay_shape();return
    if args.mode=='tail-replay':replay_tail();return
    ctx=Decision.make(args.decision_date);data=prepare(ctx);daily,receipt=build_current(ctx,data)
    home=OUT/f'pipeline/preparations/{ctx.day}/position';home.mkdir(parents=True,exist_ok=True);daily.to_csv(home/'daily-features.csv');emit(home/'input-replay.json',receipt)
    laws,fitnotes,_=current_chain(ctx,data,daily)
    donor,recipe=domestic_analogue(ctx.day,21,data=data)
    from research.nifty_forecast_v23.laws import logshape
    parent=laws['anchor_aggregate_position'];pm,ps,_=logshape(parent);dm,ds,_=logshape(donor)
    laws['v23_domestic_shape']=donor.transform(location=pm,scale=ps/max(ds,.001));laws['v23_sign_reweighted']=parent.reweight_sign(laws['v23_domestic_shape'].positive())
    exact_law_store(home/'corrected-laws.npz',list(laws.values()))
    emit(home/'correction-states.json',fitnotes);emit(home/'domestic-shape-donors.json',recipe)
    emit(home/'law-index.json',dict(generated_at_utc=now(),decision=ctx.__dict__,classification='late current-data dry-run; no genuine issue',laws=[dict(model=k,law=i,p=v.positive(),mean=v.moments()[0],variance=v.moments()[1]) for i,(k,v) in enumerate(laws.items())],new_issues=0))
    print('Prepared current participant/innovation state',ctx.completed_session,flush=True)

if __name__=='__main__':main()
