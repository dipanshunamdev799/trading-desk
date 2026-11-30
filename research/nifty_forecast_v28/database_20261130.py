"""As-of cross-asset information; primary features contain no revised macroeconomic levels."""
import numpy as np,pandas as pd
from .study_20261130 import *

SERIES=['usdinr','dxy','usdjpy','eurusd','brent_front','wti_front','gold_front','silver_front','copper_front',
        'us_10y_yield','fred_dgs2','fred_dgs10','vix','move','spy','ndx','eem','hyg','lqd','tlt','ief',
        'nse_nifty_gs_10yr_clean','nse_nifty_gs_15yr_plus','nse_nifty_gs_4_8yr',
        'nse_nifty_fin_service','nse_nifty_it','nse_nifty_energy','nse_nifty_metal','nse_nifty_fmcg','nse_nifty_infra']
YIELDS={'us_10y_yield','fred_dgs2','fred_dgs10'}
GROUPS={
 'oil_fx_add':['oil_d1','oil_d5','inr_d1','inr_d21','oil_innov','inr_innov','energy_fin_d5'],
 'rates_add':['rate_d5','curve_d5','rate_innov','gilt_d5','gilt_duration_d5','fin_it_d5','position'],
 'risk_add':['dollar_d5','em_relative_d5','vix_d1','credit_etf_d5','risk_disagreement'],
 'growth_add':['copper_d5','copper_d21','gold_d5','metal_defensive_d5','industrial_innov']}
INTERACTIONS={'oil_fx_interaction':('oil_fx_add','oil_fx_product'),
 'rates_interaction':('rates_add','rates_fin_product'),
 'risk_interaction':('risk_add','dollar_em_product'),
 'growth_interaction':('growth_add','copper_lead_product')}
GLOBAL=['global_d1','global_d5','tech_d5']
DOMESTIC=['domestic_d1','domestic_d5','domestic_d21']
VOL=['log_daily_sigma','iv','prior_hf']
BASE=GLOBAL+DOMESTIC+VOL


def innovation(series):
    """Current known change minus an AR1 fit to earlier changes; not consensus surprise."""
    a=np.asarray(series,float);out=np.full(len(a),np.nan)
    for i in range(42,len(a)):
        jj=np.arange(max(2,i-126),i)
        ok=np.isfinite(a[jj])&np.isfinite(a[jj-1]);jj=jj[ok]
        if len(jj)<30 or not np.isfinite(a[i]):continue
        X=np.c_[np.ones(len(jj)),a[jj-1]]
        b=np.linalg.solve(X.T@X+np.diag([.000001,1.]),X.T@a[jj])
        e=a[jj]-X@b;s=max(float(np.std(e)),1e-6)
        out[i]=np.clip((a[i]-b[0]-b[1]*a[i-1])/s,-5,5)
    return out


