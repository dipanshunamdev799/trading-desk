"""V28 authentic raw cross-asset data layer.

Acquires (read-only GETs only) Yahoo daily OHLC, Upstox public NSE index / gilt-ETF daily candles and FRED
series for two strictly separated observation windows:
    frozen      2025-01-01 .. 2026-11-17
    post_freeze 2026-11-18 .. 2026-11-26
Every payload is saved under OUT/sources/<provider>/<window>/ with a receipt (url, request time UTC, HTTP status,
server Date header, sha256 of the saved file, row count).  No row dated before 2025-01-01 is written anywhere.
Then builds database/cross-asset-daily.csv, database/source-inventory.csv, database/event-calendar.csv (via
events_acquire) and database/acquisition-receipt.json.

Run from the repo root:  PYTHONIOENCODING=utf-8 python -m research.nifty_forecast_v28.acquire
"""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from urllib.parse import quote
import gzip
import re
import threading
import time

import requests
from pandas.tseries.holiday import USFederalHolidayCalendar
from pandas.tseries.offsets import CustomBusinessDay

from .common import *

BROWSER_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
IST = 'Asia/Kolkata'
ET = 'America/New_York'
WINDOWS = {'frozen': (FIRST, FREEZE), 'post_freeze': ('2026-11-18', POST_FREEZE_LAST)}
V20 = ROOT / 'artifacts/nifty_forecast_v20/2026-11-25/run-001'
V22 = ROOT / 'artifacts/nifty_forecast_v22/2026-11-26/run-001'
V26W = ROOT / 'artifacts/nifty_forecast_v26/2026-11-26/run-001/operations/pipeline/weekly/foreign/2026-11-26/sources/yahoo'
V25F = ROOT / 'artifacts/nifty_forecast_v25/2026-11-26/run-001/pipeline/sources/fred'
V8S = ROOT / 'artifacts/nifty_forecast_v8/2026-11-24/run-001/sources'
V13U = ROOT / 'artifacts/nifty_forecast_v13/2026-11-25/run-001/sources/upstox'
OLD_MASTER = ROOT / 'artifacts/stock_swing_research/instrument-master.json'
SESSION_FILE = V27 / 'database/daily-realized-measures.csv'
US_BDAY = CustomBusinessDay(calendar=USFederalHolidayCalendar())

_lock = threading.Lock()
RECEIPTS = []
FAILURES = []


# ----------------------------------------------------------------------------------------------------------- HTTP
def http_get(url, params=None, headers=None, timeout=(10, 40), retries=3, backoff=4.0, pause=0.25):
    """Polite GET with retries. Returns (response or None, receipt dict)."""
    last = {}
    for k in range(retries):
        sent = now()
        try:
            r = requests.get(url, params=params, headers=headers, timeout=timeout)
            last = dict(url=r.url, request_time_utc=sent, received_time_utc=now(), http_status=r.status_code,
                        server_date=r.headers.get('Date'), content_type=r.headers.get('Content-Type'),
                        response_bytes=len(r.content), response_sha256=hashlib.sha256(r.content).hexdigest(),
                        attempts=k + 1, user_agent=(headers or {}).get('User-Agent', requests.utils.default_user_agent()))
            time.sleep(pause)
            if r.status_code in (429, 500, 502, 503, 504) and k < retries - 1:
                time.sleep(backoff * (k + 1))
                continue
            return r, last
        except requests.RequestException as e:
            last = dict(url=requests.Request('GET', url, params=params).prepare().url, request_time_utc=sent,
                        received_time_utc=now(), http_status=None, error=f'{type(e).__name__}: {e}'[:300], attempts=k + 1,
                        user_agent=(headers or {}).get('User-Agent', requests.utils.default_user_agent()))
            time.sleep(backoff * (k + 1))
    return None, last


def put_bytes(rel, data, gz=False):
    p = guard(OUT / rel)
    p.write_bytes(gzip.compress(data, compresslevel=6, mtime=0) if gz else data)
    return p


def record(rel, rec):
    """Write <rel>.receipt.json next to the saved payload and keep it in the run ledger."""
    rec = dict(rec)
    rec['saved_file'] = rel if rel and (OUT / rel).is_file() else None
    if rec['saved_file']:
        rec['saved_sha256'] = sha(OUT / rel)
        rec['saved_bytes'] = (OUT / rel).stat().st_size
    save((rel or f"sources/failed/{re.sub(r'[^A-Za-z0-9]+', '_', rec.get('url', 'x'))[:120]}") + '.receipt.json', rec)
    with _lock:
        RECEIPTS.append(rec)
    return rec


def cached(rel):
    rp = OUT / (rel + '.receipt.json')
    if (OUT / rel).is_file() and rp.is_file():
        rec = json.loads(rp.read_text(encoding='utf-8'))
        if rec.get('http_status') == 200 and rec.get('saved_sha256') == sha(OUT / rel):
            rec = rec | {'reused_from_disk': True}
            with _lock:
                RECEIPTS.append(rec)
            return rec
    return None


def fail(series, provider, url, why):
    with _lock:
        FAILURES.append(dict(series=series, provider=provider, url=url, reason=why))


