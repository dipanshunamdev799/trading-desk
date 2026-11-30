from pathlib import Path
import datetime as dt,hashlib,json
import numpy as np,pandas as pd
pd.options.future.infer_string=False
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v34/2026-11-30/run-001'
V33=ROOT/'artifacts/nifty_forecast_v33/2026-11-30/run-001'
from research.nifty_forecast_v33.common import prior,clean,sha,md
FIRST='2025-01-01';FREEZE='2026-11-17';DEV_END='2025-12-31';SEED=343011
CLOCKS=['0925','0940','1005','1020','1100','1130','1230','1330','1400','1430','1500']
HORIZONS=[5,15,30,60,90,120,0] #0=remaining to officialclose; fixed H uses last minuteclose, including at15:30
PRIMARY_CLOCKS=['0925','1020','1230','1400'];PRIMARY_H=[15,30,60,0]
PENALTIES=[25.,125.];MIN_DATES=40;MAX_DATES=252;Q=(np.arange(160)+.5)/160
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def stamp(day,clock):return pd.Timestamp(str(day)+' '+clock,tz='Asia/Kolkata').as_unit('ns').value
def hh(c):return c[:2]+':'+c[2:]
def target(name):
    if (OUT/'manifest.json').exists():raise RuntimeError('V34 is sealed')
    p=(OUT/name).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(name,x):target(name).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(name,x):x.to_csv(target(name),index=False,compression={'method':'gzip','compresslevel':2} if name.endswith('.gz') else 'infer')
def read(p,**kw):
    dtype={'clock':str,'cutoff':str,'day':str,'source_day':str};dtype.update(kw.pop('dtype',{}));return pd.read_csv(p,float_precision='round_trip',dtype=dtype,**kw)
def segment(day):return 'development' if day<=DEV_END else ('confirm_early' if day<'2026-07-01' else 'confirm_late')
