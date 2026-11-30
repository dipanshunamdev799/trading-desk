"""Chronological log-HAR family for the ORIGINAL future close-to-close RV target (and labelled auxiliaries)."""
import numpy as np, pandas as pd
from .common import *
from .lab import *

FLOOR = 1e-6  # daily variance floor (0.1% daily move) applied before logs


def lag3(x):
    s = pd.Series(np.asarray(x, float))
    return np.column_stack([s.shift(1), s.rolling(5).mean().shift(1), s.rolling(22).mean().shift(1)])


def lg(a):
    return np.log(np.maximum(a, FLOOR))


def slow_level(m):
    """Past-inclusive 22-session mean of daily squared returns (daily-return information only)."""
    return m.daily_sq.rolling(22, min_periods=10).mean().bfill().to_numpy()


SPECIAL_FILL = ['hhi_15m', 'max_share_15m', 'blk_first15', 'blk_first30', 'blk_first60', 'blk_morning', 'blk_afternoon', 'blk_midday', 'blk_last60', 'blk_last30', 'blk_after60']


def features(name, m):
    """Feature matrix X[n,p]; row i uses sessions <= i-1 plus the 08:55 snapshot of session i.
    Time-of-day block measures are undefined on short special sessions; they carry the previous regular session forward."""
    c = lambda k: (m[k].ffill() if k in SPECIAL_FILL else m[k]).to_numpy(float)
    on, rv5, fin = c('overnight_sq'), c('rv_5m_ss'), c('final_sq')
    tqv = on + rv5 + fin
    if name == 'HAR_dailysq':
        return lg(lag3(c('daily_sq')))
    if name == 'HAR_dailysq_IV':
        return np.column_stack([lg(lag3(c('daily_sq'))), lg(c('iv_prev') ** 2 / 252)])
    if name == 'HAR_range':
        return lg(lag3(on + c('parkinson')))
    if name == 'HAR_absgap_regsq':
        return lg(lag3(on + c('regular_sq')))  # daily OHLC decomposition, no minute data
    if name.startswith('HAR_tqv_freq_'):
        col = name.removeprefix('HAR_tqv_freq_')
        return lg(lag3(on + c(col) + fin))
    if name == 'HAR_tqv5':
        return lg(lag3(tqv))
    if name == 'HAR_tqv1':
        return lg(lag3(on + c('rv_1m') + fin))
    if name == 'HAR_rk':
        return lg(lag3(on + c('rk_1m_parzen') + fin))
    if name == 'HAR_intraday_only':
        return lg(lag3(rv5))
    if name == 'HAR_comp':
        return np.column_stack([lg(lag3(on)), lg(lag3(rv5 + fin))])
    if name == 'HAR_RS':
        gap = c('overnight_log')
        D = np.column_stack([pd.Series(c('rs_neg_5m')).shift(1), pd.Series(c('rs_pos_5m')).shift(1),
                             pd.Series(np.where(gap < 0, on, 0) + 1e-7).shift(1), pd.Series(np.where(gap >= 0, on, 0) + 1e-7).shift(1)])
        return np.column_stack([lg(D), lg(lag3(tqv)[:, 1:])])
    if name == 'HAR_RS_sym':  # symmetric control with same parameter count as HAR_RS
        D = np.column_stack([pd.Series(rv5 / 2).shift(1), pd.Series(rv5 / 2).shift(1) * 1.0000001,
                             pd.Series(on / 2 + 1e-7).shift(1), pd.Series(on / 2 + 1e-7).shift(1) * 1.0000001])
        X = np.column_stack([lg(D), lg(lag3(tqv)[:, 1:])])
        return X[:, [0, 2, 4, 5]]
    if name == 'HAR_CJ':
        cont = on + c('bv_5m') + fin
        jmp = c('jump_5m')
        Lc = lag3(cont)
        return np.column_stack([lg(Lc), np.log1p(pd.Series(jmp / np.maximum(cont, FLOOR)).shift(1).to_numpy()),
                                np.log1p(pd.Series(jmp / np.maximum(cont, FLOOR)).rolling(5).mean().shift(1).to_numpy())])
    if name == 'HAR_RQ':
        L = lg(lag3(tqv))
        z = pd.Series(np.sqrt(c('rq_5m')) / np.maximum(rv5, FLOOR)).shift(1).to_numpy()
        return np.column_stack([L, z, L[:, 0] * z])
    if name == 'HAR_tqv5_IV':
        return np.column_stack([lg(lag3(tqv)), lg(c('iv_prev') ** 2 / 252)])
    if name == 'IV_only':
        return lg(c('iv_prev') ** 2 / 252)[:, None]
    if name == 'HAR_tqv5_conc':
        L = lg(lag3(tqv))
        tot = np.maximum(c('rv_1m'), FLOOR)
        extra = np.column_stack([pd.Series(c('hhi_15m')).shift(1), pd.Series(c('blk_first60') / tot).shift(1), pd.Series(c('blk_last60') / tot).shift(1)])
        return np.column_stack([L, extra])
    if name == 'HAR_tqv5_morning':
        L = lg(lag3(tqv))
        tot = np.maximum(c('rv_1m'), FLOOR)
        return np.column_stack([L, pd.Series(c('blk_first60') / tot).rolling(5).mean().shift(1)])
    if name == 'HAR_tqv5_lasthour':
        L = lg(lag3(tqv))
        return np.column_stack([L, lg(pd.Series(c('blk_last60')).shift(1).to_numpy())])
    if name == 'HAR_tqv5_gift':
        g = pd.Series(lg(c('expected_gap') ** 2 + 1e-7))
        g = g.fillna(g.expanding().median().shift(1))  # missing 08:55 GIFT snapshot -> past-only median (5 origins)
        return np.column_stack([lg(lag3(tqv)), g.to_numpy()])
    if name == 'HAR_tqv5_global':
        return np.column_stack([lg(lag3(tqv)), np.log(np.maximum(c('foreign_sd'), 1e-4))])
    if name == 'HAR_tqv5_vix':
        return np.column_stack([lg(lag3(tqv)), lg(c('vix_level') ** 2 / 1e4 / 252)])
    raise KeyError(name)


