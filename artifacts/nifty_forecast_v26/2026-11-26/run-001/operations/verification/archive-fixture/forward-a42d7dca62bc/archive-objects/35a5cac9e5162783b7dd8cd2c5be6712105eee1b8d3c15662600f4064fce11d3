"""Dated original V22 foreign-nearest tail source repair, no frozen donors."""
from concurrent.futures import ThreadPoolExecutor
from types import FunctionType
from .common import *
from .native_weekly import HOME
from .native_core import emit,exact_law_store
from research.nifty_forecast_v22 import sources,panel,analogues
from research.nifty_forecast_v22.learning import target_block
from research.nifty_forecast_v23.laws import Law

def build(ctx,data,h=21):
    home=HOME/'foreign'/ctx.day;home.mkdir(parents=True,exist_ok=True)
    v22=root_for(22);audit=pd.read_csv(v22/'market-universe-audit.csv');primary=audit[audit.primary_eligible].code.tolist()
    yahoo=FunctionType(sources.yahoo.__code__,sources.yahoo.__globals__|dict(OUT=home))
    required=[sources.BY_CODE[k] for k in primary if k!='india']+[sources.BY_CODE['vix']]
    first=(pd.Timestamp(FREEZE)+pd.Timedelta(days=1)).strftime('%Y-%m-%d')
    with ThreadPoolExecutor(max_workers=6) as pool:answers=list(pool.map(lambda s:yahoo(s,first,ctx.completed_session,'sources'),required))
    receipts=[r for z,r in answers];emit(home/'source-receipts.json',dict(decision=ctx.day,receipts=receipts,required_primary=primary))
    failed=[s.code for s,(z,r) in zip(required,answers) if z.empty]
    if failed:
        receipt=dict(state='BLOCKED BY DATA',reason='Exact original global local-price OHLC continuations unavailable',missing_series=failed,query_fields=list(analogues.STATE_FIELDS),no_frozen_pool_substitution=True)
        emit(home/'receipt.json',receipt);return None,receipt
    old=pd.read_csv(v22/'international-daily-book.csv.gz');continued=[]
    def schedule(s):return sources.schedule(s,first=first,last=ctx.completed_session)
    align=FunctionType(sources.align.__code__,sources.align.__globals__|dict(schedule=schedule))
    for s,(z,r) in zip(required,answers):
        z,meta,extra=align(z,s);continued.append(z)
    # India includes an explicitly unobserved query session for its origin
    # state. Its eventual OHLC values and outcome are never supplied.
    rows=[]
    for day in [*ctx.new_sessions,ctx.day]:
        stamp=pd.Timestamp(day+'T09:15:00+05:30').tz_convert('UTC');close=pd.Timestamp(day+'T15:30:00+05:30').tz_convert('UTC')
        if day==ctx.day:bar={k:np.nan for k in ['open','high','low','close','volume']}
        else:bar=data['cash'].loc[day,['open','high','low','close']].to_dict()|dict(volume=np.nan)
        rows.append(dict(code='india',market='India',region='South Asia',role='primary',day=day,market_open=stamp,market_close=close,available=close+pd.Timedelta(minutes=60),issue=stamp-pd.Timedelta(minutes=20),ohlc_valid=day!=ctx.day,source_timestamp=close,**bar))
    tape=pd.concat([old,*continued,pd.DataFrame(rows)],ignore_index=True).sort_values(['code','day']).reset_index(drop=True)
    assert not tape.duplicated(['code','day']).any()
    for k in ['available','market_close','market_open','issue']:tape[k]=pd.to_datetime(tape[k],utc=True,format='mixed',errors='coerce')
    # Match all original transformations, including the historical currency
    # inversion, even though these FX fields do not enter foreign_nearest.
    for currency,(_,direction) in sources.FX.items():
        if direction==-1:tape.loc[tape.code.eq('fx_'+currency.lower()),'close']=1./tape.loc[tape.code.eq('fx_'+currency.lower()),'close']
    tape['log_close']=np.log(tape.close);tape['r1']=tape.groupby('code').log_close.diff();tape['r5']=tape.groupby('code').log_close.diff(5);tape['rate5']=tape.groupby('code').close.diff(5)
    sd=tape.groupby('code').r1.transform(lambda x:x.shift().rolling(21,min_periods=16).std());tape['z1']=(tape.r1/sd.clip(.002)).clip(-7,7)
    books={f:{k:panel.earlier_book(a,f) for k,a in tape.groupby('code',sort=False)} for f in ('r1','r5','rate5','z1','log_close')}
    pc=pd.read_csv(v22/'global-pca-loadings.csv').set_index('utc_day')
    # PCA enters another V22 field, not any of the17 original retrieval fields.
    # Leave post-freeze PCA explicitly missing; no frozen loading is carried.
    pc=pc.reindex(pd.date_range(FIRST,ctx.day).strftime('%Y-%m-%d'))
    previous=pd.read_csv(root_for(20)/'multi-horizon-targets.csv').set_index('day')
    fn=FunctionType(panel.market_tasks.__code__,panel.market_tasks.__globals__|dict(cash=lambda:data['official']))
    oldfeatures=pd.read_csv(v22/'international-feature-panel.csv.gz');oldtargets=pd.read_csv(v22/'international-target-panel.csv.gz')
    oldpaths=np.load(v22/'local-observed-paths.npz',allow_pickle=False)
    oldframe=target_block(oldfeatures,h);states=[];pathlist=[];replays=[]
    for code in primary:
        z=tape[tape.code.eq(code)].reset_index(drop=True);x,y,paths=fn(z,books,primary,pc,previous)
        original=oldfeatures[oldfeatures.code.eq(code)].set_index('day');common=original.index
        np.testing.assert_allclose(x.set_index('day').loc[common,list(analogues.STATE_FIELDS)],original[list(analogues.STATE_FIELDS)],atol=3e-11,rtol=0,equal_nan=True,err_msg=code+' frozen query state')
        frozen_paths=oldpaths[f'path_{h}'][original.row.to_numpy(int)];replayed=paths[h][:len(original)]
        known=np.isfinite(frozen_paths).all(axis=(1,2));np.testing.assert_array_equal(replayed[known],frozen_paths[known])
        # Exact frozen binary donor states are retained after pure-function replay.
        x=x.set_index('day');x.loc[common,list(analogues.STATE_FIELDS)]=original[list(analogues.STATE_FIELDS)];x=x.reset_index()
        yy=y[y.horizon.eq(h)].copy();x=x.merge(yy,on=['code','day'],validate='1:1');states.append(x);pathlist.append(paths[h]);replays.append(dict(code=code,rows=len(common),fields=len(analogues.STATE_FIELDS)))
    frame=pd.concat(states,ignore_index=True);path=np.concatenate(pathlist).astype(float);past=frame[list(analogues.STATE_FIELDS)].to_numpy(float)
    # Rebuilding all original foreign retrieval laws is unnecessary here: the
    # exact217 monthly tail handoff replay is separately verified. Its feature
    # generation, calendars and original donor paths are checked directly.
    for code in primary:
        a=frame[(frame.code.eq(code))&frame.day.le(FREEZE)].set_index('day');b=oldframe[oldframe.code.eq(code)].set_index('day')
        np.testing.assert_allclose(a.raw_daily_sigma,b.raw_daily_sigma,atol=3e-12,rtol=0,equal_nan=True)
    query=frame.index[frame.code.eq('india')&frame.day.eq(ctx.day)][0];cut=int(frame.at[query,'issue_ns']);mature=frame.mature_ns.to_numpy(np.int64);issues=frame.issue_ns.to_numpy(np.int64);sig=frame.raw_daily_sigma.to_numpy(float)
    good=np.isfinite(path).all(axis=(1,2))&np.isfinite(sig);use=np.flatnonzero(good&(mature<cut)&(issues<cut)&(issues>=cut-330*analogues.DAY))
    _,delta,n,surcharge=analogues.state_space(past[use],past[query]);mse=(delta*delta).sum(axis=1)/n.clip(1)+surcharge
    foreign=frame.code.iloc[use].ne('india').to_numpy();pool=use[foreign];order=np.argsort(mse[foreign],kind='stable')
    weeks=pd.to_datetime(frame.day).dt.to_period('W-SUN').astype(str).to_numpy();codes=frame.code.to_numpy();regions=frame.region.to_numpy()
    selected=analogues.matches(order,pool,codes,regions,weeks,max_per_week=2,max_per_region=24,n=48)
    distance=np.zeros(len(frame));distance[selected]=mse[np.searchsorted(use,selected)];weights=analogues.member_weights(selected,distance,weeks,False)
    mapped=path[selected]*(sig[query]/sig[selected])[:,None,None];terminal=np.expm1(mapped[:,-1,3]);law=Law.build(terminal,weights)
    recipe=dict(state='VERIFIED',decision=ctx.day,horizon=h,fields=list(analogues.STATE_FIELDS),query=frame.loc[query,list(analogues.STATE_FIELDS)].to_dict(),raw_daily_sigma=float(sig[query]),source_replays=replays,
                candidate_pool=len(pool),selected_members=len(selected),members=frame.loc[selected,['code','day','target_day','mature_ns']].to_dict('records'),weights=weights.tolist(),mapped_terminal=terminal.tolist(),latest_mature_ns=int(mature[selected].max()),cut_ns=cut,new_issues=0,
                classification='late current-data donor reconstruction; not issued',pool_policy='All verified newly matured21-session donor paths refreshed; original330-day window and48members/2perweek/24perregion enforced')
    assert len(selected)>=12 and mature[selected].max()<cut
    exact_law_store(home/'foreign-nearest-law.npz',[law]);emit(home/'receipt.json',recipe);frame.to_csv(home/'current-market-states.csv.gz',index=False)
    np.savez_compressed(home/'current-paths.npz',paths=path.astype(np.float32))
    return law,recipe