# -------------------------------------------------------------------------------------------------------- catalogs
Y = [  # code, ticker, category, definition, units
    ('us_tbill13w_yield', '^IRX', 'rates', 'Cboe 13-week US Treasury bill yield index (Yahoo display = percent)', 'percent'),
    ('us_5y_yield', '^FVX', 'rates', 'Cboe 5-year US Treasury note yield index (Yahoo display = percent)', 'percent'),
    ('us_10y_yield', '^TNX', 'rates', 'Cboe 10-year US Treasury note yield index (Yahoo display = percent)', 'percent'),
    ('us_30y_yield', '^TYX', 'rates', 'Cboe 30-year US Treasury bond yield index (Yahoo display = percent)', 'percent'),
    ('usdinr', 'INR=X', 'fx', 'USD/INR vendor FX daily bar (INR per USD), London-dated', 'INR per USD'),
    ('dxy', 'DX-Y.NYB', 'fx', 'ICE US Dollar Index (DXY) as carried by Yahoo', 'index points'),
    ('usdjpy', 'JPY=X', 'fx', 'USD/JPY vendor FX daily bar', 'JPY per USD'),
    ('usdcnh', 'CNH=X', 'fx', 'USD/CNH (offshore yuan) vendor FX daily bar', 'CNH per USD'),
    ('eurusd', 'EURUSD=X', 'fx', 'EUR/USD vendor FX daily bar', 'USD per EUR'),
    ('usdkrw', 'KRW=X', 'fx', 'USD/KRW vendor FX daily bar', 'KRW per USD'),
    ('usdidr', 'IDR=X', 'fx', 'USD/IDR vendor FX daily bar', 'IDR per USD'),
    ('usdbrl', 'BRL=X', 'fx', 'USD/BRL vendor FX daily bar', 'BRL per USD'),
    ('usdcny', 'CNY=X', 'fx', 'USD/CNY (onshore yuan) vendor FX daily bar', 'CNY per USD'),
    ('brent_front', 'BZ=F', 'commodity', 'Yahoo continuous front-month NYMEX Brent last-day financial futures', 'USD per barrel'),
    ('wti_front', 'CL=F', 'commodity', 'Yahoo continuous front-month NYMEX WTI crude futures', 'USD per barrel'),
    ('gold_front', 'GC=F', 'commodity', 'Yahoo continuous front-month COMEX gold futures', 'USD per troy ounce'),
    ('silver_front', 'SI=F', 'commodity', 'Yahoo continuous front-month COMEX silver futures', 'USD per troy ounce'),
    ('copper_front', 'HG=F', 'commodity', 'Yahoo continuous front-month COMEX copper futures', 'USD per pound'),
    ('natgas_front', 'NG=F', 'commodity', 'Yahoo continuous front-month NYMEX Henry Hub natural gas futures', 'USD per MMBtu'),
    ('aluminum_front', 'ALI=F', 'commodity', 'Yahoo continuous front-month COMEX aluminum futures', 'USD per metric ton'),
    ('vix', '^VIX', 'global_conditions', 'Cboe Volatility Index (S&P 500 30-day implied vol)', 'index points'),
    ('move', '^MOVE', 'global_conditions', 'ICE BofA MOVE Index (US Treasury implied vol) as carried by Yahoo', 'index points'),
    ('ovx', '^OVX', 'global_conditions', 'Cboe Crude Oil ETF Volatility Index', 'index points'),
    ('gvz', '^GVZ', 'global_conditions', 'Cboe Gold ETF Volatility Index', 'index points'),
    ('vxeem', '^VXEEM', 'global_conditions', 'Cboe Emerging Markets ETF Volatility Index', 'index points'),
    ('eem', 'EEM', 'global_conditions', 'iShares MSCI Emerging Markets ETF (split-adjusted, not dividend-adjusted close)', 'USD per share'),
    ('emb', 'EMB', 'global_conditions', 'iShares JP Morgan USD EM Bond ETF (split-adjusted, not dividend-adjusted close)', 'USD per share'),
    ('hyg', 'HYG', 'global_conditions', 'iShares iBoxx USD High Yield Corporate Bond ETF (split-adj, not div-adj)', 'USD per share'),
    ('lqd', 'LQD', 'global_conditions', 'iShares iBoxx USD Investment Grade Corporate Bond ETF (split-adj, not div-adj)', 'USD per share'),
    ('tlt', 'TLT', 'global_conditions', 'iShares 20+ Year Treasury Bond ETF (split-adj, not div-adj)', 'USD per share'),
    ('ief', 'IEF', 'global_conditions', 'iShares 7-10 Year Treasury Bond ETF (split-adj, not div-adj)', 'USD per share'),
    ('shy', 'SHY', 'global_conditions', 'iShares 1-3 Year Treasury Bond ETF (split-adj, not div-adj)', 'USD per share'),
    ('spy', 'SPY', 'global_conditions', 'SPDR S&P 500 ETF Trust (split-adj, not div-adj)', 'USD per share'),
    ('inda', 'INDA', 'global_conditions', 'iShares MSCI India ETF, US-listed (split-adj, not div-adj)', 'USD per share'),
    ('spx', '^GSPC', 'global_conditions', 'S&P 500 price index', 'index points'),
    ('ndx', '^NDX', 'global_conditions', 'Nasdaq-100 price index', 'index points'),
    ('nikkei225', '^N225', 'global_conditions', 'Nikkei 225 price index', 'index points'),
    ('hangseng', '^HSI', 'global_conditions', 'Hang Seng price index', 'index points'),
    ('xle', 'XLE', 'global_conditions', 'Energy Select Sector SPDR ETF (split-adj, not div-adj)', 'USD per share'),
    ('xlf', 'XLF', 'global_conditions', 'Financial Select Sector SPDR ETF (split-adj, not div-adj)', 'USD per share'),
    ('xlk', 'XLK', 'global_conditions', 'Technology Select Sector SPDR ETF (split-adj, not div-adj)', 'USD per share'),
]

U_INDEX = [  # code, exact Upstox index name (instrument master), category
    ('nse_nifty_50', 'Nifty 50', 'india_equity'), ('nse_nifty_bank', 'Nifty Bank', 'india_equity'),
    ('nse_nifty_fin_service', 'Nifty Fin Service', 'india_equity'), ('nse_nifty_it', 'Nifty IT', 'india_equity'),
    ('nse_nifty_energy', 'Nifty Energy', 'india_equity'), ('nse_nifty_oil_gas', 'NIFTY OIL AND GAS', 'india_equity'),
    ('nse_nifty_metal', 'Nifty Metal', 'india_equity'), ('nse_nifty_fmcg', 'Nifty FMCG', 'india_equity'),
    ('nse_nifty_pharma', 'Nifty Pharma', 'india_equity'), ('nse_nifty_auto', 'Nifty Auto', 'india_equity'),
    ('nse_nifty_realty', 'Nifty Realty', 'india_equity'), ('nse_nifty_infra', 'Nifty Infra', 'india_equity'),
    ('nse_nifty_commodities', 'Nifty Commodities', 'india_equity'), ('nse_nifty_psu_bank', 'Nifty PSU Bank', 'india_equity'),
    ('nse_nifty_pvt_bank', 'Nifty Pvt Bank', 'india_equity'), ('nse_nifty_midcap_100', 'NIFTY MIDCAP 100', 'india_equity'),
    ('nse_nifty_smallcap_100', 'NIFTY SMLCAP 100', 'india_equity'), ('nse_india_vix', 'India VIX', 'india_equity'),
    ('nse_nifty_gs_10yr', 'Nifty GS 10Yr', 'india_bonds'), ('nse_nifty_gs_10yr_clean', 'Nifty GS 10Yr Cln', 'india_bonds'),
    ('nse_nifty_gs_4_8yr', 'Nifty GS 4 8Yr', 'india_bonds'), ('nse_nifty_gs_8_13yr', 'Nifty GS 8 13Yr', 'india_bonds'),
    ('nse_nifty_gs_11_15yr', 'Nifty GS 11 15Yr', 'india_bonds'), ('nse_nifty_gs_15yr_plus', 'Nifty GS 15YrPlus', 'india_bonds'),
    ('nse_nifty_gs_composite', 'Nifty GS Compsite', 'india_bonds'),
]
U_ETF = [  # code, requested NSE symbol, ISIN (resolved from the instrument master / older master evidence)
    ('etf_setf10gilt', 'SETF10GILT', 'INF200KA1JT1'),
    ('etf_ltgiltbees', 'LTGILTBEES', 'INF204KB1882'),
    ('etf_gilt5ybees', 'GILT5YBEES', 'INF204KC1030'),
]