def ols(X, y):
    A = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    e = y - A @ b
    return b, e


def run_model(name, h, m=None, X=None, ytarget='cc', law_forms=('lognormal',), keep_states=False, cf=None):
    m = data() if m is None else m
    X = features(name, m) if X is None else X
    t = targets(h)
    y = np.log(t[ytarget])
    cf = case_frame(h) if cf is None else cf
    finite = np.isfinite(X).all(axis=1)
    rows, states = [], []
    for c in cf.itertuples():
        i = c.i
        tr = train_index(i, h)
        tr = tr[finite[tr] & np.isfinite(y[tr])]
        if not finite[i] or len(tr) < 40:
            raise ValueError(f'{name}: insufficient features at {c.day}')
        b, e = ols(X[tr], y[tr])
        p = X.shape[1] + 1
        infl = np.sqrt(len(tr) / max(len(tr) - p, 1))
        s = float(e.std(ddof=0) * infl)
        mu = float(b[0] + X[i] @ b[1:])
        actual = getattr(c, 'actual_' + ytarget)
        for form in law_forms:
            atoms = lognormal_atoms(mu, s) if form == 'lognormal' else empirical_atoms(mu, e * infl) if form == 'empirical' else gamma_atoms(mu, s)
            rows.append(dict(day=c.day, horizon=h, cohort=c.cohort, model=name, law_form=form, target=ytarget, n_train=len(tr), log_mean=mu, log_sd=s,
                             **score_rv(atoms, None, actual, c.anchor, c.cut)))
        if keep_states:
            states.append(dict(day=c.day, horizon=h, model=name, coef=b.tolist(), log_sd=s, n_train=len(tr), train_first=int(tr[0]), train_last=int(tr[-1])))
    return pd.DataFrame(rows), states


def component_model(h, m=None, cf=None, keep_states=False):
    """Candidate G: separate HARs for future overnight and future regular-session variance, recombined and
    calibrated to the close-to-close target (absorbs the cross term and close reconciliation)."""
    m = data() if m is None else m
    X = features('HAR_comp', m)
    t = targets(h)
    yon, yreg, ycc = np.log(np.maximum(t['overnight'], 1e-6)), np.log(t['regular'] + 252 * np.mean(m.final_sq)), np.log(t['cc'])
    cf = case_frame(h) if cf is None else cf
    finite = np.isfinite(X).all(axis=1)
    rows, states = [], []
    for c in cf.itertuples():
        i = c.i
        tr = train_index(i, h)
        tr = tr[finite[tr]]
        A = np.column_stack([np.ones(len(tr)), X[tr]])
        bo, eo = ols(X[tr], yon[tr])
        br, er = ols(X[tr], yreg[tr])
        Fo = np.exp(A @ bo + eo.var() / 2)
        Fr = np.exp(A @ br + er.var() / 2)
        F = np.log(Fo + Fr)
        bc, ec = ols(F[:, None], ycc[tr])
        xi = np.r_[1, X[i]]
        Fi = np.log(np.exp(xi @ bo + eo.var() / 2) + np.exp(xi @ br + er.var() / 2))
        mu = float(bc[0] + bc[1] * Fi)
        s = float(ec.std() * np.sqrt(len(tr) / (len(tr) - 2)))
        rows.append(dict(day=c.day, horizon=h, cohort=c.cohort, model='COMP_two_equation', law_form='lognormal', target='cc', n_train=len(tr), log_mean=mu, log_sd=s,
                         share_overnight_forecast=float(np.exp(xi @ bo) / (np.exp(xi @ bo) + np.exp(xi @ br))), **score_rv(lognormal_atoms(mu, s), None, c.actual_cc, c.anchor, c.cut)))
        if keep_states:
            states.append(dict(day=c.day, horizon=h, model='COMP_two_equation', overnight_coef=bo.tolist(), regular_coef=br.tolist(), calibration=bc.tolist(), log_sd=s))
    return pd.DataFrame(rows), states


