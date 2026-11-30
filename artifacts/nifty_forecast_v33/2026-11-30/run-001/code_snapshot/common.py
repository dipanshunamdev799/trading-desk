from pathlib import Path
import datetime as dt, hashlib, json
import numpy as np, pandas as pd
pd.options.future.infer_string=False
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v33/2026-11-30/run-001'
def prior(v):
    dates={**{k:'2026-11-24' for k in range(1,15)},**{k:'2026-11-25' for k in range(15,21)},**{k:'2026-11-26' for k in range(21,28)},**{k:'2026-11-30' for k in range(28,33)}}
    p=ROOT/f'artifacts/nifty_forecast_v{v}'/dates[v]/'run-001'
    if not p.exists():
        q=sorted((ROOT/f'artifacts/nifty_forecast_v{v}').glob('*/run-001'));assert q,v;p=q[-1]
    return p
SEED=333011
FIRST='2025-01-01'; FREEZE='2026-11-17'; DEV_END='2025-12-31'
CLOCKS=['previous_1700','previous_1815','0700','0830','0845','0855','0910','0925','1005','1020','1130','1230','1400','1500']
INTRA=CLOCKS[7:]; CORE=['0855','1020','1500','previous_1815']
MIN_TRAIN=40; MAX_TRAIN=252; PENALTIES=[25.,125.]
BARRIERS=[.0025,.005,.0075,.01]
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def stamp(day,hh):return pd.Timestamp(str(day)+' '+hh,tz='Asia/Kolkata').as_unit('ns').value
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(tuple,list,np.ndarray)):return [clean(v) for v in x]
    if isinstance(x,(np.bool_,bool)):return bool(x)
    if isinstance(x,(np.integer,int)):return int(x)
    if isinstance(x,(np.floating,float)):return float(x) if np.isfinite(x) else None
    if isinstance(x,Path):return x.as_posix()
    return x
def target(n):
    if (OUT/'manifest.json').exists():raise RuntimeError('V33 is sealed')
    p=(OUT/n).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(n,x):target(n).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(n,x):x.to_csv(target(n),index=False,compression={'method':'gzip','compresslevel':2} if n.endswith('.gz') else 'infer')
def read(p,**kw):
    # Clock IDs are categorical. Low-memory CSV chunk inference otherwise turns0855 into855
    # before later previous_1815 rows force a mixed column. Apply before any comparisons.
    dtype={'clock':str,'cutoff':str,'day':str,'source_day':str,'train_first':str,'train_last':str}
    dtype.update(kw.pop('dtype',{}));return pd.read_csv(p,float_precision='round_trip',dtype=dtype,**kw)
def md(a):
    if not len(a):return 'No eligible observations.'
    def fmt(v):
      if pd.isna(v):return '—'
      if isinstance(v,(float,np.floating)):return f'{v:.6g}' if 0<abs(v)<1e-5 else f'{v:.6f}'
      return str(v).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(map(str,a.columns))+' |','| '+' | '.join(['---']*len(a.columns))+' |']+['| '+' | '.join(fmt(v) for v in row)+' |' for row in a.itertuples(index=False,name=None)])
def clock_time(c):return c[-4:-2]+':'+c[-2:]
def segment(day):return 'development' if day<=DEV_END else ('confirm_early' if day<'2026-07-01' else 'confirm_late')
