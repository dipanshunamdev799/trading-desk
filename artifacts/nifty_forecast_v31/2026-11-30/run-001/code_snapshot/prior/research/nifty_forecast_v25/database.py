"""Chronological official daily outcomes and explicitly separated information clocks."""
import sqlite3
from .common import *

STATES=['domestic_rotation_finance','eq500_spread5','FII_index_futures_d21','count9']
FIELDS=STATES+['prior_daily_return','log_trailing_sigma']

def build():
    rows=[];sources=[]
    for path in sorted((root_for(10)/'sources/nse-daily').glob('*.csv')):
        if not FIRST<=path.stem<=FREEZE:continue
        x=pd.read_csv(path,skipinitialspace=True)
        key=x['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True)
        q=x[key.eq('nifty50')];assert len(q)==1
        r=q.iloc[0];assert pd.to_datetime(r['Index Date'],dayfirst=True).strftime('%Y-%m-%d')==path.stem
        rows.append(dict(day=path.stem,open=float(r['Open Index Value']),high=float(r['High Index Value']),low=float(r['Low Index Value']),close=float(r['Closing Index Value'])))
        sources.append(dict(file=str(path.relative_to(ROOT)),sha256=sha(path),day=path.stem))
    f=pd.DataFrame(rows).sort_values('day').set_index('day');assert len(f)==466 and f.index.is_unique
    v=f[['open','high','low','close']].to_numpy()
    assert np.isfinite(v).all() and (v>0).all() and (v[:,1]>=v.max(axis=1)).all() and (v[:,2]<=v.min(axis=1)).all()
    expected=pd.read_csv(root_for(11)/'official-index-closes.csv',index_col=0).nifty50
    np.testing.assert_allclose(f.close,expected,atol=1e-10,rtol=0)
    f['previous_close']=f.close.shift();f['overnight_log']=np.log(f.open/f.previous_close)
    f['regular_log']=np.log(f.close/f.open);f['daily_log']=np.log(f.close/f.previous_close)
    np.testing.assert_allclose((f.overnight_log+f.regular_log).iloc[1:],f.daily_log.iloc[1:],atol=1e-12)
    f['intraday_log_range']=np.log(f.high/f.low)
    f['prior_daily_return']=f.daily_log.shift()
    f['trailing_sigma']=f.daily_log.shift().rolling(21,min_periods=15).std()
    f['log_trailing_sigma']=np.log(f.trailing_sigma.clip(lower=.002))
    f['issue_ns']=[pd.Timestamp(d+' 09:10',tz='Asia/Kolkata').tz_convert('UTC').value for d in f.index]
    f['snapshot_ns']=[pd.Timestamp(d+' 08:55',tz='Asia/Kolkata').tz_convert('UTC').value for d in f.index]
    f['mature_ns']=[pd.Timestamp(d+' 18:00',tz='Asia/Kolkata').tz_convert('UTC').value for d in f.index]
    panel=pd.read_csv(root_for(20)/'asof-features.csv.gz')
    native=panel[panel.cutoff.eq('preauction_0855')].set_index('day')
    for column in [*STATES,'iv_prev','iv_skew','iv_term','vix_level','gift_proxy','expected_gap','foreign_sd','reaction_mean','allEQ_advance','allEQ_dispersion','stock_equal','fund_surprise','count2','count31','index_futures_detail_hhi_z']:
        f[column]=native[column].reindex(f.index) if column in native else np.nan
    for column in STATES:f[column]=f[column].astype(float)
    assert (pd.to_datetime(native.decision,utc=True).dt.as_unit('ns').astype('int64').to_numpy()<=f.snapshot_ns.reindex(native.index)).all()
    intraday=pd.read_csv(root_for(14)/'intraday-profile.csv')
    for interval in [1,5]:
        d=intraday[intraday.interval.eq(interval)].set_index('day')
        f[f'intraday_rv_{interval}']=np.sqrt(d.raw_variance)
        f[f'close_difference_{interval}']=d.closing_difference
    clocks=[]
    for i,day in enumerate(f.index):
        if i==0:continue
        previous=f.index[i-1]
        for clock,stamp,outcome in [('previous_close',previous+' 15:30','daily_log'),('previous_evening',previous+' 17:00','daily_log'),('preauction_0855',day+' 08:55','daily_log'),('native_0910',day+' 09:10','daily_log'),('postopen',day+' 09:20','remaining_after_0920')]:
            clocks.append(dict(day=day,reference_day=previous,clock=clock,decision=pd.Timestamp(stamp,tz='Asia/Kolkata').isoformat(),target=outcome,
                external_source='no current morning inputs' if clock in ['previous_close','previous_evening'] else 'archived guarded08:55 snapshot' if clock!='postopen' else 'requires completed09:20 quote; not substituted with whole-session outcome',
                morning_fields_eligible=clock in ['preauction_0855','native_0910'],outcome_available=clock!='postopen'))
    # Exact09:20 post-open targets from authentic completed one-minute bars.
    opening=[]
    for path in sorted((root_for(13)/'sources/upstox').glob('nifty-1m-*.json')):
        digest=sha(path)
        for c in json.loads(path.read_text())['data']['candles']:
            t=pd.Timestamp(c[0]).tz_convert('Asia/Kolkata');day=t.date().isoformat()
            if FIRST<=day<=FREEZE and (t.hour,t.minute)==(9,19):opening.append(dict(day=day,price_0920=float(c[4]),source=str(path.relative_to(ROOT)),sha256=digest))
    post=pd.DataFrame(opening).drop_duplicates('day').set_index('day') if opening else pd.DataFrame(columns=['price_0920'])
    f['price_0920']=post.price_0920.reindex(f.index)
    f['remaining_after_0920']=np.log(f.close/f.price_0920)
    c=pd.DataFrame(clocks);c.loc[c.clock.eq('postopen'),'outcome_available']=c.loc[c.clock.eq('postopen'),'day'].isin(f.index[f.price_0920.notna()])
    write('database/daily-observations.csv',f,index=True);write('database/information-clocks.csv.gz',c)
    write('database/postopen-source-map.csv',post.reset_index())
    with sqlite3.connect(OUT/'database/daily-innovations.sqlite') as con:
        f.reset_index().to_sql('observations',con,if_exists='replace',index=False)
        c.to_sql('information_clocks',con,if_exists='replace',index=False)
    save('database/source-manifest.json',dict(created_at_utc=now(),official_cash_archives=sources,observations=len(f),bounds=[f.index[0],f.index[-1]],
        source_snapshots=[dict(file=str(p.relative_to(ROOT)),sha256=sha(p)) for p in [root_for(20)/'asof-features.csv.gz',root_for(14)/'intraday-profile.csv']],
        fields=FIELDS,missing=f.isna().sum().to_dict(),native_clock='09:10 predictions,08:55 input snapshot,18:00 label maturity',
        vintage='Historical files acquired in2026; actual old download receipt unavailable. Existing V20 first-publication guards retained. No forward-filled missing early corporate/global/positioning data.',
        contributions='stock_equal is a dated constituent return proxy; authentic daily float-weighted constituent contributions remain unavailable and are not fabricated.',
        intraday='One-/five-minute realized within-session volatility is an outcome, never used on the same day as a native predictor. Available implied volatility is the inherited as-of source.',postopen_rows=int(f.price_0920.notna().sum())))
    print('Official chronological database:',len(f),'sessions;',len(c),'clock rows; postopen',f.price_0920.notna().sum(),flush=True)
    return f

def load():return pd.read_csv(OUT/'database/daily-observations.csv',index_col=0)
if __name__=='__main__':build()
