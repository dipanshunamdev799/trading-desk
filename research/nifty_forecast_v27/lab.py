"""Shared data, original targets, chronological eligibility and risk-law scoring for V27.

Native clock: origin session i issued 09:10 IST. Information = official daily data and complete
one-minute measures through session i-1, plus the guarded 08:55 snapshot fields of session i
(iv_prev, vix_level, gift_proxy, expected_gap, foreign_sd). The ORIGINAL target is the protected
future close-to-close realized volatility  rv = sqrt(252/h * sum_{k=i}^{i+h-1} r_k^2).
A training origin j is eligible at origin i only when j+h-1 <= i-1 (label matured 18:00 IST before 08:55).
"""
import functools
import numpy as np, pandas as pd
from scipy.special import ndtri
from .common import *

H = (5, 21)


@functools.lru_cache(None)
def data():
    m = pd.read_csv(OUT / 'database/daily-realized-measures.csv', index_col=0)
    assert len(m) == 466 and m.index.max() == FREEZE
    f = pd.read_csv(V25 / 'database/daily-observations.csv', index_col=0)  # 08:55 snapshot fields not stored in the measure file
    extra = [k for k in ['foreign_sd', 'iv_skew', 'iv_term', 'reaction_mean', 'allEQ_advance', 'FII_index_futures_d21', 'eq500_spread5'] if k not in m]
    return m.join(f[extra])


@functools.lru_cache(None)
def populations():
    b = pd.read_csv(V25 / 'reproduction/benchmark-cases.csv.gz')
    out = {}
    for h, model in [(5, 'V23_distribution'), (21, 'V23_sign')]:
        t = b[b.horizon.eq(h) & b.model.eq(model)].sort_values('day').reset_index(drop=True)
        assert len(t) == {5: 265, 21: 217}[h]
        out[h] = t[['day', 'target', 'cohort', 'issue_ns', 'mature_ns']]
    return out


@functools.lru_cache(None)
def cuts():
    """Canonical V14 high-state cut looked up at the previous completed reference session."""
    return {h: pd.read_csv(V14 / f'thresholds-{h}.csv', index_col=0, float_precision='round_trip') for h in H}


def positions():
    m = data()
    return {d: k for k, d in enumerate(m.index)}


def future_mean(x, i, h):
    return float(np.mean(x[i:i + h]))


def targets(h):
    """Arrays over all sessions: annualized future mean variance for the four labelled targets, anchor."""
    m = data()
    n = len(m)
    r = m.daily_log.to_numpy()
    out = {k: np.full(n, np.nan) for k in ['cc', 'regular', 'overnight', 'tqv', 'anchor']}
    cols = dict(cc=m.daily_sq.to_numpy(), regular=m.rv_5m_ss.to_numpy(), overnight=m.overnight_sq.to_numpy(), tqv=m.tqv_5m.to_numpy())
    for i in range(1, n - h + 1):
        for k, x in cols.items():
            out[k][i] = 252 * np.mean(x[i:i + h])
        if i > h:
            out['anchor'][i] = np.sqrt(252 * np.mean(r[i - h:i] ** 2))
    return out


def train_index(i, h, first=23, window=252):
    """Fully matured training origins for origin i."""
    last = i - h  # j + h - 1 <= i - 1
    return np.arange(max(first, last - window + 1), last + 1)


# ---------------- risk-law scoring (volatility units, annualized) ----------------

def crps_atoms(x, w, y):
    o = np.argsort(x)
    x = np.asarray(x, float)[o]
    w = np.asarray(w, float)[o]
    w = w / w.sum()
    F = np.cumsum(w)
    e1 = float(w @ np.abs(x - y))
    e2 = float(2 * np.sum(w * x * (2 * F - w - 1)))
    return e1 - .5 * e2


def wquantile(x, w, q):
    o = np.argsort(x)
    x = np.asarray(x, float)[o]
    F = np.cumsum(np.asarray(w, float)[o])
    F /= F[-1]
    return np.array([x[min(np.searchsorted(F, qq - 1e-12), len(x) - 1)] for qq in np.atleast_1d(q)])


