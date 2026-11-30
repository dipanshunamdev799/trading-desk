"""Separate fresh completed 2026 cash observations; never append to frozen training."""
from urllib.parse import quote
import io
import numpy as np,pandas as pd
from .study_20261130 import *


def main():
    if (OUT/'post_freeze/receipt.json').exists():raise RuntimeError('Preserve completed capture')
    from research.nifty_forecast_v24.forward import credential
    from research.nifty_forecast_v27.operational_review_20261130 import get
    token=credential()
    if not token:raise RuntimeError('Read-only data credential unavailable')
    body,auth=get('https://api.upstox.com/v3/historical-candle/'+quote('NSE_INDEX|Nifty 50',safe='')+'/days/1/2026-11-27/2026-11-18',target('post_freeze/authenticated-cash-through-Nov27.json'),token)
    if body is None:raise RuntimeError('Completed daily candle capture failed')
    bars={pd.Timestamp(c[0]).tz_convert('Asia/Kolkata').date().isoformat():np.array(c[1:5],float) for c in json.loads(body)['data']['candles']}
    rows=[];refs=[]
    for day in sorted(bars):
        assert FREEZE<day<='2026-11-27'
        raw,rec=get(f'https://nsearchives.nseindia.com/content/indices/ind_close_all_{pd.Timestamp(day):%d%m%Y}.csv',target('post_freeze/official/'+day+'.csv'))
        if raw is None:raise RuntimeError('Missing official completed archive '+day)
        table=pd.read_csv(io.BytesIO(raw),skipinitialspace=True);key=table['Index Name'].str.lower().str.replace(r'[^a-z0-9]','',regex=True);f=table[key.eq('nifty50')]
        assert len(f)==1 and pd.to_datetime(f['Index Date'],dayfirst=True).dt.strftime('%Y-%m-%d').iloc[0]==day
        a=f[['Open Index Value','High Index Value','Low Index Value','Closing Index Value']].iloc[0].to_numpy(float)
        assert np.max(abs(a-bars[day]))<=.05
        rows.append(dict(day=day,open=a[0],high=a[1],low=a[2],close=a[3],classification='Completed post-freeze observation; excluded from every fitted V28 historical model'))
        refs.append(rec)
    write('post_freeze/completed-cash.csv',pd.DataFrame(rows))
    save('post_freeze/receipt.json',dict(captured_at_utc=now(),last_completed_captured='2026-11-27',cash_sessions=len(rows),authenticated_receipt=auth,official_receipts=refs,all_ohlc_dual_verified_within_points=.05,historical_frozen_features_or_labels_changed=False,new_forecasts=0,orders=0))
    print('Separate completed cash capture',len(rows),'sessions through Nov27; no frozen data changed',flush=True)


if __name__=='__main__':main()