FRED_URL = 'https://fred.stlouisfed.org/graph/fredgraph.csv'
F = {  # id: (category, definition, units, currency, rule class)
    'DGS3MO': ('rates', 'US Treasury 3-month constant-maturity yield (H.15)', 'percent', 'USD', 'H15'),
    'DGS2': ('rates', 'US Treasury 2-year constant-maturity yield (H.15)', 'percent', 'USD', 'H15'),
    'DGS10': ('rates', 'US Treasury 10-year constant-maturity yield (H.15)', 'percent', 'USD', 'H15'),
    'DGS30': ('rates', 'US Treasury 30-year constant-maturity yield (H.15)', 'percent', 'USD', 'H15'),
    'T10Y2Y': ('rates', '10Y minus 2Y constant-maturity spread (derived from H.15)', 'percentage points', 'USD', 'H15'),
    'T10Y3M': ('rates', '10Y minus 3M constant-maturity spread (derived from H.15)', 'percentage points', 'USD', 'H15'),
    'DFF': ('rates', 'Effective federal funds rate (NY Fed), 7-day calendar series', 'percent', 'USD', 'NYFED'),
    'SOFR': ('rates', 'Secured Overnight Financing Rate (NY Fed)', 'percent', 'USD', 'NYFED'),
    'DFEDTARU': ('policy', 'Federal funds target range - upper limit (effective-date series)', 'percent', 'USD', 'TARGET'),
    'DFEDTARL': ('policy', 'Federal funds target range - lower limit (effective-date series)', 'percent', 'USD', 'TARGET'),
    'DEXINUS': ('fx', 'Indian rupees per US dollar, noon buying rate in New York (H.10)', 'INR per USD', 'INR', 'H10'),
    'DTWEXBGS': ('fx', 'Nominal broad US dollar index, goods and services (H.10), Jan-2006=100', 'index', 'USD', 'H10'),
    'DCOILBRENTEU': ('commodity', 'Brent Europe spot price FOB (EIA)', 'USD per barrel', 'USD', 'EIA'),
    'DCOILWTICO': ('commodity', 'WTI Cushing OK spot price FOB (EIA)', 'USD per barrel', 'USD', 'EIA'),
    'BAMLH0A0HYM2': ('global_conditions', 'ICE BofA US High Yield Index option-adjusted spread', 'percent', 'USD', 'ICE'),
    'BAMLC0A0CM': ('global_conditions', 'ICE BofA US Corporate Index option-adjusted spread', 'percent', 'USD', 'ICE'),
    'BAMLEMCBPIOAS': ('global_conditions', 'ICE BofA Emerging Markets Corporate Plus Index OAS', 'percent', 'USD', 'ICE'),
    'VIXCLS': ('global_conditions', 'Cboe VIX close (via FRED)', 'index points', 'USD', 'CBOE'),
    'OVXCLS': ('global_conditions', 'Cboe Crude Oil ETF Volatility Index close (via FRED)', 'index points', 'USD', 'CBOE'),
    'GVZCLS': ('global_conditions', 'Cboe Gold ETF Volatility Index close (via FRED)', 'index points', 'USD', 'CBOE'),
    'VXEEMCLS': ('global_conditions', 'Cboe Emerging Markets ETF Volatility Index close (via FRED)', 'index points', 'USD', 'CBOE'),
    'NFCI': ('global_conditions', 'Chicago Fed National Financial Conditions Index (weekly, Friday-dated)', 'index (std units)', 'USD', 'NFCI'),
}
FRED_RULES = {
    'H15': dict(obs='15:30', rule='next US business day after D at 18:00 ET',
                lag='H.15 daily yields published next business day (~16:15 ET); FRED ingests same day',
                revision='not normally revised (current vintage)'),
    'NYFED': dict(obs='23:59', rule='next US business day after D at 18:00 ET',
                  lag='NY Fed publishes rate for business day D at ~08:00 (SOFR) / ~09:00 (EFFR) ET on next business day',
                  revision='NY Fed may republish same-day corrections (rare); current vintage'),
    'TARGET': dict(obs='00:00', rule='next US business day after D at 18:00 ET (FRED posting); decision itself known 14:00 ET on FOMC day',
                   lag='value dated on effective date (day after decision); FRED updates next business day',
                   revision='not revised'),
    'H10': dict(obs='12:00', rule='Tuesday 18:00 ET of the week after the week containing D (H.10 weekly Monday release + 1 day holiday buffer)',
                lag='H.10 FX rates are published weekly (Mondays ~16:15 ET) for the prior week; NOT daily real-time',
                revision='occasionally revised; current vintage only'),
    'EIA': dict(obs='14:30', rule='first Wednesday on or after D+7 calendar days at 18:00 ET',
                lag='EIA spot prices are released weekly (Wednesdays) with a multi-day lag',
                revision='may be revised; current vintage only'),
    'ICE': dict(obs='16:00', rule='second US business day after D at 18:00 ET',
                lag='ICE BofA OAS posted to FRED ~1 business day after D',
                revision='revisable by ICE; current vintage only (historical vintages not reconstructed)'),
    'CBOE': dict(obs='16:15', rule='next US business day after D at 18:00 ET',
                 lag='Cboe close posted to FRED next business day',
                 revision='not normally revised'),
    'NFCI': dict(obs='23:59', rule='NOT ELIGIBLE for forecasting: research context only (no available_ist assigned)',
                 lag='weekly, released Wednesdays 08:30 ET for week ending prior Friday',
                 revision='entire history revised every week; current vintage only -> research context only'),
}


# ----------------------------------------------------------------------------------------------------- sessions
def nifty_sessions_frozen():
    d = pd.read_csv(SESSION_FILE, usecols=['day', 'special_session'])
    d = d[d.day.between(FIRST, FREEZE)]
    return d


