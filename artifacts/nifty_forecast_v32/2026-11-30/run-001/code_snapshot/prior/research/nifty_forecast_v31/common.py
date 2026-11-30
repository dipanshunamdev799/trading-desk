from research.nifty_forecast_v30.common import ROOT, V23, V25, V26, V27, V28, V29, read_csv, now, sha, clean, md, stamp
from pathlib import Path
import numpy as np
import pandas as pd
import json, hashlib
V30=ROOT/'artifacts/nifty_forecast_v30/2026-11-30/run-001'
OUT=ROOT/'artifacts/nifty_forecast_v31/2026-11-30/run-001'
SEED=313011
HORIZONS=[1,2,3,5,10,21]
PRIMARY=[5,21]
CLOCKS=['1500','1815']
def target(n):
    if (OUT/'manifest.json').exists():raise RuntimeError('Sealed V31; use separate run')
    p=(OUT/n).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(n,x):target(n).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(n,x):x.to_csv(target(n),index=False)
