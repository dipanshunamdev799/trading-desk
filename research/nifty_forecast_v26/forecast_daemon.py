"""Forecast-only local task entrypoint: writes solely to forward_runtime."""
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
os.environ['NIFTY_V26_OPERATIONAL_RUN']=str(ROOT/'artifacts/nifty_forecast_v26/forward_runtime')
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'

if __name__=='__main__':
    from .operational import main
    raise SystemExit(main())