def build():
    assert (OUT/'registration.json').exists()
    if (OUT/'database/features.csv').exists():raise RuntimeError('Preserve completed feature run')
    m=pd.read_csv(V25/'database/daily-observations.csv',index_col=0)
    assert len(m)==466 and m.index.min()>=FIRST and m.index.max()==FREEZE
    raw=pd.read_csv(RAW/'database/cross-asset-daily.csv');inv=pd.read_csv(RAW/'database/source-inventory.csv')
    assert raw.window.isin(['frozen','post_freeze']).all()
    write('database/post-freeze-inventory.csv',raw[raw.window.eq('post_freeze')].groupby('series').agg(n=('close','size'),first=('local_day','min'),last=('local_day','max')).reset_index())
    cuts=pd.to_datetime(m.index+' 08:55:00+05:30',utc=True).as_unit('ns').astype('int64').to_numpy()
    levels=pd.DataFrame(index=m.index);availability=[];hashes=[]
    for name in SERIES:
        s=raw[raw.series.eq(name)&raw.window.eq('frozen')&raw.local_day.between(FIRST,FREEZE)].copy()
        s['known']=pd.to_datetime(s.available_ist,utc=True,errors='coerce').dt.as_unit('ns').astype('int64')
        s=s[s.available_ist.notna()&s.close.notna()].sort_values('known').drop_duplicates('known',keep='last')
        assert len(s)>0,name
        known=s.known.to_numpy();ix=np.searchsorted(known,cuts,side='right')-1
        valid=ix>=0;value=np.full(len(m),np.nan);value[valid]=s.close.to_numpy()[ix[valid]]
        age=np.full(len(m),np.nan);age[valid]=(cuts[valid]-known[ix[valid]])/86400e9
        value[age>10]=np.nan
        levels[name]=value
        for k in np.flatnonzero(valid):
            availability.append(dict(day=m.index[k],series=name,source_day=s.local_day.iloc[ix[k]],available_utc=pd.Timestamp(known[ix[k]],tz='UTC').isoformat(),cutoff_utc=pd.Timestamp(cuts[k],tz='UTC').isoformat(),age_days=age[k],eligible=bool(age[k]<=10)))
        meta=inv[inv.series.eq(name)].iloc[0].to_dict();meta['primary_use']=True;hashes.append(meta)
    features=pd.DataFrame(index=m.index)
    def log(name):return np.log(levels[name])
    def diff(name,lag=1):return (levels[name].diff(lag) if name in YIELDS else log(name).diff(lag))
    mapping={'oil':'brent_front','inr':'usdinr','dollar':'dxy','copper':'copper_front','gold':'gold_front','rate':'fred_dgs10'}
    for tag,name in mapping.items():
        features[tag+'_level']=levels[name] if name in YIELDS else log(name)
        for k in [1,5,21]:features[f'{tag}_d{k}']=diff(name,k)
        features[tag+'_innov']=innovation(diff(name))
        features[tag+'_standard_change']=diff(name)/diff(name).rolling(63,min_periods=30).std().shift(1)
    features['curve_level']=levels.fred_dgs10-levels.fred_dgs2
    features['curve_d5']=features.curve_level.diff(5)
    features['gilt_d5']=diff('nse_nifty_gs_10yr_clean',5)
    features['gilt_duration_d5']=diff('nse_nifty_gs_15yr_plus',5)-diff('nse_nifty_gs_4_8yr',5)
    features['energy_fin_d5']=diff('nse_nifty_energy',5)-diff('nse_nifty_fin_service',5)
    features['fin_it_d5']=diff('nse_nifty_fin_service',5)-diff('nse_nifty_it',5)
    features['metal_defensive_d5']=diff('nse_nifty_metal',5)-diff('nse_nifty_fmcg',5)
    features['em_relative_d5']=diff('eem',5)-diff('spy',5)
    features['credit_etf_d5']=diff('hyg',5)-diff('lqd',5)
    features['vix_d1']=diff('vix')
    features['industrial_innov']=innovation(diff('copper_front')-diff('gold_front'))
    features['risk_disagreement']=innovation(diff('dxy')-diff('eem'))
    features['global_d1']=diff('spy');features['global_d5']=diff('spy',5);features['tech_d5']=diff('ndx',5)
    features['domestic_d1']=m.daily_log.shift();features['domestic_d5']=m.daily_log.rolling(5).sum().shift();features['domestic_d21']=m.daily_log.rolling(21).sum().shift()
    features['position']=m.FII_index_futures_d21
    features['log_daily_sigma']=np.log(m.trailing_sigma.clip(lower=.002));features['iv']=m.iv_prev
    hf=pd.read_csv(V27/'database/daily-realized-measures.csv',index_col=0)
    features['prior_hf']=np.log(hf.tqv_5m.shift().clip(lower=1e-8))
    # Products of prequential standardized innovations are predefined, not selected from arbitrary combinations.
    features['oil_fx_product']=features.oil_innov*features.inr_innov
    zfin=innovation((log('nse_nifty_fin_service')-log('nse_nifty_it')).diff())
    features['rates_fin_product']=features.rate_innov*zfin
    features['dollar_em_product']=features.dollar_innov*innovation((log('eem')-log('spy')).diff())
    features['copper_lead_product']=features.copper_innov*innovation((log('nse_nifty_metal')-log('nse_nifty_fmcg')).diff())
    write('database/asof-levels.csv',levels.reset_index(names='day'))
    write('database/features.csv',features.replace([np.inf,-np.inf],np.nan).reset_index(names='day'))
    write('database/availability-casebook.csv.gz',pd.DataFrame(availability))
    write('database/primary-source-inventory.csv',pd.DataFrame(hashes))
    events=pd.read_csv(RAW/'database/event-calendar.csv');events['announcement']=pd.to_datetime(events.announce_ist,utc=True)
    events=events[events.local_datetime.str[:10].between(FIRST,FREEZE)&~events.status.eq('scheduled')].copy()
    # No event's value or same-session reaction enters a prior-cutoff forecast.
    events['first_native_index']=np.searchsorted(cuts,events.announcement.dt.as_unit('ns').astype('int64').to_numpy(),side='left')
    events['first_native_day']=[m.index[k] if k<len(m) else '' for k in events.first_native_index]
    write('database/authenticated-events.csv',events.drop(columns='announcement'))
    save('database/receipt.json',dict(built_at_utc=now(),raw_hashes={str(p.relative_to(ROOT)):sha(p) for p in [RAW/'database/cross-asset-daily.csv',RAW/'database/source-inventory.csv',RAW/'database/event-calendar.csv']},sessions=len(m),series=len(SERIES),features=len(features.columns),rows=len(raw),frozen_rows=int(raw.window.eq('frozen').sum()),separate_postfreeze_rows=int(raw.window.eq('post_freeze').sum()),event_counts=events.groupby('family').size().to_dict(),primary_exclusions=['fred_nfci','revised ICE credit OAS','revised EIA/H10 macro levels without vintages','unparsed or scheduled event outcomes','unavailable consensus','intraday current-day HF at native clock'],limitations=['Vendor unadjusted futures roll is undisclosed; observed changes are contract-chain price proxies.','Observed-market prices were retrieved retrospectively; exact old download times unavailable. Conservative publication buffers are assumptions.','Indian bond indices are prices/returns, not sovereign yields or curve levels.'],source_metadata_corrections={'H15':'Official release is daily16:15ET; legacy one-US-business-day18:00ET availability is a conservative buffer, not its actual publication time.'},official_references=['https://www.federalreserve.gov/releases/h15/','https://www.federalreserve.gov/data/releaseschedule.htm','https://www.niftyindices.com/Methodology/Method_Nifty_10_yr_Benchmark_G-Sec%28Clean_Price%29.pdf','https://niftyindices.com/reports/historical-data']))
    print('V28 as-of database',len(m),'sessions',len(SERIES),'series',len(features.columns),'features',flush=True)


if __name__=='__main__':build()