def verify_historical(ctx,h=21):
    home=HOME/'foreign'/ctx.day;v22=root_for(22);frame=pd.read_csv(home/'current-market-states.csv.gz');path=np.load(home/'current-paths.npz',allow_pickle=False)['paths'].astype(float)
    atlas=pd.read_csv(v22/'analogue-law-atlas.csv');atlas=atlas[atlas.horizon.eq(h)&atlas.model.eq('foreign_nearest')]
    old=pd.read_csv(v22/'analogue-law-members.csv.gz',float_precision='round_trip');old={k:v for k,v in old.groupby('law')};past=frame[list(analogues.STATE_FIELDS)].to_numpy(float)
    sig=frame.raw_daily_sigma.to_numpy(float);mature=frame.mature_ns.to_numpy(np.int64);issues=frame.issue_ns.to_numpy(np.int64);codes=frame.code.to_numpy();regions=frame.region.to_numpy();week=pd.to_datetime(frame.day).dt.to_period('W-SUN').astype(str).to_numpy();good=np.isfinite(path).all(axis=(1,2))&np.isfinite(sig)
    rows=[]
    for row in atlas.itertuples(index=False):
        i=frame.index[frame.code.eq('india')&frame.day.eq(row.day)][0];cut=issues[i]
        use=np.flatnonzero(good&(mature<cut)&(issues<cut)&(issues>=cut-330*analogues.DAY))
        _,delta,n,surcharge=analogues.state_space(past[use],past[i]);mse=(delta*delta).sum(axis=1)/n.clip(1)+surcharge
        foreign=codes[use]!='india';pool=use[foreign];order=np.argsort(mse[foreign],kind='stable');selected=analogues.matches(order,pool,codes,regions,week,max_per_week=2,max_per_region=24,n=48)
        distance=np.zeros(len(frame));distance[selected]=mse[np.searchsorted(use,selected)];weights=analogues.member_weights(selected,distance,week,False);terminal=np.expm1(path[selected,-1,3]*(sig[i]/sig[selected]))
        expected=old[row.law]
        assert list(zip(codes[selected],frame.day.iloc[selected]))==list(zip(expected.market,expected.origin)),row.day
        np.testing.assert_allclose(terminal,expected.mapped_terminal,atol=3e-12,rtol=0)
        np.testing.assert_allclose(weights,expected.weight,atol=2e-12,rtol=0)
        rows.append(dict(day=row.day,members=len(selected),max_atom_error=float(abs(terminal-expected.mapped_terminal.to_numpy()).max()),max_weight_error=float(abs(weights-expected.weight.to_numpy()).max())))
    receipt=dict(state='VERIFIED',verified_at_utc=now(),horizon=h,cases=len(rows),all_exact_member_identities=True,max_atom_error=max(r['max_atom_error'] for r in rows),max_weight_error=max(r['max_weight_error'] for r in rows),rows=rows)
    emit(home/'historical-retrieval-replay.json',receipt);print('Original foreign retrieval replay:',len(rows),'cases',flush=True);return receipt

if __name__=='__main__':
    import argparse
    from .native_core import Decision,prepare
    parser=argparse.ArgumentParser();parser.add_argument('--decision-date',required=True);args=parser.parse_args();ctx=Decision.make(args.decision_date,21);data=prepare(ctx)
    law,r=build(ctx,data);print('Foreign-nearest continuation:',r['state'],r.get('missing_series',r.get('selected_members')))
