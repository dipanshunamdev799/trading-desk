"""V25-only output and provenance utilities; predecessor files are read-only."""
from pathlib import Path
import json,hashlib,datetime as dt,os
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[3]
SRC=Path(__file__).resolve().parent
_runtime=os.environ.get('NIFTY_V26_OPERATIONAL_RUN')
if _runtime and not Path(_runtime).resolve().is_relative_to((ROOT/'artifacts/nifty_forecast_v26/forward_runtime').resolve()):raise ValueError('Invalidoperationalruntimeroot')
OUT=(Path(_runtime).resolve() if _runtime else ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001')/'operations'
V24=ROOT/'artifacts/nifty_forecast_v24/2026-11-26/run-001'
V23=ROOT/'artifacts/nifty_forecast_v23/2026-11-26/run-001'
V22=ROOT/'artifacts/nifty_forecast_v22/2026-11-26/run-001'
FIRST,FREEZE,LAST='2025-01-01','2026-11-17','2026-12-31'
SEED=251126
EPS=1e-5
REPORTS=('REPRODUCTION_AND_PRIOR_MODEL_FORENSICS','DAILY_RETURN_INNOVATION_DATABASE','RETURN_INNOVATION_STRUCTURE','DYNAMIC_CONDITIONAL_DISTRIBUTIONS','PERSISTENT_STATE_AND_TEMPORARY_SHOCKS','DAILY_LEARNING_AND_SAMPLE_EFFICIENCY','MULTI_SESSION_DISTRIBUTION_GENERATION','DIRECT_VERSUS_ITERATED_FORECASTING','PREDICTABILITY_DECAY_AND_ERROR_ACCUMULATION','COHERENT_DYNAMIC_MARKET_PATHS','PARAMETER_UNCERTAINTY_PROPAGATION','SYNTHETIC_MECHANISM_EXPERIMENTS','VALIDATION_AND_FALSIFICATION','NATIVE_PIPELINE_REPAIR','DATE_GENERALIZATION','NATIVE_PIPELINE_VERIFICATION','FORWARD_RESEARCH_LEDGER','COMPLETE_MODEL_COMPARISON','FINAL_RESEARCH_CONCLUSIONS','NEXT_EXPERIMENTS')
OUT.mkdir(parents=True,exist_ok=True)
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,allow_nan=False,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else str(v)),encoding='utf-8')
def read(name,root=OUT):return json.loads((root/name).read_text(encoding='utf-8-sig'))
def write(name,frame,index=False):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);frame.to_csv(p,index=index)
def root_for(v):return sorted((ROOT/f'artifacts/nifty_forecast_v{v}').glob('*/run-*'))[-1]
