"""Frozen V24 experiment contract; all writes stay in V24."""
from pathlib import Path
import argparse
import hashlib
import json
import datetime as dt

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent
OUT = ROOT / 'artifacts/nifty_forecast_v24/2026-11-26/run-001'
V23 = ROOT / 'artifacts/nifty_forecast_v23/2026-11-26/run-001'
V22 = ROOT / 'artifacts/nifty_forecast_v22/2026-11-26/run-001'
V21 = ROOT / 'artifacts/nifty_forecast_v21/2026-11-25/run-001'
FIRST, FREEZE, LAST = '2025-01-01', '2026-11-17', '2026-12-31'
SEED = 241126
EPS = 1e-5
HORIZONS = (5, 21)
REPORTS = ('REPRODUCTION_AND_BENCHMARK_AUDIT','DIRECTIONAL_PROBABILITY_FORENSICS','CAUSAL_PROBABILITY_CALIBRATION',
 'DATE_SPECIFIC_DIRECTIONAL_INFORMATION','CONDITIONAL_RETURN_SHAPES','SIGN_AND_MAGNITUDE_INTELLIGENCE',
 'MINIMUM_DISTORTION_DISTRIBUTION_CORRECTION','THRESHOLD_PROBABILITY_INTELLIGENCE','ASYMMETRIC_RETURN_AND_TAIL_INTELLIGENCE',
 'PROBABILITY_ESTIMATION_UNCERTAINTY','MULTIHORIZON_PROBABILITY_CALIBRATION','COHERENT_PATH_PROBABILITY_CALIBRATION',
 'ORIGINAL_HORIZON_FORECASTING','MONTHLY_DISCOVERY_FALSIFICATION','NATIVE_FORECAST_DEPENDENCY_GRAPH','FORECAST_PIPELINE_REPAIR',
 'FORECAST_PIPELINE_VERIFICATION','FORWARD_RESEARCH_LEDGER','HYPOTHESIS_REGISTRY','COMPLETE_MODEL_COMPARISON',
 'VALIDATION_AND_FALSIFICATION','FINAL_RESEARCH_CONCLUSIONS','NEXT_EXPERIMENTS')

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(path):
    with Path(path).open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()

def save(name, value):
    path=OUT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,default=str,allow_nan=False),encoding='utf-8')

def read(name, root=OUT):
    return json.loads((root/name).read_text(encoding='utf-8-sig'))

def write(name, frame):
    path=OUT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    frame.to_csv(path,index=False)

def register():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'registration.json').exists():
        return
    brief=Path(r'C:\Users\dipanshu.namdev\.codex\attachments\9e4be6da-ba4b-47be-bf8b-4d942f6b48ec\Pasted text.txt')
    (OUT/'MISSION.md').write_bytes(brief.read_bytes())
    designs=[
      ('H01','Causal probability bias','Base rates, beta shrinkage and intercept/slope calibration','Original Brier; CRPS separate','Neutral, unchanged parent, fixed shrinkage; full-sample correction diagnostic only','10 fixed controls; no hyperparameter optimization'),
      ('H02','Date-specific resolution','Low-dimensional conditional probability updates','Brier and discrimination','Intercept-only, delayed shape corrections, persistent random and blocked corrections','One family with at most 6 conditional inputs and three fixed controls'),
      ('H03','Conditional empirical shapes','Mature return/residual shapes under explicit moment or quantile mapping','CRPS; sign Brier separate','Symmetric, Gaussian, Student-t, unconditional, random donor and delayed donor','At most 12 shape mechanisms, two mapping constraints'),
      ('H04','Sign and magnitude','Separate causal sign mass and eligible magnitude shapes','CRPS and magnitude MAE','V23 sign mass, original conditional magnitudes, IV/GJR anchors','Six complete-law constructions per horizon'),
      ('H05','Minimum distortion','Sign KL projection and constrained exponential tilting','Brier/CRPS with constraint error','Original law, location shift, fixed mixtures; explicit infeasibility','Three reweighting mechanisms; no fabricated support'),
      ('H06','Threshold calibration','Monotone event probabilities on fixed and origin-scaled thresholds','Mean threshold Brier and CRPS','Parent and empirical bin-mass shrinkage; two tail/interpolation assumptions','Seven fixed thresholds per horizon; one regularized map'),
      ('H07','Probability uncertainty','Parameter averaging and conservative shrinkage','Brier and log loss','Fixed shrinkage and intercept-only calibration','32 block-refitted calibrators at each eligible refit; one uncertainty rule'),
      ('H08','Horizon calibration','Independent versus shared horizon calibration','Brier on six marginal horizons','Separate horizon fits, neutral and fixed-shape path marginals','1/3/5/10/15/21 sessions; original 5/21 primary; no independence claim'),
      ('H09','Complete path calibration','Reweight full OHLC paths by an eligible endpoint sign correction','Endpoint and range CRPS; RV/drawdown/touch separate','Original path weights, half correction and simple endpoint controls','Three fixed path generators; 1024 common-random draws; preserve full recipes and sampled paths'),
      ('H10','Shape-discovery falsification','Past-only shape selection and sign reweighting under blocked state nulls','Selected Brier gain against parent and causal calibrator','Earlier/later, favorable-block deletion, training-episode deletion, phases and equal complexity random corrections','39 representative refit/reselection replicates; bounded family, not cumulative V1-V24 adjustment'),
    ]
    keys=['id','mechanism','experiment','primary_metric','negative_controls','budget']
    save('registration.json',dict(registered_at_utc=now(),seed=SEED,historical_bounds=[FIRST,FREEZE],maximum_target=LAST,
      source_commit='d038f744028d656d0c179ffb717ed9eda76e1d6a',hypotheses=[dict(zip(keys,r),cutoff='Native 09:10, inputs by 08:55; path lane 08:55. Every training outcome must end before the applicable issue.',parent='Protected V21 positioning monthly; V23/V22 protected native weekly, separate same-clock risk parents.') for r in designs],
      numeric_policy=dict(probability_clip=EPS,calibration_training='At most 126 earlier matured forecast cases, minimum 30; fallback unchanged parent.',logistic_penalty='Mean-loss L2 penalties: intercept 0.10, slope deviation from one 0.50, standardized conditional effects 1.0; no retrospective selection.',base_rate='Only matured 2025+ market outcomes, Beta(10,10) prior, rolling window 126, dependence controls nonoverlap phases.',zero_mass='Preserve original zero mass in sign projection; p is unconditional positive mass. Explicit infeasibility if requested sign mass cannot be supported. Document any fallback mixture separately.'),
      uncertainty=dict(blocks=[21,42],replicates=999,family='Maximum absolute centered error over the frozen new family separately by metric/horizon/reference; research-exposed outcomes remain exposed.'),
      operations=dict(today_0910='Missed before V24 began; no backdated issue.',pipeline='Historical replay then separately labelled current-data dry-run; issue only after exact model and causal source checks.',trade_execution=False)))
    print('Registered 10 V24 primary hypotheses before fitting.',flush=True)

if __name__=='__main__':
    register()
