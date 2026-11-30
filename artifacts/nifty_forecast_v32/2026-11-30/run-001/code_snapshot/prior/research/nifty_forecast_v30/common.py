from pathlib import Path
import datetime as dt, hashlib, json
import numpy as np
import pandas as pd

# pandas3 mixed numeric/text CSV chunks can produce Arrow string equality/hash
# disagreement after a chunk boundary. Preserve literal Python string semantics.
pd.options.future.infer_string=False

def read_csv(path,*args,**kwargs):
    # Mixed parser chunks can leave1020 as int in one chunk and str in another.
    # Turning off Arrow inference alone does not force literal clock text.
    dtype=kwargs.get('dtype')
    if dtype is None or isinstance(dtype,dict):
        kwargs['dtype']={'clock':str,'cutoff':str,**(dtype or {})}
    return pd.read_csv(path,*args,**kwargs)

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v30/2026-11-30/run-001'
V23=ROOT/'artifacts/nifty_forecast_v23/2026-11-26/run-001'
V25=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'
V26=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001'
V27=ROOT/'artifacts/nifty_forecast_v27/2026-11-26/run-001'
V28=ROOT/'artifacts/nifty_forecast_v28/2026-11-30/run-001'
SEED=303011
CLOCKS=['previous_1700','preauction_0855','0925','1020','1230','1500']
LATE=CLOCKS[2:]
HORIZONS=[1,2,3,5,10,15,21]
def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
    if isinstance(x,(bool,np.bool_)):return bool(x)
    if isinstance(x,(int,np.integer)):return int(x)
    if isinstance(x,(float,np.floating)):return float(x) if np.isfinite(x) else None
    if isinstance(x,Path):return str(x)
    return x
def target(name):
    if (OUT/'manifest.json').exists():raise RuntimeError('Sealed V30 run; use a new run')
    p=(OUT/name).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(n,x):target(n).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(n,x):x.to_csv(target(n),index=False)
def md(x,d=6):
    def fmt(v):return (f'{v:.{d}f}' if np.isfinite(v) else '—') if isinstance(v,(float,np.floating)) else str(v).replace('|',' / ')
    return '\n'.join(['| '+' | '.join(x.columns)+' |','|'+'---|'*len(x.columns)]+['| '+' | '.join(map(fmt,r))+' |' for r in x.itertuples(index=False,name=None)])
def stamp(day,hm):return pd.Timestamp(day+' '+hm,tz='Asia/Kolkata').value

V29=ROOT/'artifacts/nifty_forecast_v29/2026-11-30/run-001'