def score_rv(atoms, weights, actual, anchor, cut, extreme_cut=None):
    """Score a complete predictive law for future annualized close-to-close RV."""
    a = np.asarray(atoms, float)
    w = np.full(len(a), 1 / len(a)) if weights is None else np.asarray(weights, float) / np.sum(weights)
    mean = float(w @ a)
    lo, hi = wquantile(a, w, [.1, .9])
    q = (actual / max(mean, 1e-8)) ** 2
    ev = float(w @ (a * a))
    q2 = actual ** 2 / ev
    row = dict(rv_mean=mean, rv_actual=actual, rv_mae=abs(mean - actual), rv_se=(mean - actual) ** 2, rv_crps=crps_atoms(a, w, actual),
               variance_qlike=q - np.log(q) - 1, variance_qlike_ev=q2 - np.log(q2) - 1, rv_cover80=int(lo <= actual <= hi), rv_width80=hi - lo,
               rv_pit=float(w @ (a < actual) + .5 * w @ (a == actual)))
    ev_defs = dict(expand25=(a >= 1.25 * anchor, actual >= 1.25 * anchor), expand50=(a >= 1.5 * anchor, actual >= 1.5 * anchor),
                   contract20=(a <= .8 * anchor, actual <= .8 * anchor), high_state=(a >= cut, actual >= cut))
    if anchor < cut:
        ev_defs['enter_high'] = (a >= cut, actual >= cut)
    if extreme_cut is not None:
        ev_defs['extreme'] = (a >= extreme_cut, actual >= extreme_cut)
    for k, (pred, truth) in ev_defs.items():
        p = float(w @ pred)
        pc = np.clip(p, 1e-5, 1 - 1e-5)
        row[k + '_p'] = p
        row[k + '_event'] = int(truth)
        row[k + '_brier'] = (p - truth) ** 2
        row[k + '_log_loss'] = float(-np.log(pc if truth else 1 - pc))
    return row


GRID = ndtri((np.arange(1024) + .5) / 1024)


def lognormal_atoms(m, s):
    """RV atoms when log annualized variance ~ N(m, s^2)."""
    return np.sqrt(np.exp(m + s * GRID))


def empirical_atoms(m, resid):
    return np.sqrt(np.exp(m + np.asarray(resid)))


def gamma_atoms(m, s):
    """Gamma law for annualized variance with the lognormal's mean and variance (moment matched)."""
    from scipy.stats import gamma as Gm
    mean = np.exp(m + s * s / 2)
    var = (np.exp(s * s) - 1) * mean * mean
    k = mean * mean / var
    th = var / mean
    return np.sqrt(Gm.ppf((np.arange(1024) + .5) / 1024, k, scale=th))


@functools.lru_cache(None)
def v26_laws():
    """Exact V26 H04 RV laws (1024 equal-weight atoms) for the five matched risk models, keyed (day,h,model)."""
    c = pd.read_csv(V26 / 'transitions/canonical-transition-cases.csv.gz')
    with np.load(V26 / 'transitions/transition-event-support.npz') as z:
        vals = z['values']
    out = {}
    for row in c.itertuples():
        out[(row.day, int(row.horizon), row.model)] = vals[row.event_law]  # (3,1024): rv, firsthalf, lasthalf
    return out, c


V26_MODELS = ['Gaussian_EGARCH', 'Student6_EGARCH', 'Student6_GJR', 'raw_IV_Student6', 'fixed75IV25RMS_Student6']


def case_frame(h):
    """Per-origin metadata: position, actual targets, anchor, canonical cut, cohort."""
    m = data()
    pos = positions()
    t = targets(h)
    pop = populations()[h]
    rows = []
    for c in pop.itertuples():
        i = pos[c.day]
        ref = m.index[i - 1]
        rows.append(dict(day=c.day, i=i, horizon=h, cohort=c.cohort, target=c.target, anchor=t['anchor'][i], cut=float(cuts()[h].at[ref, 'high_risk']),
                         actual_cc=np.sqrt(t['cc'][i]), actual_regular=np.sqrt(t['regular'][i]), actual_overnight=np.sqrt(t['overnight'][i]), actual_tqv=np.sqrt(t['tqv'][i])))
    return pd.DataFrame(rows)
