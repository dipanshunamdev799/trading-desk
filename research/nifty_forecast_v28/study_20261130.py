"""V28 new run: fixed protocol, explicit source bounds, no predecessor writes."""
from pathlib import Path
import datetime as dt
import hashlib,json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/nifty_forecast_v28/2026-11-30/run-001'
RAW=ROOT/'artifacts/nifty_forecast_v28/2026-11-26/run-001'
V27=ROOT/'artifacts/nifty_forecast_v27/2026-11-26/run-001'
V27REVIEW=ROOT/'artifacts/nifty_forecast_v27/2026-11-30/run-001'
V26=ROOT/'artifacts/nifty_forecast_v26/2026-11-26/run-001'
V25=ROOT/'artifacts/nifty_forecast_v25/2026-11-26/run-001'
SEED=283011
FIRST='2025-01-01';FREEZE='2026-11-17';LAST='2026-12-31'


def now():return dt.datetime.now(dt.timezone.utc).isoformat()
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
    if (OUT/'manifest.json').exists():raise RuntimeError('V28 run is sealed; use a new versioned output run')
    p=(OUT/name).resolve();assert p.is_relative_to(OUT.resolve());p.parent.mkdir(parents=True,exist_ok=True);return p
def save(name,x):target(name).write_text(json.dumps(clean(x),indent=2,allow_nan=False),encoding='utf-8')
def write(name,t):t.to_csv(target(name),index=False)
def read(name):return json.loads((OUT/name).read_text())
def md(t,digits=6):
    def val(v):
        if isinstance(v,(float,np.floating)):return f'{v:.{digits}f}' if np.isfinite(v) else '—'
        return str(v).replace('|','\\|')
    return '\n'.join(['| '+' | '.join(map(str,t.columns))+' |','|'+'---|'*len(t.columns)]+['| '+' | '.join(val(v) for v in r)+' |' for r in t.itertuples(index=False,name=None)])


HYPOTHESES=[
 ('H01','Energy/currency transmission','Oil and INR changes and their interaction add to common equity/domestic/volatility controls','oil_fx_add, oil_fx_interaction','h5/h21 positive arithmetic return','Brier'),
 ('H02','Rates transmission','US yields/curve and Indian bond-price proxy add beyond equity returns; no claim of direct Indian yield observation','rates_add, rates_interaction','h5/h21 positive arithmetic return','Brier'),
 ('H03','Global risk appetite','Dollar/EM-relative/VIX changes and disagreement add beyond common equity controls','risk_add, risk_interaction','h5/h21 positive arithmetic return','Brier'),
 ('H04','Industrial conditions','Copper/gold and metal-versus-defensive leadership add beyond common controls','growth_add, growth_interaction','h5/h21 positive arithmetic return','Brier'),
 ('H05','Low-dimensional repricing','Past-only principal components improve on additive economic inputs','economic_factor2','h5/h21 positive arithmetic return','Brier'),
 ('H06','Economic event diffusion','First eligible post-release reaction predicts subsequent return beyond initial equity movement','pooled event response; >=12 distinct episodes for forecast fits','h5/h21 from first eligible post-release decision','Brier; event count gate'),
 ('H07','Constituent economic exposure','Dated weights and past fitted economic exposure predict sector/index contributions beyond market','fixed sector/constituent interaction designs','next5 contribution/sector relative return','MSE'),
 ('H08','Transient versus persistent risk','A short-lived risk adjustment improves Gaussian EGARCH without propagating a one-day state for a month','HF/GIFT log variance correction with rho=.5,.8 or past-only AR1; delayed/random/constant controls','original h5/h21 close-to-close RV','monthly RV CRPS'),
 ('H09','Risk information lifetimes','Risk information is concentrated early; cumulative and later incremental risk differ','1,2,3,5,10,15,21; fixed and past-only decay','cumulative and incremental future mean variance','QLIKE'),
 ('H10','Original return laws','Economic sign or location corrections improve protected coherent endpoint laws','sign KL projection; bounded log-location correction','h5/h21 endpoint','Brier/sign, CRPS/location'),
 ('H11','Asymmetric magnitude','Economic disagreement improves conditional magnitude beyond bias/symmetric risk correction','level-ratio, half-shrink, k in [.8,1.25]','h5/h21 arithmetic return','CRPS'),
 ('H12','Coherent component paths','Transient risk paths improve joint endpoint/RV/range/drawdown without changing innovation/donor budget','same 1024 Gaussian paths; monotone per-session scaling; full-persistence and no-leverage controls','h5/h21 OHLC paths','RV CRPS primary; endpoint/range/drawdown secondary')]


