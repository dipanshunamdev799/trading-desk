from research.nifty_forecast_v31.common import ROOT,V23,V25,V26,V27,V28,V29,V30,read_csv,now,sha,clean,md,stamp
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
V31=ROOT/'artifacts/nifty_forecast_v31/2026-11-30/run-001'
OUT=ROOT/'artifacts/nifty_forecast_v32/2026-11-30/run-001'
SEED=323011
CELLS=[('Gaussian_EGARCH','1500'),('raw_IV','1500'),('refreshed_Gaussian','1815'),('raw_IV','1815')]
H=[5,21]
def target(n):
 if (OUT/'manifest.json').exists():raise RuntimeError('Sealed V32')
 p=(OUT/n).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(n,x):target(n).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(n,x):x.to_csv(target(n),index=False,compression={'method':'gzip','compresslevel':2} if n.endswith('.gz') else 'infer')