# ---------------- placebo constructions ----------------
HF_COLS = ['rv_1m', 'rv_2m', 'rv_2m_ss', 'rv_5m', 'rv_5m_ss', 'rv_10m', 'rv_10m_ss', 'rv_15m', 'rv_15m_ss', 'rv_30m', 'rv_30m_ss', 'bv_5m', 'bv_1m', 'medrv_5m',
           'rs_pos_5m', 'rs_neg_5m', 'rq_5m', 'tq_5m', 'rk_1m_parzen', 'jump_5m', 'final_sq', 'blk_first15', 'blk_first30', 'blk_first60', 'blk_morning',
           'blk_afternoon', 'blk_midday', 'blk_last60', 'blk_last30', 'blk_after60']


def block_perm(n, block, rng):
    starts = np.arange(0, n, block)
    order = rng.permutation(len(starts))
    idx = np.concatenate([np.arange(starts[k], min(starts[k] + block, n)) for k in order])
    return idx


def placebo_shuffled(m, seed, block=5):
    """Keep overnight gaps, daily returns and the slow (22d) daily-return variance level; jointly block-permute every
    minute-derived measure's ratio to that slow level. Destroys day-specific intraday information only."""
    rng = np.random.default_rng(seed)
    L = slow_level(m)
    p = block_perm(len(m), block, rng)
    out = m.copy()
    quarticity = {'rq_5m', 'tq_5m'}
    for col in HF_COLS:
        v = m[col].to_numpy(float)
        scale = L * L if col in quarticity else L
        ref = L[p] * L[p] if col in quarticity else L[p]
        out[col] = scale * v[p] / ref
    for k in ['hhi_15m', 'max_share_15m']:
        out[k] = m[k].to_numpy()[p]
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out


def placebo_delayed(m, lag=5):
    out = m.copy()
    for col in HF_COLS + ['hhi_15m', 'max_share_15m']:
        out[col] = m[col].shift(lag).bfill()
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out


def placebo_split(m, seed, block=5):
    """Preserve each session's total (overnight^2 + regular RV) but reassign the overnight/intraday split from another block."""
    rng = np.random.default_rng(seed)
    p = block_perm(len(m), block, rng)
    tot = (m.overnight_sq + m.rv_5m_ss).to_numpy()
    raw = (m.overnight_sq / (m.overnight_sq + m.rv_5m_ss)).to_numpy()
    raw = np.where(np.isfinite(raw), raw, np.nanmedian(raw))  # session 0 has no previous close; its total stays NaN
    share = raw[p]
    out = m.copy()
    out['overnight_sq'] = tot * share
    out['rv_5m_ss'] = tot * (1 - share)
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out


def special_session_sensitivity(m):
    out = m.copy()
    sp = out.special_session.astype(bool).to_numpy()
    for col in HF_COLS + ['overnight_sq']:
        v = out[col].to_numpy(float).copy()
        for k in np.flatnonzero(sp):
            v[k] = v[k - 1]
        out[col] = v
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out


def missing_bar_sensitivity(m):
    out = m.copy()
    bad = out.missing_minutes.to_numpy() > 0
    for col in HF_COLS:
        v = out[col].to_numpy(float).copy()
        v[bad] = np.nan
        out[col] = pd.Series(v).interpolate().to_numpy()
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out


def budget_sensitivity(m):
    """As-announced calendar variant: treat 2025-02-01 special Budget session as absent (its returns folded into the next session)."""
    out = m.copy()
    k = out.index.get_loc('2025-02-01')
    for col in HF_COLS:
        v = out[col].to_numpy(float).copy()
        v[k + 1] = v[k] + v[k + 1]
        v[k] = v[k - 1]
        out[col] = v
    out['tqv_5m'] = out.overnight_sq + out.rv_5m_ss + out.final_sq
    return out
