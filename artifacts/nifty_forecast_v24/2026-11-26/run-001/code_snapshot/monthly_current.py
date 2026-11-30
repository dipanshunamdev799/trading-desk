"""Exact monthly V14 domestic inputs with separately acquired source receipts."""
import io,time
import requests
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from .common import *
from .laws import Law,load,piece,store
from .forward import credential,capture
from .native_current import frozen_raw,V12,grid
from .pipeline import V14,native_v14
from research.nifty_forecast_v12.alignment import calendar,term_iv
from research.nifty_forecast_v12.options import expiry_surface,Method

V11=ROOT/'artifacts/nifty_forecast_v11/2026-11-24/run-001'
V10=ROOT/'artifacts/nifty_forecast_v10/2026-11-24/run-001'
DAYS=['2026-11-18','2026-11-19','2026-11-20','2026-11-23','2026-11-25']

def acquire():
    auth=credential();receipts=[];official=[];intraday={}
    def daily(day):
        path=OUT/f'pipeline/official-index-extensions/{day}.csv'
        url=f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(day):%d%m%Y}.csv'
        receipt=dict(url=url,source_day=day)
        if not path.exists():
            receipt['sent_at_utc']=now()
            try:
                r=requests.get(url,headers={'User-Agent':'Mozilla/5.0'},timeout=(7,15))
                receipt.update(status=r.status_code,received_at_utc=now())
                if not r.ok:return day,None,receipt
                frame=pd.read_csv(io.BytesIO(r.content),skipinitialspace=True)
                assert pd.to_datetime(frame['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').eq(day).all()
                path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(r.content)
                save(f'pipeline/official-index-extensions/{day}.receipt.json',receipt)
            except (requests.RequestException,ValueError,AssertionError) as e:return day,None,receipt|dict(error=type(e).__name__)
        receipt.update(file=str(path.relative_to(OUT)),sha256=sha(path))
        frame=pd.read_csv(path,skipinitialspace=True)
        key=frame['Index Name'].str.strip().str.lower().str.replace(r'[^a-z0-9]','',regex=True)
        assert key.is_unique
        return day,pd.Series(pd.to_numeric(frame['Closing Index Value'],errors='coerce').to_numpy(),index=key,name=day),receipt
    with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(daily,DAYS))
    for day,series,r in result:
        receipts.append(r)
        if series is not None:official.append(series)
    for name,label in [('bank','Nifty Bank'),('financial','Nifty Fin Service'),('it','Nifty IT'),('auto','Nifty Auto')]:
        path=OUT/f'pipeline/intraday-extensions/{name}.json'
        if path.exists():doc=json.loads(path.read_text());body=doc['body'];r=doc['receipt']
        else:
            url='https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|'+label,safe='')+'/minutes/25/2026-11-25/2026-11-18'
            body,r=capture(url,'sector-25m-'+name,{'Authorization':'Bearer '+auth,'Accept':'application/json'})
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(dict(body=body,receipt=r)),encoding='utf-8');time.sleep(.35)
        receipts.append(dict(instrument=name,**r))
        if not body:continue
        f=pd.DataFrame(body['data']['candles'],columns=['ts','open','high','low','close','volume','oi'])
        dt=pd.to_datetime(f.ts,utc=True).dt.tz_convert('Asia/Kolkata');f['day']=dt.dt.strftime('%Y-%m-%d');f['minute']=dt.dt.hour*60+dt.dt.minute
        for day,g in f.groupby('day'):
            if day not in DAYS:continue
            g=g.sort_values('minute');v=g[['open','high','low','close']].to_numpy(float)
            assert np.array_equal(g.minute,np.arange(555,930,25)) and np.isfinite(v).all() and (v>0).all()
            assert (v[:,1]>=v.max(axis=1)).all() and (v[:,2]<=v.min(axis=1)).all()
            intraday.setdefault(day,{})[name]=np.diff(np.log(np.r_[v[0,0],v[:,3]]))
    save('pipeline/monthly-current-source-receipts.json',dict(checked_at_utc=now(),receipts=receipts,new_issues=0))
    if len(official)!=5 or set(intraday)!=set(DAYS) or any(len(x)!=4 for x in intraday.values()):
        raise RuntimeError('Incomplete official daily or complete-grid intraday input')
    return pd.DataFrame(official).sort_index(),intraday

