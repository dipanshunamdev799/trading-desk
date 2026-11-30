"""V28 shared paths and helpers. Every predecessor artifact is opened read-only."""
from pathlib import Path
import datetime as dt, json, hashlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent
OUT = ROOT / 'artifacts/nifty_forecast_v28/2026-11-26/run-001'
V26 = ROOT / 'artifacts/nifty_forecast_v26/2026-11-26/run-001'
V25 = ROOT / 'artifacts/nifty_forecast_v25/2026-11-26/run-001'
V27 = ROOT / 'artifacts/nifty_forecast_v27/2026-11-26/run-001'
V14 = ROOT / 'artifacts/nifty_forecast_v14/2026-11-25/run-001'
FIRST, FREEZE, LAST = '2025-01-01', '2026-11-17', '2026-12-31'
POST_FREEZE_LAST = '2026-11-26'
SEED = 281126
NORMAL_ABS = float(np.sqrt(2 / np.pi))
STUDENT6_ABS = 0.75  # E|T6| * sqrt(4/6) exactly 0.75 for unit-variance Student-t(6)
OUT.mkdir(parents=True, exist_ok=True)

REPORTS = ['REPRODUCTION_AND_PRIOR_RESEARCH_AUDIT', 'CROSS_ASSET_ECONOMIC_DATABASE', 'ECONOMIC_SHOCK_AND_EXPECTATION_DATABASE',
           'INDIA_SPECIFIC_ECONOMIC_TRANSMISSION', 'CROSS_ASSET_EXPECTATION_REPRICING', 'ECONOMIC_EVENT_INFORMATION_DIFFUSION',
           'CONSTITUENT_ECONOMIC_EXPOSURES', 'TRANSIENT_AND_PERSISTENT_RISK', 'VOLATILITY_INFORMATION_LIFETIMES',
           'CROSS_ASSET_NIFTY_FORECASTING', 'CROSS_ASSET_AND_COMPONENT_RISK_PATHS', 'VALIDATION_AND_FALSIFICATION',
           'OPERATIONAL_STATUS', 'FORWARD_RESEARCH_LEDGER', 'COMPLETE_MODEL_COMPARISON', 'FINAL_RESEARCH_CONCLUSIONS', 'NEXT_EXPERIMENTS']


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def clean(v):
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [clean(x) for x in v]
    if isinstance(v, (float, np.floating)):
        return float(v) if np.isfinite(v) else None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, Path):
        return str(v)
    return v


def guard(p):
    p = Path(p).resolve()
    assert p.is_relative_to(OUT.resolve()), f'V28 writer escaped its run directory: {p}'
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def save(name, value):
    guard(OUT / name).write_text(json.dumps(clean(value), indent=2, allow_nan=False), encoding='utf-8')


def write(name, frame, index=False):
    frame.to_csv(guard(OUT / name), index=index)


def read(name, root=OUT):
    return json.loads((root / name).read_text(encoding='utf-8-sig'))


def report(number, body):
    name = REPORTS[number - 1]
    p = guard(OUT / f'V28_{name}.md')
    p.write_text('# V28 — ' + name.replace('_', ' ').title() + '\n\n' + body.strip() + '\n', encoding='utf-8')
    return p


def md(frame, digits=6):
    def fmt(x):
        if isinstance(x, (float, np.floating)):
            return '—' if not np.isfinite(x) else f'{x:.{digits}f}'
        return str(x)
    cols = list(frame.columns)
    lines = ['| ' + ' | '.join(map(str, cols)) + ' |', '|' + '---|' * len(cols)]
    for row in frame.itertuples(index=False, name=None):
        lines.append('| ' + ' | '.join(fmt(x) for x in row) + ' |')
    return '\n'.join(lines) + '\n'


def block_intervals(diff, block, seed, reps=999):
    """Circular block bootstrap of the mean of a paired loss difference (reference minus candidate).
    Positive mean = candidate better. Returns point, 95% percentile interval, SE."""
    a = np.asarray(diff, float)
    a = a[np.isfinite(a)]
    n = len(a)
    rng = np.random.default_rng(seed)
    starts = rng.integers(n, size=(reps, int(np.ceil(n / block))))
    ix = ((starts[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(reps, -1)[:, :n]
    boots = a[ix].mean(axis=1)
    return dict(gain=float(a.mean()), lower=float(np.quantile(boots, .025)), upper=float(np.quantile(boots, .975)),
                se=float(boots.std(ddof=1)), n=n, block=block)
