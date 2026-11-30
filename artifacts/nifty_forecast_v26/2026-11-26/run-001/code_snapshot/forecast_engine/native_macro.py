"""Exact V20 shared domestic/VIX fields for current constituent heads."""
import io
from .native_core import *
from .native_position import asof_states
V20=root_for(20)

def build(ctx,data,daily):
    old=pd.read_csv(V8/'sources/VIXCLS.csv',index_col=0).iloc[:,0]
    old=pd.to_numeric(old,errors='coerce').dropna().loc[FIRST:FREEZE]
    url=f'https://fred.stlouisfed.org/graph/fredgraph.csv?cosd=2026-11-18&coed={ctx.completed_session}&id=VIXCLS'
    path=OUT/f'pipeline/sources/fred/VIXCLS-{ctx.completed_session}.csv'
    if path.exists():payload,receipt=get_bytes(url,path)
    else:
        # FRED's CSV endpoint rejects the JSON Accept header required by the
        # broker/NSE helpers. Capture this public CSV with its own MIME request.
        receipt=dict(url=url,sent_at_utc=now());response=requests.get(url,timeout=(7,20))
        receipt.update(status=response.status_code,received_at_utc=now(),server_date=response.headers.get('Date'))
        payload=response.content if response.ok else None
        if payload is not None:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
            receipt.update(file=str(path.relative_to(ROOT)),sha256=sha(path));emit(path.with_suffix('.csv.receipt.json'),receipt)
    if payload is None:raise PipelineFailure('BLOCKED BY DATA','Exact FRED VIXCLS continuation unavailable')
    new=pd.read_csv(io.BytesIO(payload),index_col=0).iloc[:,0]
    new=pd.to_numeric(new,errors='coerce').dropna();new=new[(new.index>FREEZE)&(new.index<=ctx.completed_session)]
    series=pd.concat([old,new]).sort_index();dates=pd.DatetimeIndex(series.index)
    available=(dates+2*pd.offsets.BDay()+pd.Timedelta(hours=23)).tz_localize('America/New_York').tz_convert('UTC')
    cal=data['official'].index
    nextday=dict(zip(cal,list(cal[1:])+[ctx.day]));out={};source=[]
    for ref in cal:
        decision=pd.Timestamp(nextday[ref]+'T09:10:00+05:30').tz_convert('UTC');i=available.searchsorted(decision,side='right')-1
        if i>=0 and (decision-available[i]).days<=7:
            out[ref]=float(series.iloc[i]);source.append(dict(reference_day=ref,source_day=series.index[i],assumed_available=available[i].isoformat(),decision=decision.isoformat()))
        else:out[ref]=np.nan
    vix=pd.Series(out).reindex(data['native'].index)
    original=pd.read_csv(V14/'features-5.csv',index_col=0)
    compare=original.index[original.index>=data['native'].index[0]]
    np.testing.assert_allclose(vix.reindex(compare),original.vix_us.reindex(compare),atol=2e-12,rtol=0,equal_nan=True)
    # V14 formed this difference only after clipping its native feature index;
    # preserve its initial three NaNs rather than importing an extra warm-up.
    move=vix.loc[original.index[0]:].diff(3)/100
    original_move=original.vix_move
    np.testing.assert_allclose(move.reindex(compare),original_move.reindex(compare),atol=2e-12,rtol=0,equal_nan=True)
    oldf=pd.read_csv(V20/'asof-features.csv.gz');oldf=oldf[oldf.cutoff.eq('preauction_0855')].set_index('day')
    full_days=list(oldf.index)+[d for d in sessions(ctx.day) if FREEZE<d<=ctx.day]
    position,sources=asof_states(daily,full_days)
    macro=pd.DataFrame(index=pd.Index(full_days,name='day'))
    spread=np.log(data['official'].nifty500equalweight/data['official'].nifty500).diff(5)
    finance=data['monthly_features'].finance
    for i,day in enumerate(full_days):
        ref=sources[i];macro.at[day,'eq500_spread5']=spread.get(ref,np.nan);macro.at[day,'domestic_rotation_finance']=finance.get(ref,np.nan)
        if ref in original.index:macro.at[day,'iv_prev']=original.at[ref,'atm']
        else:macro.at[day,'iv_prev']=align_one(ref,5,data['official'],data['surface'],ctx)['atm']
        macro.at[day,'vix_move']=move.get(ref,np.nan)
    for k in ['FII_index_futures_level','FII_index_futures_d21','index_futures_detail_hhi_z']:macro[k]=position[k].to_numpy()
    fields=list(macro.columns);common=oldf.index.intersection(macro.index)
    np.testing.assert_allclose(macro.loc[common,fields],oldf.loc[common,fields],atol=2e-10,rtol=0,equal_nan=True)
    home=OUT/'pipeline/shared';home.mkdir(parents=True,exist_ok=True)
    macro.to_csv(home/'current-asof-macro.csv')
    emit(home/'macro-replay.json',dict(verified_at_utc=now(),historical_rows=len(common),fields=fields,vix_reference_rows=len(compare),fred_receipt=receipt,vix_source_clock=source[-12:],
        policy='Frozen FRED prefix retained, post-freeze continuation only; original2 full US-business-day plus23:00 NewYork release buffer; original3-native-reference-session difference.'))
    return macro

if __name__=='__main__':
    from .native_position import build_current
    ctx=Decision.make('2026-11-26');data=prepare(ctx)
    path=OUT/'pipeline/preparations/2026-11-26/position/daily-features.csv'
    daily=pd.read_csv(path,index_col=0);build(ctx,data,daily)
    print('Replayed shared domestic/position/VIX macro and prepared current rows.',flush=True)
