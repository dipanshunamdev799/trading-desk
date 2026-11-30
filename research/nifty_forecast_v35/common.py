from pathlib import Path
import os
import datetime as dt,json,hashlib
import numpy as np,pandas as pd
from research.nifty_forecast_v34.common import prior,clean,sha,md,read,stamp,hh,segment,FIRST,FREEZE,DEV_END
from research.nifty_forecast_v34.fit import fit_many,weights,normalize,design,cells,folds,primary,BASE,GROUPS
from research.nifty_forecast_v34.scoring import metrics
ROOT=Path(__file__).resolve().parents[2]
V34=ROOT/'artifacts/nifty_forecast_v34/2026-11-30/run-001'
V33=ROOT/'artifacts/nifty_forecast_v33/2026-11-30/run-001'
CANONICAL=ROOT/'artifacts/nifty_forecast_v35/2026-11-30/run-001'
OUT=Path(os.environ.get('NIFTY_V35_OUTPUT',str(CANONICAL))).resolve()
assert OUT.is_relative_to(ROOT.resolve()),'V35 reproduction outputs must stay inside this repository'
SEED=353011;CLOCKS=['0925','1020','1230','1400'];HS=[15,30,60,0];N=128
COMP=['compression15','compression60','vol_ratio','bb_width','donchian_width','dwell_band','dist_extrema','opening_range_ratio']
VOL=['log_har','log_duration','time_fraction','log_prefix_rate','hf_logrv','hf_logrv5','hf_logrv21','iv_prev']
FO=['live_oi_pc','live_vol_pc','live_call_hhi','live_put_hhi','live_call_near_share','live_put_near_share','live_strength_call','live_strength_put']
CONTEXT=GROUPS['context'];TECH=['tf5_ema5_slope','tf15_ema5_slope','trend_agreement','tf15_distance20']
MEM=GROUPS['memory_volnorm']
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def target(name):
    if (OUT/'manifest.json').exists():raise RuntimeError('V35 sealed')
    p=(OUT/name).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(name,x):target(name).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(name,x):x.to_csv(target(name),index=False,compression={'method':'gzip','compresslevel':2} if name.endswith('.gz') else 'infer')
def frame():
    from research.nifty_forecast_v34.fit import frame as original
    d=original();extra=read(OUT/'database/additions.csv.gz');d=d.merge(extra,on='case',validate='one_to_one',suffixes=('','_extra'));return d.sort_values('case').reset_index(drop=True)
def score(a,y):
    z=metrics(a,y,False);keep=['mean','actual','crps','mean_ae','pit','cover80','cover90','width80','width90']
    out={k:z[k] for k in keep}
    for level in [80,90]:
      q=np.quantile(a,[(1-level/100)/2,(1+level/100)/2],axis=1);alpha=1-level/100;out[f'interval_score{level}']=q[1]-q[0]+2/alpha*(np.maximum(q[0]-y,0)+np.maximum(y-q[1],0))
    return out