# ------------------------------------------------------------------------------------------------------- yahoo
def yahoo_fetch(item, window):
    code, ticker = item[0], item[1]
    first, last = WINDOWS[window]
    rel = f'sources/yahoo/{window}/{code}.json.gz'
    rec = cached(rel)
    if rec is None:
        params = dict(interval='1d', period1=int(pd.Timestamp(first, tz='UTC').timestamp()),
                      period2=int((pd.Timestamp(last, tz='UTC') + pd.Timedelta(days=1)).timestamp()))
        r, rec = http_get('https://query1.finance.yahoo.com/v8/finance/chart/' + quote(ticker, safe=''), params,
                          {'User-Agent': BROWSER_UA, 'Accept': 'application/json'}, timeout=(10, 40))
        rec |= dict(provider='yahoo', series=code, ticker=ticker, window=window, requested_first=first, requested_last=last)
        if r is None or r.status_code != 200:
            fail(code, 'yahoo', rec.get('url'), f"{window}: HTTP {rec.get('http_status')} {rec.get('error', '')}")
            return record(None, rec), None
        try:
            body = r.json()
            res = body['chart']['result'][0]
            meta = res['meta']
            assert meta.get('symbol') == ticker, f"symbol mismatch {meta.get('symbol')}"
            ts = res.get('timestamp') or []
            tz = meta.get('exchangeTimezoneName')
            days = pd.to_datetime(ts, unit='s', utc=True).tz_convert(tz).strftime('%Y-%m-%d') if ts else pd.Index([])
            inside = [first <= d <= last for d in days]
            if all(inside):
                put_bytes(rel, r.content, gz=True)
                rec['saved_form'] = 'raw Yahoo chart JSON response (gzip of exact bytes)'
            else:
                keep = np.flatnonzero(inside)
                q = res['indicators']['quote'][0]
                trimmed = {'chart': {'result': [{'meta': meta, 'timestamp': [ts[i] for i in keep],
                                                  'indicators': {'quote': [{k: [v[i] for i in keep] for k, v in q.items()}]}}],
                                     'error': None},
                           'v28_trim': dict(reason='rows whose exchange-local day falls outside the window removed',
                                            removed_local_days=sorted({d for d, ok in zip(days, inside) if not ok}),
                                            raw_response_sha256=rec['response_sha256'])}
                put_bytes(rel, json.dumps(trimmed, allow_nan=True).encode('utf-8'), gz=True)
                rec['saved_form'] = 'Yahoo chart JSON trimmed to window by exchange-local day (raw sha256 in receipt)'
            rec |= dict(vendor_symbol=meta.get('symbol'), vendor_long_name=meta.get('longName'), vendor_short_name=meta.get('shortName'),
                        vendor_currency=meta.get('currency'), vendor_instrument_type=meta.get('instrumentType'),
                        vendor_exchange=meta.get('fullExchangeName'), exchange_timezone=tz,
                        regular_period=meta.get('currentTradingPeriod', {}).get('regular'))
        except (ValueError, KeyError, IndexError, TypeError, AssertionError) as e:
            rec['parse_error'] = f'{type(e).__name__}: {e}'
            fail(code, 'yahoo', rec.get('url'), f'{window}: parse error {e}')
            return record(None, rec), None
    body = json.loads(gzip.decompress((OUT / rel).read_bytes()))
    res = body['chart']['result'][0]
    meta = res['meta']
    ts = res.get('timestamp') or []
    q = res['indicators']['quote'][0] if ts else {}
    tz = meta['exchangeTimezoneName']
    df = pd.DataFrame(dict(ts=ts, open=q.get('open', []), high=q.get('high', []), low=q.get('low', []),
                           close=q.get('close', []), volume=q.get('volume', [])))
    df['local_day'] = pd.to_datetime(df.ts, unit='s', utc=True).dt.tz_convert(tz).dt.strftime('%Y-%m-%d')
    df['window'] = window
    if not rec.get('reused_from_disk'):
        rec['rows'] = len(df)
        rec = record(rel, rec)
    return rec, (df, meta)


def yahoo_clock(meta, ticker):
    """Return (kind, close time-of-day str, buffer minutes, rule text) from vendor metadata."""
    tz = meta['exchangeTimezoneName']
    itype = meta.get('instrumentType')
    reg = (meta.get('currentTradingPeriod') or {}).get('regular') or {}
    end = pd.Timestamp(reg['end'], unit='s', tz='UTC').tz_convert(tz) if reg.get('end') else None
    start = pd.Timestamp(reg['start'], unit='s', tz='UTC').tz_convert(tz) if reg.get('start') else None
    full_day = end is not None and start is not None and (end - start) >= pd.Timedelta(hours=23)
    if itype == 'CURRENCY':
        return 'fx', '24:00', 60, f'vendor FX bar dated {tz} calendar day D; close taken as end of that day (24:00 {tz}) + 60 min'
    if itype == 'FUTURE':
        return 'future', '17:00', 60, 'exchange trade date D ends 17:00 ET (CME/NYMEX/COMEX daily close; settlement earlier) + 60 min'
    if full_day:  # DX-Y.NYB: index computed ~24h; empirically the daily close matches the ~17:00 ET level, not 23:00
        return 'index24', '17:00', 60, 'ICE DXY daily close convention 17:00 ET (empirically matched vendor daily close) + 60 min'
    hhmm = end.strftime('%H:%M') if end is not None else '16:00'
    buf = 120 if ticker == '^MOVE' else 30
    return 'session', hhmm, buf, f'vendor regular-session end {hhmm} {tz} on local day D + {buf} min'


# ------------------------------------------------------------------------------------------------------- upstox
UPSTOX_HIST = 'https://api.upstox.com/v3/historical-candle/{key}/days/1/{to}/{frm}'
UPSTOX_INTRA = 'https://api.upstox.com/v3/historical-candle/intraday/{key}/days/1'
UPSTOX_MASTER = 'https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz'
UHDR = {'User-Agent': BROWSER_UA, 'Accept': 'application/json'}


def upstox_master():
    rel = 'sources/upstox/instrument-master-NSE.json.gz'
    rec = cached(rel)
    if rec is None:
        r, rec = http_get(UPSTOX_MASTER, headers={'User-Agent': BROWSER_UA}, timeout=(10, 90))
        rec |= dict(provider='upstox', series='instrument_master_NSE')
        if r is None or r.status_code != 200:
            fail('instrument_master', 'upstox', UPSTOX_MASTER, f"HTTP {rec.get('http_status')} {rec.get('error', '')}")
            record(None, rec)
            return []
        rec['last_modified'] = r.headers.get('Last-Modified')
        put_bytes(rel, r.content)  # already gzip on the wire as a .json.gz asset; saved byte-exact
        rec['saved_form'] = 'byte-exact instrument master (gzip JSON) as served'
        data = json.loads(gzip.decompress(r.content))
        rec['rows'] = len(data)
        record(rel, rec)
        return data
    return json.loads(gzip.decompress((OUT / rel).read_bytes()))


def upstox_fetch(code, key, window, intraday=False):
    first, last = WINDOWS[window]
    suffix = f'__intraday_{POST_FREEZE_LAST}' if intraday else ''
    rel = f'sources/upstox/{window}/{code}{suffix}.json.gz'
    k = quote(key, safe='')
    url = UPSTOX_INTRA.format(key=k) if intraday else UPSTOX_HIST.format(key=k, to=last, frm=first)
    rec = cached(rel)
    if rec is None:
        r, rec = http_get(url, headers=UHDR, timeout=(10, 40))
        rec |= dict(provider='upstox', series=code, instrument_key=key, window=window, requested_first=first, requested_last=last,
                    endpoint='v3 intraday (same-day daily candle)' if intraday else 'v3 historical-candle days/1')
        if r is None or r.status_code != 200:
            fail(code, 'upstox', url, f"{window}{suffix}: HTTP {rec.get('http_status')} {rec.get('error', '')} {(r.text[:200] if r is not None else '')}")
            return record(None, rec), pd.DataFrame()
        try:
            candles = r.json()['data']['candles']
        except (ValueError, KeyError, TypeError) as e:
            fail(code, 'upstox', url, f'{window}{suffix}: parse {e}')
            return record(None, rec | {'parse_error': str(e)}), pd.DataFrame()
        days = [c[0][:10] for c in candles]
        bad = [d for d in days if not (first <= d <= last)]
        if bad:
            rec['out_of_window_days_dropped'] = bad
            payload = json.dumps({'status': 'success', 'data': {'candles': [c for c in candles if first <= c[0][:10] <= last]},
                                  'v28_trim': dict(raw_response_sha256=rec['response_sha256'], removed=bad)}).encode()
            put_bytes(rel, payload, gz=True)
            rec['saved_form'] = 'Upstox JSON trimmed to window (raw sha256 in receipt)'
        else:
            put_bytes(rel, r.content, gz=True)
            rec['saved_form'] = 'raw Upstox JSON response (gzip of exact bytes)'
        rec['rows'] = len(candles) - len(bad)
        rec = record(rel, rec)
    candles = json.loads(gzip.decompress((OUT / rel).read_bytes()))['data']['candles']
    df = pd.DataFrame([c[:7] for c in candles], columns=['ts', 'open', 'high', 'low', 'close', 'volume', 'oi'])
    df['local_day'] = df.ts.str[:10]
    df['window'] = window
    df['source_file'] = rel
    return rec, df


