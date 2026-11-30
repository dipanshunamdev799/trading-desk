"""Read-only table helpers shared by the V27 report writer."""
import functools
import numpy as np, pandas as pd
from .common import *


@functools.lru_cache(None)
def T(name):
    p = OUT / name
    return pd.read_csv(p) if p.suffix in ('.csv', '.gz') else read(name)


def board(h, models=None, cols=('rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier')):
    b = T('validation/risk-leaderboard.csv')
    b = b[b.horizon == h]
    if models is not None:
        b = b.set_index('model').reindex(models).reset_index()
    return b[['model', 'n', *cols]]


def val(h, model, metric):
    b = T('validation/risk-leaderboard.csv')
    r = b[(b.horizon == h) & (b.model == model)]
    return float(r[metric].iloc[0]) if len(r) else np.nan


def pint(h, ref, model, metric):
    p = T('validation/risk-paired-intervals.csv')
    r = p[(p.horizon == h) & (p.reference == ref) & (p.model == model) & (p.metric == metric)]
    if not len(r):
        return None
    r = r.iloc[0]
    return dict(gain=r.gain, lo21=r.lower_b21, hi21=r.upper_b21, lo42=r.lower_b42, hi42=r.upper_b42)


def ci_text(h, ref, model, metric, d=6):
    r = pint(h, ref, model, metric)
    if r is None:
        return 'n/a'
    return f"{r['gain']:+.{d}f} [{r['lo21']:+.{d}f}, {r['hi21']:+.{d}f}]"


def interval_table(h, ref, models, metrics=('rv_crps', 'variance_qlike', 'rv_mae', 'expand25_brier')):
    rows = []
    for m in models:
        row = dict(model=m)
        for k in metrics:
            r = pint(h, ref, m, k)
            row[k + ' gain [b21 95%]'] = '—' if r is None else f"{r['gain']:+.5f} [{r['lo21']:+.5f}, {r['hi21']:+.5f}]"
        rows.append(row)
    return pd.DataFrame(rows)


def stab(h, ref, model, metric):
    s = T('validation/risk-stability.csv')
    r = s[(s.horizon == h) & (s.reference == ref) & (s.model == model) & (s.metric == metric)]
    return r.iloc[0] if len(r) else None


def f(x, d=6):
    return '—' if x is None or (isinstance(x, float) and not np.isfinite(x)) else f'{x:.{d}f}'