def register():
    if (OUT/'registration.json').exists():raise RuntimeError('Preserve registered run')
    prior=[RAW/'database/acquisition-receipt.json',RAW/'database/cross-asset-daily.csv',RAW/'database/source-inventory.csv',RAW/'database/event-calendar.csv',V27/'manifest.json',V27REVIEW/'manifest.json']
    save('registration.json',dict(registered_before_new_features_scores_and_fits_utc=now(),hypotheses=[dict(id=i,name=n,mechanism=m,candidates=c,target=t,primary_metric=p) for i,n,m,c,t,p in HYPOTHESES],count=12,
        verdict_rule=dict(written_before_evaluation=True,meaning='Supported exposed-history research candidate only; never independent validation or automatic promotion.',
          require_all=['Matched valid clocks and >=80% original origins, with fully matured training labels',
                       'Positive gain in later cohort and aggregate; monthly/weekly reported separately',
                       'Primary paired 95% circular-block intervals positive at both 21 and42 session blocks',
                       'Practical aggregate gain >=.002 Brier, .0001 endpoint CRPS, or .0005 annualized RV CRPS',
                       'Representative mechanism-specific39-world refit/reselection rank <=.05 when applicable',
                       'No superiority claim if stronger matched control wins or material data/admissibility gate fails'],
          otherwise='PARTIAL for a positive but insufficient comparison; NOT SUPPORTED for unfavorable primary point loss; UNAVAILABLE when authentic evidence is missing; no forced winner'),
        data_policy=dict(bounds=[FIRST,FREEZE],post_freeze='Separate inventory/outcome/operations only; never added to historical evaluation',
          cutoff='08:55 IST source cutoff,09:10 native issue; full session i risk data never a native predictor for i',
          labels='Original265weekly(173/92),217monthly(141/76),53/11nonoverlap; retained unmodified',
          revisions='Exclude revised macro levels, ICE OAS and NFCI from primary forecasts without vintages; disclose current-vintage sensitivity separately',
          instruments='Indian bond indices/ETFs are bond-price/total-return proxies, not direct yields. Front futures use vendor roll; no claim of clean spot shocks.',
          consensus='No authenticated consensus: all AR/ridge expectation residuals explicitly statistical innovations, not economic surprises'),
        fitting=dict(train='Expanding original matured parent cases, max252; >=40labels else exact parent fallback',
          regularization='Logistic offset parent, ridge10 per coefficient; intercept/slope identity deviations; deduplicate exact columns; location ridge125 with half-shrink and bounded log shift',
          families='Four economic mechanisms, additive and single predefined interaction each, plus2factor; no arbitrary combination search',
          simulation='1024 common-random draws, same historical excursions; transient correction multiplies each daily OHLC increment, preserving common weights and coherence'),
        falsification=dict(worlds=39,blocks=[21,42],controls=['global equities only','domestic prices only','volatility only','bias/slope correction','delay5','5session block shuffled innovations preserving common-market projection','random interaction','random transient','constant persistent state','date-preserving constituent permutations','exact-copy invariance','future-information sentinels'],
          selection='Repeat actual choose-best economic sign arm in each null world; risk worlds separately reselect fixed decay choices',
          caveat='Does not account for cumulative V1–V28 exposure; no pristine holdout'),
        source_hashes={str(p.relative_to(ROOT)):sha(p) for p in prior},orders=0,max_target=LAST))
    target('MISSION.md').write_text(Path(r'C:\Users\dipanshu.namdev\.codex\attachments\5c82938f-bcfe-4842-909d-7a3d93fb49e4\Pasted text.txt').read_text(encoding='utf-8'),encoding='utf-8')
    print('V28 protocol and verdict rule registered before new fits/scores',flush=True)


if __name__=='__main__':register()