# --------------------------------------------------------------------------------------------------------- fred
def fred_fetch(fid, window):
    first, last = WINDOWS[window]
    rel = f'sources/fred/{window}/{fid}.csv'
    rec = cached(rel)
    if rec is None:
        # FRED tarpits browser-like User-Agents from this host (60-90 s read timeouts); the library default UA
        # (python-requests/<ver>, no personal data) returns promptly.
        r, rec = http_get(FRED_URL, dict(id=fid, cosd=first, coed=last), headers=None, timeout=(10, 60), retries=3, backoff=6)
        rec |= dict(provider='fred', series=fid, window=window, requested_first=first, requested_last=last)
        if r is None or r.status_code != 200 or r.content.lstrip()[:1] == b'<':
            fail('fred_' + fid.lower(), 'fred', rec.get('url'), f"{window}: HTTP {rec.get('http_status')} {rec.get('error', '')}")
            return record(None, rec), pd.DataFrame()
        z = pd.read_csv(BytesIO(r.content))
        d = z.iloc[:, 0].astype(str)
        if not d.between(first, last).all():
            rec['out_of_window_rows'] = int((~d.between(first, last)).sum())
            buf = z[d.between(first, last)].to_csv(index=False).encode()
            put_bytes(rel, buf)
            rec['saved_form'] = 'FRED CSV trimmed to window (raw sha256 in receipt)'
        else:
            put_bytes(rel, r.content)
            rec['saved_form'] = 'raw FRED fredgraph CSV (exact bytes)'
        rec['rows'] = int(d.between(first, last).sum())
        rec['vintage'] = f'current vintage as served on {rec.get("server_date")}'
        rec = record(rel, rec)
    z = pd.read_csv(OUT / rel)
    out = pd.DataFrame(dict(local_day=z.iloc[:, 0].astype(str), close=pd.to_numeric(z.iloc[:, 1], errors='coerce')))
    out['window'] = window
    out['source_file'] = rel
    return rec, out


# ---------------------------------------------------------------------------------------------- availability
def at(day, hhmm, tz):
    d = pd.Timestamp(day)
    if hhmm == '24:00':
        return (d + pd.Timedelta(days=1)).tz_localize(tz)
    h, m = map(int, hhmm.split(':'))
    return (d + pd.Timedelta(hours=h, minutes=m)).tz_localize(tz, ambiguous=False, nonexistent='shift_forward')


def fred_available(day, cls):
    d = pd.Timestamp(day)
    if cls in ('H15', 'NYFED', 'TARGET', 'CBOE'):
        t = d + US_BDAY
    elif cls == 'ICE':
        t = d + 2 * US_BDAY
    elif cls == 'H10':
        monday_next_week = d - pd.Timedelta(days=d.dayofweek) + pd.Timedelta(days=7)
        t = monday_next_week + pd.Timedelta(days=1)
    elif cls == 'EIA':
        t = d + pd.Timedelta(days=7)
        t = t + pd.Timedelta(days=(2 - t.dayofweek) % 7)
    else:
        return None
    return at(t.strftime('%Y-%m-%d'), '18:00', ET)


def eligible(avail, cutoffs, days):
    """First NIFTY session S (date) with S 09:10 IST >= available time."""
    if avail is None or pd.isna(avail):
        return ''
    i = np.searchsorted(cutoffs, pd.Timestamp(avail).tz_convert('UTC').value, side='left')
    return days[i] if i < len(days) else ''


def robust_jumps(close):
    r = np.log(close.astype(float)).diff()
    med = r.median()
    mad = (r - med).abs().median() * 1.4826
    return ((r - med).abs() > 5 * mad) if mad > 0 else pd.Series(False, index=close.index)


# -------------------------------------------------------------------------------------------- prior caches
def old_yahoo():
    found = {}
    for folder, tag in ((V22 / 'sources/yahoo', 'V22 frozen'), (V26W, 'V26 weekly post-freeze')):
        for p in sorted(folder.glob('*.json.gz')):
            b = json.loads(gzip.decompress(p.read_bytes()))
            obs = pd.DataFrame(b.get('observations', []))
            if obs.empty:
                continue
            found.setdefault(b['ticker'], []).append((tag, p, obs[['day', 'close']].rename(columns={'day': 'local_day'})))
    return found


def compare(new, old):
    m = new[['local_day', 'close']].merge(old, on='local_day', suffixes=('', '_old')).dropna()
    if m.empty:
        return 'no overlap'
    d = (m.close - m.close_old).abs()
    rel = (d / m.close_old.abs()).max()
    return f'n_overlap={len(m)} max_abs_close_diff={d.max():.6g} max_rel={rel:.3g}'


