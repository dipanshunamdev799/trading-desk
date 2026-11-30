from pathlib import Path
import datetime as dt,json,hashlib
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
SRC=Path(__file__).resolve().parent
OUT=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001'
V25=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'
V24=ROOT/'artifacts/nifty_forecast_v24/2026-11-26/run-001'
FIRST,FREEZE,LAST='2025-01-01','2026-11-17','2026-12-31'
SEED=261126
EPS=1e-5
REPORTS=['FORECAST_ONLY_RUNNER','OPERATIONAL_VERIFICATION','FORWARD_RESEARCH_LEDGER','REPRODUCTION_AND_BENCHMARKS','MARKET_PATH_GEOMETRY_DATABASE','SCALE_INDEPENDENT_PATH_INTELLIGENCE','VAR_RANGE_MECHANISM_FORENSICS','VOLATILITY_TRANSITION_INTELLIGENCE','DIRECTIONAL_PERSISTENCE_FORECASTING','JOINT_MARKET_PATH_DISTRIBUTIONS','GEOMETRY_INFORMED_ENDPOINT_FORECASTING','SCHEDULED_MARKET_STRUCTURE_RESEARCH','ROBUST_PATH_PARAMETER_ESTIMATION','VALIDATION_AND_FALSIFICATION','COMPLETE_MODEL_COMPARISON','FINAL_RESEARCH_CONCLUSIONS','NEXT_EXPERIMENTS']
OUT.mkdir(parents=True,exist_ok=True)
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def clean(v):
    if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(x) for x in v]
    if isinstance(v,(float,np.floating)):return float(v) if np.isfinite(v) else None
    if isinstance(v,(bool,np.bool_)):return bool(v)
    if isinstance(v,(int,np.integer)):return int(v)
    if isinstance(v,Path):return str(v)
    return v
def save(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(clean(value),indent=2,allow_nan=False),encoding='utf-8')
def write(name,frame,index=False):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);frame.to_csv(p,index=index)
def read(name,root=OUT):return json.loads((root/name).read_text(encoding='utf-8-sig'))
def root_for(v):return sorted((ROOT/f'artifacts/nifty_forecast_v{v}').glob('*/run-*'))[-1]
def report(number,body):
    p=OUT/('V26_'+REPORTS[number-1]+'.md');p.write_text('# V26 — '+REPORTS[number-1].replace('_',' ').title()+'\n\n'+body.strip()+'\n',encoding='utf-8')