def main():
    fresh,intra=acquire();raw,_=frozen_raw()
    for name in read('pipeline/current-domestic-replay.json')['needed']:
        doc=read(f'pipeline/domestic-extensions/{name}.json')
        rows=pd.DataFrame(doc['candles'],columns=['ts','open','high','low','close','volume','oi'])
        rows['day']=pd.to_datetime(rows.ts,utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%Y-%m-%d')
        raw[name]=pd.concat([raw[name].loc[:FREEZE],rows.set_index('day').sort_index()])
    official=pd.concat([pd.read_csv(V11/'official-index-closes.csv',index_col=0),fresh]).sort_index()
    assert official.index.is_unique
    cash=pd.read_csv(OUT/'pipeline/cash-with-separated-extensions.csv',index_col=0)
    np.testing.assert_allclose(cash.loc[DAYS,'close'],official.loc[DAYS,'nifty50'],atol=.05,rtol=0)
    native=pd.read_csv(OUT/'pipeline/current-native-features.csv',index_col=0)
    # Derive both financial and defensive residuals from original raw prices.
    close=raw['nifty_spot'].close.astype(float);market=close.pct_change(5,fill_method=None)
    r=pd.DataFrame({k:raw[k].close.reindex(close.index).pct_change(5,fill_method=None) for k in ['bank_nifty','nifty_financial','nifty_fmcg','nifty_pharma','nifty_auto','nifty_metal','nifty_energy']})
    bank=r.bank_nifty-r.nifty_financial
    beta=bank.rolling(63,min_periods=31).cov(market)/market.rolling(63,min_periods=31).var().clip(lower=1e-8)
    finance=(bank-beta.shift()*market).diff(5)
    defensive=r[['nifty_fmcg','nifty_pharma']].mean(axis=1)-r[['nifty_auto','nifty_metal','nifty_energy']].mean(axis=1)
    beta=defensive.rolling(63,min_periods=35).cov(market)/market.rolling(63,min_periods=35).var().clip(lower=1e-8)
    defensive=(defensive-beta.shift()*market).diff(5)
    lp=np.log(official);spread=lp.nifty500equalweight-lp.nifty500
    sectors=['niftybank','niftyfinancialservices','niftyauto','niftyit','niftyfmcg','niftypharma','niftymetal','niftyenergy']
    mom=lp[sectors].diff(5).abs();shares=mom.div(mom.sum(axis=1).replace(0,np.nan),axis=0)
    d=pd.DataFrame(index=cash.index);d['finance']=finance;d['defensive']=defensive
    d['breadth5']=spread.diff(5).shift();d['breadth21']=spread.diff(21).shift()
    d['concentration']=(shares**2).sum(axis=1,min_count=1).shift();d['sector_dispersion']=native.i_dispersion
    log=np.log(cash.close);d['rv21']=np.log(official.nifty50).diff().rolling(21,min_periods=15).std()*np.sqrt(252)
    d['trend5']=log.diff(5);d['trend_acceleration']=log.diff(5)-log.diff(5).shift(5)
    # Use the V14 merged raw/official cash prefix when computing sign streaks.
    process=pd.read_csv(V14/'daily-process-features.csv',index_col=0)
    allclose=pd.concat([process.path_close.loc[:FREEZE],cash.loc[DAYS,'close']])
    from research.nifty_forecast_v14.data import streaks
    d['sign_streak']=pd.Series(streaks(allclose.to_numpy()),index=allclose.index)
    sync=pd.read_csv(V10/'sector-intraday.csv').set_index('day').intra_sync
    new_sync={day:np.corrcoef(np.column_stack([values[k] for k in ['bank','financial','it','auto']]).T)[np.triu_indices(4,1)].mean() for day,values in intra.items()}
    d['sector_sync']=pd.concat([sync,pd.Series(new_sync)]).reindex(d.index)
    d['f_resid_change']=d.finance.diff(5);d['breadth_change']=d.breadth5.diff(5)
    historical=pd.read_csv(V14/'features-21.csv',index_col=0)
    fields=['finance','defensive','breadth5','breadth21','concentration','sector_dispersion','trend5','trend_acceleration','sign_streak','sector_sync','f_resid_change','breadth_change','rv21']
    common=historical.index[(historical.index>='2025-09-01')&(historical.index<=FREEZE)]
    np.testing.assert_allclose(d.loc[common,fields],historical.loc[common,fields],atol=2e-10,rtol=0,equal_nan=True)
    surfaces=pd.read_csv(V12/'surface-quality.csv',low_memory=False)
    surfaces=surfaces[surfaces.method.eq('TRADE')]
    for day in DAYS:
        f=pd.read_csv(V23/f'forward/native-inputs/NIFTY-FO-{day}.csv.gz').rename(columns={'TradDt':'day','FinInstrmTp':'kind','FininstrmActlXpryDt':'expiry','StrkPric':'strike','OptnTp':'side','ClsPric':'close','SttlmPric':'settlement','TtlTradgVol':'volume','OpnIntrst':'oi'})
        qs=[]
        for expiry,g in f[f.kind.eq('IDO')].groupby('expiry'):
            if 2<=(pd.Timestamp(expiry)-pd.Timestamp(day)).days<=72:
                q,_,_=expiry_surface(g,float(cash.at[day,'close']),np.nan,Method('TRADE'));qs.append(q)
        surfaces=pd.concat([surfaces,pd.DataFrame(qs)],ignore_index=True)
    new=d.loc[DAYS].copy();options=[]
    for day in DAYS:
        source=official.index[official.index.get_loc(day)-1]
        g=surfaces[surfaces.day.eq(source)&surfaces.iv_status.eq('accepted')].sort_values('dte')
        alive=g[g.expiry.gt(day)];target=calendar(day)[20];dte=(pd.Timestamp(target)-pd.Timestamp(source)).days
        iv,*_=term_iv(alive,dte,allow_nearest=False)
        selected=alive.iloc[int(np.argmin(abs(alive.dte.to_numpy()-dte)))]
        iv7,*_=term_iv(g,7,allow_nearest=False);iv30,*_=term_iv(g,30,allow_nearest=False)
        new.at[day,'atm']=iv;new.at[day,'iv_skew']=float(selected.skew_down_minus_up)
        new.at[day,'term_slope']=iv30-iv7
        options.append(dict(day=day,source_day=source,planned_target=target,atm=iv,term_slope=None if not np.isfinite(iv30-iv7) else iv30-iv7,
            missing_term_policy='Unbracketed fixed7/30 tenor is missing and handled by the ORIGINAL robust-design median imputation, never nearest substitution.'))
    assert new.atm.notna().all()
    x=pd.concat([historical,new]).sort_index()
    x['atm1']=x.atm.diff();x['vrp']=x.atm**2-x.rv21**2
    x['rotation_risk']=x.finance*x.vrp;x['breadth_expansion']=x.breadth5*x.atm1;x['breadth_iv']=x.breadth21*x.atm
    frozen_targets=pd.read_csv(V14/'targets-21.csv',index_col=0)
    px=pd.concat([process.path_close.reindex(historical.index).dropna(),cash.loc[DAYS,'close']]).sort_index()
    # V14 reference day is the completed close; target is21 SUBSEQUENT sessions.
    y=frozen_targets.copy();end=pd.Series(px.index,index=px.index).shift(-21)
    returns=px.shift(-21)/px-1
    for day in y.index:
        if pd.isna(y.at[day,'endpoint']) and day in end.index and pd.notna(end.at[day]):
            y.at[day,'endpoint']=end.at[day];y.at[day,'endpoint_return']=returns.at[day]
    train=y.index[y.endpoint.notna()&y.endpoint.lt('2026-11-25')][-178:]
    assert len(train)==178 and y.loc[train].endpoint.max()<'2026-11-25'
    neutral=piece(load('pipeline/current-neutral-laws.npz'),1);a,m,s=grid(neutral)
    gjr=read('forward/v14-gjr-state-receipt.json',V23)
    risk=float(np.sqrt(np.mean(gjr['log_variance_curve_percent_squared'])*252)/100)
    law,note=native_v14(21,a,m,s,float(x.at['2026-11-25','atm']),risk,x.loc[['2026-11-25']],x.loc[train],y.loc[train])
    x.loc[DAYS].to_csv(OUT/'pipeline/current-monthly-features.csv');y.loc[train].to_csv(OUT/'pipeline/current-monthly-training-targets.csv')
    store('pipeline/current-v14-monthly-law.npz',[law])
    save('pipeline/current-v14-monthly-dry-run.json',dict(classification='late current-data dry-run; never issued',generated_at_utc=now(),
        p=law.positive(),mean=law.moments()[0],variance=law.moments()[1],historical_feature_replay_rows=len(common),feature_columns=fields,
        training_origins=train.tolist(),latest_training_endpoint=y.loc[train].endpoint.max(),options=options,
        fitted_state=note,annualized_gjr_rms=risk,missing_query_fields=[k for k in new if pd.isna(new.at['2026-11-25',k])],new_issues=0))
    print('Exact monthly V14 current-data core dry-run generated after',len(common),'historical feature-row replays; zero issues.',flush=True)

if __name__=='__main__':
    try:main()
    except (AssertionError,RuntimeError,ValueError,KeyError) as e:
        save('pipeline/current-monthly-failure.json',dict(recorded_at_utc=now(),failure=type(e).__name__,message=str(e)[:1800],status='failed closed; no monthly issue'))
        raise