# ---------------------------------------------------------------------------------------------------- main
def main():
    started = now()
    print('V28 acquisition started', started, flush=True)
    sess = nifty_sessions_frozen()
    special = set(sess.loc[sess.special_session.astype(str) == 'True', 'day'])

    # --- Upstox master + keys
    master = upstox_master()
    by_key = {x['instrument_key']: x for x in master}
    by_isin = {x.get('isin'): x for x in master if x.get('segment') == 'NSE_EQ' and x.get('isin')}
    old_master = {}
    try:
        old = json.loads(OLD_MASTER.read_text(encoding='utf-8'))
        old_master = {x.get('isin'): x for x in old if isinstance(x, dict) and x.get('segment') == 'NSE_EQ'}
    except (OSError, ValueError):
        pass
    ujobs = []
    uinfo = {}
    for code, name, cat in U_INDEX:
        key = f'NSE_INDEX|{name}'
        if key not in by_key:
            fail(code, 'upstox', UPSTOX_MASTER, f'index name {name!r} not in instrument master')
            uinfo[code] = dict(category=cat, key=None, name=name, missing=True)
            continue
        uinfo[code] = dict(category=cat, key=key, name=name, master=by_key[key])
        ujobs.append((code, key))
    for code, sym, isin in U_ETF:
        x = by_isin.get(isin)
        evidence = ''
        if x is None:
            fail(code, 'upstox', UPSTOX_MASTER, f'ISIN {isin} for {sym} not in instrument master')
            uinfo[code] = dict(category='india_bonds', key=None, name=sym, missing=True)
            continue
        if x.get('trading_symbol') != sym:
            o = old_master.get(isin, {})
            evidence = (f"current master trading_symbol={x.get('trading_symbol')!r}; older master "
                        f"({OLD_MASTER.relative_to(ROOT).as_posix()}) lists same ISIN {isin} exchange_token={o.get('exchange_token')} "
                        f"short_name={o.get('short_name')!r} -> same instrument, renamed symbol")
        uinfo[code] = dict(category='india_bonds', key=x['instrument_key'], name=sym, master=x, evidence=evidence)
        ujobs.append((code, x['instrument_key']))

    # --- fetch everything concurrently (<=6 threads total across providers)
    yres, ures, fres = {}, {}, {}

    def ytask(a):
        item, w = a
        yres[(item[0], w)] = yahoo_fetch(item, w)

    def utask(a):
        code, key, w, intra = a
        ures[(code, w, intra)] = upstox_fetch(code, key, w, intra)

    def ftask(a):
        fid, w = a
        fres[(fid, w)] = fred_fetch(fid, w)

    tasks = [(ftask, (fid, w)) for fid in F for w in WINDOWS]
    tasks += [(ytask, (it, w)) for it in Y for w in WINDOWS]
    tasks += [(utask, (c, k, w, False)) for c, k in ujobs for w in WINDOWS] + [(utask, (c, k, 'post_freeze', True)) for c, k in ujobs]
    fred_tasks = [t for t in tasks if t[0] is ftask]
    other = [t for t in tasks if t[0] is not ftask]
    with ThreadPoolExecutor(max_workers=2) as fx, ThreadPoolExecutor(max_workers=4) as ox:
        futs = [fx.submit(f, a) for f, a in fred_tasks] + [ox.submit(f, a) for f, a in other]
        for i, fu in enumerate(futs, 1):
            fu.result()
            if i % 40 == 0:
                print(f'  {i}/{len(futs)} requests done', flush=True)
    print('downloads finished', now(), flush=True)

    # --- NIFTY session list: V27 frozen sessions + post-freeze sessions from Upstox Nifty 50 candles
    post = pd.concat([ures.get(('nse_nifty_50', 'post_freeze', False), (None, pd.DataFrame()))[1],
                      ures.get(('nse_nifty_50', 'post_freeze', True), (None, pd.DataFrame()))[1]], ignore_index=True)
    post_days = sorted(set(post.local_day)) if not post.empty else []
    days = sorted(set(sess.day) | set(post_days))
    cutoffs = np.array([pd.Timestamp(d + ' 09:10').tz_localize(IST).tz_convert('UTC').value for d in days])
    session_table = pd.DataFrame(dict(session=days, source=['V27 daily-realized-measures' if d <= FREEZE else 'Upstox Nifty 50 daily candles' for d in days],
                                      special_session=[d in special for d in days]))
    write('database/nifty-session-list.csv', session_table)

    rows, inv = [], []
    olds = old_yahoo()
    req_time = pd.Timestamp(now())

    def finish(frame, base):
        frame = frame.sort_values('local_day').reset_index(drop=True)
        frame['available_ist'] = [a.tz_convert(IST).isoformat() if a is not None and not pd.isna(a) else '' for a in frame['_avail']]
        frame['first_eligible_session'] = [eligible(a, cutoffs, days) for a in frame['_avail']]
        frame['close_time_utc'] = [c.tz_convert('UTC').isoformat() if c is not None and not pd.isna(c) else '' for c in frame['_close']]
        for k, v in base.items():
            frame[k] = v
        return frame

    def coverage(frame, extra=None):
        fz = frame[frame.window == 'frozen']
        pf = frame[frame.window == 'post_freeze']
        if frame.empty:
            return dict(first_day='', last_day='', n_frozen=0, n_post_freeze=0, missing_local_weekdays='')
        wd = pd.bdate_range(frame.local_day.min(), frame.local_day.max()).strftime('%Y-%m-%d')
        miss = sorted(set(wd) - set(frame.local_day))
        return dict(first_day=frame.local_day.min(), last_day=frame.local_day.max(), n_frozen=len(fz), n_post_freeze=len(pf),
                    missing_local_weekdays=len(miss), missing_weekday_examples=';'.join(miss[:8]))

    # ---- Yahoo tidy
    for code, ticker, cat, definition, units in Y:
        parts, metas, recs = [], [], []
        for w in WINDOWS:
            rec, got = yres.get((code, w), (None, None))
            recs.append(rec or {})
            if got is not None:
                parts.append(got[0])
                metas.append(got[1])
        base_inv = dict(series=code, category=cat, provider='yahoo', ticker_or_id=ticker, instrument_definition=definition, units=units)
        if not parts or all(p.empty for p in parts):
            inv.append(base_inv | dict(status='failed', failure_reason='; '.join(f"{r.get('window', '')}: HTTP {r.get('http_status')} {r.get('error', '')}" for r in recs)))
            continue
        meta = metas[-1]
        df = pd.concat(parts, ignore_index=True)
        n_raw = len(df)
        df = df.dropna(subset=['close'])
        n_null = n_raw - len(df)
        df = df.sort_values('ts').drop_duplicates(['window', 'local_day'], keep='last')
        tz = meta['exchangeTimezoneName']
        kind, hhmm, buf, rule = yahoo_clock(meta, ticker)
        df['_close'] = [at(d, hhmm, ET if kind in ('future', 'index24') else tz) for d in df.local_day]
        incomplete = df['_close'] > req_time
        n_incomplete = int(incomplete.sum())
        dropped_days = ';'.join(df.loc[incomplete, 'local_day'])
        df = df[~incomplete].copy()
        df['_avail'] = df['_close'] + pd.Timedelta(minutes=buf)
        if ticker.endswith('=F'):
            df['roll_flag'] = robust_jumps(df.set_index('local_day').close).reindex(df.local_day).fillna(False).astype(bool).values
            df['roll_flag'] = df.roll_flag.map({True: 'jump>5robustSD', False: ''})
        else:
            df['roll_flag'] = ''
        zone = ET if kind in ('future', 'index24') else tz
        df = finish(df, dict(series=code, provider='yahoo', ticker_or_id=ticker, local_zone=zone))
        rows.append(df)
        checks = []
        for tag, p, o in olds.get(ticker, []):
            checks.append(f'{tag} {p.relative_to(ROOT).as_posix()}: ' + compare(df, o))
        caveats = []
        if ticker == '^MOVE' and 'MOVE' not in str(meta.get('longName', '')).upper():
            caveats.append(f"identity caveat: Yahoo meta longName={meta.get('longName')!r} does not name the ICE BofA MOVE index; level range "
                           f"{df.close.min():.1f}-{df.close.max():.1f} is MOVE-like but vendor identity is unverified")
        if n_incomplete:
            caveats.append(f'{n_incomplete} in-progress bar(s) dropped (close time after request): {dropped_days}')
        if n_null:
            caveats.append(f'{n_null} vendor rows with null close dropped')
        fz, pf = (df.window == 'frozen').sum(), (df.window == 'post_freeze').sum()
        status = 'ok'
        reason = ''
        if fz < 200:
            status, reason = 'partial', f'only {fz} frozen rows'
        if pf == 0:
            status, reason = 'partial', (reason + '; ' if reason else '') + 'no post-freeze rows'
        if fz + pf == 0:
            status, reason = 'failed', 'vendor served no completed daily bars (HTTP 200, empty history)'
        elif fz + pf < 5:
            status, reason = 'partial', f'vendor served only {fz + pf} daily bar(s); no usable history'
        if caveats and 'identity caveat' in caveats[0]:
            status = 'partial'
            reason = (reason + '; ' if reason else '') + 'vendor identity unverified'
        inv.append(base_inv | coverage(df) | dict(
            currency=meta.get('currency'), local_zone=zone, vendor_long_name=meta.get('longName'), vendor_exchange=meta.get('fullExchangeName'),
            vendor_instrument_type=meta.get('instrumentType'),
            availability_rule=rule + '; first_eligible_session = first NIFTY session S with S 09:10 IST >= available_ist',
            publication_lag=f'vendor daily bar; conservative buffer {buf} min after conventional close',
            revision_status='vendor history may be silently restated; vintage stability measured against prior caches',
            futures_roll_method=('vendor roll, unadjusted; roll dates not disclosed; roll_flag marks |log return - median| > 5 robust SD '
                                 f"({int((df.roll_flag != '').sum())} flagged days)") if ticker.endswith('=F') else '',
            prior_cache_check=' | '.join(checks) if checks else 'no prior cache for this ticker',
            status=status, failure_reason=reason, notes='; '.join(caveats),
            source_files=';'.join(r.get('saved_file') or '' for r in recs)))

    # ---- Upstox tidy
    v13vix = None
    try:
        c = json.loads((V13U / 'india-vix.json').read_text(encoding='utf-8'))['data']['candles']
        v13vix = pd.DataFrame(dict(local_day=[x[0][:10] for x in c], close=[x[4] for x in c]))
    except (OSError, ValueError, KeyError):
        pass
    for code, info in uinfo.items():
        base_inv = dict(series=code, category=info['category'], provider='upstox', ticker_or_id=info.get('key') or info['name'])
        if info.get('missing'):
            inv.append(base_inv | dict(status='failed', failure_reason=f"{info['name']} not found in Upstox NSE instrument master"))
            continue
        parts = [ures.get((code, w, False), (None, pd.DataFrame()))[1] for w in WINDOWS]
        intra = ures.get((code, 'post_freeze', True), (None, pd.DataFrame()))[1]
        df = pd.concat(parts, ignore_index=True)
        if not intra.empty:
            intra = intra[~intra.local_day.isin(df.local_day)]
            df = pd.concat([df, intra], ignore_index=True)
        if df.empty:
            recs = [ures.get((code, w, False), ({}, None))[0] or {} for w in WINDOWS]
            inv.append(base_inv | dict(status='failed', failure_reason='; '.join(f"HTTP {r.get('http_status')} {r.get('error', '')}" for r in recs)))
            continue
        df = df.drop_duplicates(['window', 'local_day'], keep='first')
        is_etf = code.startswith('etf_')
        df['_close'] = [at(d, '23:59', IST) if (d in special or pd.Timestamp(d).dayofweek >= 5 and d not in ('2025-02-01', '2026-02-01'))
                        else at(d, '15:30', IST) for d in df.local_day]
        df['_avail'] = df['_close'] + pd.Timedelta(minutes=30)
        df['roll_flag'] = ''
        df = finish(df.drop(columns=['ts', 'oi', 'source_file']), dict(series=code, provider='upstox', ticker_or_id=info['key'], local_zone=IST))
        rows.append(df)
        m = info.get('master', {})
        miss_sessions = sorted(set(d for d in days) - set(df.local_day))
        notes = []
        if is_etf:
            vol = df.volume.astype(float)
            notes.append(f'thin-trading check: zero-volume days={int((vol == 0).sum())}, median daily volume={vol.median():.0f}, '
                         f'10th pct volume={vol.quantile(.1):.0f}')
            if info.get('evidence'):
                notes.append(info['evidence'])
        if not intra.empty:
            notes.append(f'{POST_FREEZE_LAST} candle from v3 intraday endpoint (historical endpoint excludes the current day)')
        chk = 'no prior cache for this instrument'
        if code == 'nse_india_vix' and v13vix is not None:
            chk = f'V13 {(V13U / "india-vix.json").relative_to(ROOT).as_posix()}: ' + compare(df, v13vix)
        inv.append(base_inv | coverage(df) | dict(
            instrument_definition=f"Upstox {m.get('segment')} {m.get('name')} (trading_symbol={m.get('trading_symbol')}, exchange_token={m.get('exchange_token')}"
                                  + (f", isin={m.get('isin')}" if m.get('isin') else '') + ')',
            units='INR per unit' if is_etf else ('index points (annualised implied vol %)' if code == 'nse_india_vix' else 'index points'),
            currency='INR', local_zone=IST, missing_nse_sessions=len(miss_sessions), missing_nse_session_examples=';'.join(miss_sessions[:8]),
            availability_rule='NSE close 15:30 IST on session D (special/Muhurat sessions: conservative 23:59 IST) + 30 min; first_eligible_session = next NIFTY session',
            publication_lag='exchange close is public in real time; daily candle published by vendor after EOD',
            revision_status='exchange official close; not revised', futures_roll_method='',
            prior_cache_check=chk, status='ok' if (df.window == 'post_freeze').any() and (df.window == 'frozen').sum() > 200 else 'partial',
            failure_reason='' if (df.window == 'frozen').sum() > 200 else f"only {(df.window == 'frozen').sum()} frozen rows",
            notes='; '.join(notes),
            source_files=';'.join(sorted(set(r[0].get('saved_file') or '' for k, r in ures.items() if k[0] == code)))))

    # ---- FRED tidy
    old_fred = {}
    for fid, p in (('DGS10', V8S / 'DGS10.csv'), ('VIXCLS', V8S / 'VIXCLS.csv'), ('VIXCLS', V25F / 'VIXCLS-2026-11-25.csv')):
        try:
            z = pd.read_csv(p)
            old_fred.setdefault(fid, []).append((p, pd.DataFrame(dict(local_day=z.iloc[:, 0].astype(str), close=pd.to_numeric(z.iloc[:, 1], errors='coerce'))).dropna()))
        except OSError:
            pass
    for fid, (cat, definition, units, cur, cls) in F.items():
        code = 'fred_' + fid.lower()
        rr = [fres.get((fid, w), ({}, pd.DataFrame())) for w in WINDOWS]
        base_inv = dict(series=code, category=cat, provider='fred', ticker_or_id=fid, instrument_definition=definition, units=units, currency=cur)
        df = pd.concat([x[1] for x in rr], ignore_index=True)
        if df.empty:
            inv.append(base_inv | dict(status='failed', failure_reason='; '.join(f"{(x[0] or {}).get('window', '')} HTTP {(x[0] or {}).get('http_status')} {(x[0] or {}).get('error', '')}" for x in rr)))
            continue
        n_blank = int(df.close.isna().sum())
        df = df.dropna(subset=['close']).copy()
        rule = FRED_RULES[cls]
        df['_close'] = [at(d, rule['obs'], ET) for d in df.local_day]
        df['_avail'] = [fred_available(d, cls) for d in df.local_day]
        df['open'] = df['high'] = df['low'] = np.nan
        df['volume'] = np.nan
        df['roll_flag'] = ''
        df = finish(df.drop(columns=['source_file']), dict(series=code, provider='fred', ticker_or_id=fid, local_zone=ET))
        rows.append(df)
        checks = [f'{p.relative_to(ROOT).as_posix()}: ' + compare(df, o) for p, o in old_fred.get(fid, [])]
        last_obs = df.local_day.max()
        st, why = 'ok', ''
        if (df.window == 'post_freeze').sum() == 0:
            st, why = 'partial', 'no post-freeze observations published yet (publication lag) or series discontinued'
        if (df.window == 'frozen').sum() < 40:
            st, why = 'partial', f"only {(df.window == 'frozen').sum()} frozen observations"
        inv.append(base_inv | coverage(df) | dict(
            local_zone=ET, availability_rule=rule['rule'] + '; first_eligible_session = first NIFTY session S with S 09:10 IST >= available_ist',
            publication_lag=rule['lag'] + f'; last observation present at download = {last_obs}',
            revision_status=rule['revision'], futures_roll_method='',
            prior_cache_check=' | '.join(checks) if checks else 'no prior cache for this series',
            status=st, failure_reason=why,
            notes=(f'{n_blank} blank (holiday/no-value) FRED rows dropped' if n_blank else '') +
                  ('; research context only - NOT eligible for forecasting' if cls == 'NFCI' else ''),
            source_files=';'.join((x[0] or {}).get('saved_file') or '' for x in rr)))

    cols = ['series', 'provider', 'ticker_or_id', 'window', 'local_day', 'open', 'high', 'low', 'close', 'volume', 'local_zone',
            'close_time_utc', 'available_ist', 'first_eligible_session', 'roll_flag']
    tidy = pd.concat(rows, ignore_index=True)[cols].sort_values(['series', 'local_day']).reset_index(drop=True)
    assert (tidy.local_day >= FIRST).all() and (tidy.local_day <= POST_FREEZE_LAST).all()
    assert ((tidy.window == 'frozen') == (tidy.local_day <= FREEZE)).all()
    write('database/cross-asset-daily.csv', tidy)
    inv_cols = ['series', 'category', 'provider', 'ticker_or_id', 'instrument_definition', 'units', 'currency', 'local_zone', 'first_day', 'last_day',
                'n_frozen', 'n_post_freeze', 'missing_local_weekdays', 'missing_weekday_examples', 'missing_nse_sessions', 'missing_nse_session_examples',
                'availability_rule', 'publication_lag', 'revision_status', 'futures_roll_method', 'prior_cache_check', 'status', 'failure_reason',
                'notes', 'vendor_long_name', 'vendor_exchange', 'vendor_instrument_type', 'source_files']
    inventory = pd.DataFrame(inv).reindex(columns=inv_cols)

    # ---- events
    from . import events_acquire
    ctx = dict(days=days, cutoffs=cutoffs, tidy=tidy, http_get=http_get, put_bytes=put_bytes, record=record, cached=cached,
               fail=fail, at=at, eligible=eligible, browser_ua=BROWSER_UA, V20=V20)
    ev, ev_inv = events_acquire.build(ctx)
    inventory = pd.concat([inventory, pd.DataFrame(ev_inv).reindex(columns=inv_cols)], ignore_index=True)
    write('database/source-inventory.csv', inventory)
    write('database/event-calendar.csv', ev)
    write('database/download-receipts.csv', pd.DataFrame(RECEIPTS).drop(columns=['regular_period'], errors='ignore'))

    summary = dict(
        version='V28', stage='authentic raw cross-asset data layer', run_started_utc=started, run_finished_utc=now(),
        windows=WINDOWS, out=str(OUT.relative_to(ROOT).as_posix()),
        series_counts=inventory.groupby(['category', 'status']).size().reset_index().rename(columns={0: 'n'}).to_dict('records'),
        provider_status=inventory.groupby(['provider', 'status']).size().reset_index().rename(columns={0: 'n'}).to_dict('records'),
        tidy_rows=dict(total=len(tidy), frozen=int((tidy.window == 'frozen').sum()), post_freeze=int((tidy.window == 'post_freeze').sum())),
        nifty_sessions=dict(n=len(days), first=days[0], last=days[-1], post_freeze=post_days,
                            source='V27 database/daily-realized-measures.csv (frozen) + Upstox Nifty 50 daily candles (post-freeze)',
                            v27_sha256=sha(SESSION_FILE)),
        events=ev.groupby(['family', 'value_status']).size().reset_index().rename(columns={0: 'n'}).to_dict('records') if len(ev) else [],
        n_receipts=len(RECEIPTS), failures=FAILURES,
        outputs={k: dict(path=f'database/{k}', sha256=sha(OUT / 'database' / k)) for k in
                 ('cross-asset-daily.csv', 'source-inventory.csv', 'event-calendar.csv', 'nifty-session-list.csv', 'download-receipts.csv')},
        rules=dict(no_pre_2025=True, frozen_post_freeze_separate_files=True, fabricated_values=False,
                   eligibility='first_eligible_session = first NIFTY session S with S 09:10 IST >= available_ist; blank if beyond known sessions or not eligible',
                   fred_user_agent='python-requests default UA (browser UA tarpitted by FRED); no personal data sent'),
        code=dict(acquire=dict(path='research/nifty_forecast_v28/acquire.py', sha256=sha(SRC / 'acquire.py')),
                  events=dict(path='research/nifty_forecast_v28/events_acquire.py', sha256=sha(SRC / 'events_acquire.py'))),
    )
    save('database/acquisition-receipt.json', summary)
    print('tidy rows', len(tidy), 'series', tidy.series.nunique(), 'events', len(ev), 'failures', len(FAILURES), flush=True)
    print(inventory.groupby(['category', 'status']).size().to_string(), flush=True)


if __name__ == '__main__':
    main()
