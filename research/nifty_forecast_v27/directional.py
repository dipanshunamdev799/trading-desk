"""Phase 10: asymmetric realized-risk information for the ORIGINAL weekly/monthly endpoint targets.

(A) Direction: chronological penalized logistic recalibration of the exact V23 parent probability,
    logit p' = a + b logit p + c f, ridge-shrunk toward the parent (a=0, b=1, c=0), refit at every origin on
    earlier origins of the same population whose targets matured before the origin. The new law is the exact
    sign-KL projection of the parent law (within-sign shapes preserved) so Brier and CRPS refer to one law.
(B) Magnitude/asymmetry: sign-preserving scaling of parent atoms (negative atoms by k-, positive by k+),
    log k = a + b f, fitted on matured earlier outcomes by least squares of log(|y| / E[|X| | sign]).
    Direction probabilities are unchanged by construction; only conditional magnitude/asymmetry moves.
Features use information through the previous completed session only (and the origin's 08:55 IV snapshot).
"""
import numpy as np, pandas as pd
from scipy.special import expit, logit
from .common import *
from .lab import data, populations
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import sign_projection, score

PARENTS = {5: 'V23_direction', 21: 'V23_sign'}
MAG_PARENTS = {5: 'V25_direct75_VAR25', 21: 'V24_StudentGJR_sign_path'}
ASYM = ['asym5', 'asym1', 'on_imbalance5', 'rv_iv_surprise', 'cont_change', 'jump_change', 'concentration5', 'finance_x_asym5', 'downside_share_gap5']
CONTROLS = ['total_risk5', 'daily_rv5']


def features(m):
    s = lambda k, w: m[k].rolling(w).mean().shift(1)
    f = pd.DataFrame(index=m.index)
    neg5, pos5 = s('rs_neg_5m', 5), s('rs_pos_5m', 5)
    f['asym5'] = (neg5 - pos5) / (neg5 + pos5)
    f['asym1'] = ((m.rs_neg_5m - m.rs_pos_5m) / (m.rs_neg_5m + m.rs_pos_5m)).shift(1)
    f['on_imbalance5'] = np.log(s('overnight_sq', 5) / s('rv_5m_ss', 5))
    f['rv_iv_surprise'] = np.log(252 * s('tqv_5m', 5) / (m.iv_prev ** 2))
    f['cont_change'] = np.log(s('bv_5m', 5) / s('bv_5m', 22))
    f['jump_change'] = (m.jump_5m / m.rv_5m_ss).rolling(5).mean().shift(1) - (m.jump_5m / m.rv_5m_ss).rolling(22).mean().shift(1)
    f['concentration5'] = s('hhi_15m', 5)
    f['finance_x_asym5'] = m.domestic_rotation_finance * f.asym5
    gapneg = (m.overnight_sq * (m.overnight_log < 0)).rolling(5).mean().shift(1)
    f['downside_share_gap5'] = (neg5 + gapneg) / (s('tqv_5m', 5))
    f['total_risk5'] = np.log(s('tqv_5m', 5))
    f['daily_rv5'] = np.log(s('daily_sq', 5).clip(lower=1e-8))
    f['down_level5'] = np.log(neg5 + gapneg + 1e-8)
    f['up_level5'] = np.log(pos5 + (m.overnight_sq * (m.overnight_log >= 0)).rolling(5).mean().shift(1) + 1e-8)
    return f


def fit_logit(Z, y, offset, lam=2.):
    """Penalized IRLS: eta = offset + Z theta, theta shrunk to 0 (i.e. toward the parent probability)."""
    n, k = Z.shape
    th = np.zeros(k)
    pen = np.full(k, lam)
    for _ in range(50):
        eta = offset + Z @ th
        p = expit(eta)
        W = p * (1 - p) + 1e-9
        g = Z.T @ (y - p) - pen * th
        Hm = (Z * W[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(Hm, g)
        th += step
        if np.max(np.abs(step)) < 1e-9:
            break
    return th


def load_parent(h, model):
    e = pd.read_csv(V26 / 'reproduction/endpoint-cases.csv.gz')
    e = e[e.horizon.eq(h) & e.model.eq(model)].sort_values('day').reset_index(drop=True)
    z = np.load(V26 / 'reproduction/endpoint-laws.npz')
    a, w, o = z['atoms'], z['weights'], z['offsets']
    laws = [Law(a[o[k]:o[k + 1]], w[o[k]:o[k + 1]]) for k in e.law]
    return e, laws


def direction_run(h, F, arms, shuffle_seed=None, delay=0):
    e, laws = load_parent(h, PARENTS[h])
    m = data()
    pos = np.array([m.index.get_loc(d) for d in e.day])
    y = (e.actual > 0).to_numpy(float)
    lp = logit(np.clip(e.p.to_numpy(), 1e-4, 1 - 1e-4))
    out = []
    for arm in arms:
        if arm in ('parent',):
            fx = None
        elif arm == 'bias_only':
            fx = None
        else:
            col = F[arm].reindex(e.day).to_numpy(float)
            if delay:
                col = F[arm].shift(delay).reindex(e.day).to_numpy(float)
            if shuffle_seed is not None:
                rng = np.random.default_rng(shuffle_seed)
                blocks = [np.arange(s, min(s + h, len(col))) for s in range(0, len(col), h)]
                col = np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
                col = F[arm].reindex(e.day).to_numpy(float)[col]
            fx = col
        for k in range(len(e)):
            tr = np.flatnonzero(pos + h - 1 <= pos[k] - 1)
            p0 = float(e.p.iloc[k])
            p1 = p0
            if arm != 'parent' and len(tr) >= 40:
                if arm == 'bias_only':
                    th = fit_logit(np.ones((len(tr), 1)), y[tr], lp[tr])
                    p1 = float(expit(lp[k] + th[0]))
                else:
                    ok = np.isfinite(fx[tr])
                    tt = tr[ok]
                    mu, sd = fx[tt].mean(), fx[tt].std() + 1e-12
                    Z = np.c_[np.ones(len(tt)), lp[tt], (fx[tt] - mu) / sd]
                    th = fit_logit(Z, y[tt], lp[tt])
                    zk = (fx[k] - mu) / sd if np.isfinite(fx[k]) else 0.
                    p1 = float(expit(lp[k] + th[0] + th[1] * lp[k] + th[2] * zk))
            law, note = sign_projection(laws[k], p1) if abs(p1 - p0) > 1e-12 else (laws[k], 'parent')
            sc = score(law, float(e.actual.iloc[k]), h)
            out.append(dict(day=e.day.iloc[k], horizon=h, cohort=e.cohort.iloc[k], arm=arm, delay=delay, shuffle_seed=shuffle_seed, p_parent=p0, p=p1,
                            brier=(p1 - y[k]) ** 2, log_loss=float(-np.log(np.clip(p1 if y[k] else 1 - p1, 1e-5, 1))), crps=sc['crps'], projection=note))
    return pd.DataFrame(out)


def magnitude_run(h, F, arms):
    e, laws = load_parent(h, MAG_PARENTS[h])
    m = data()
    pos = np.array([m.index.get_loc(d) for d in e.day])
    yv = e.actual.to_numpy(float)
    cn = np.array([float(-(l.weights[l.atoms < 0] @ l.atoms[l.atoms < 0]) / max(l.weights[l.atoms < 0].sum(), 1e-12)) for l in laws])
    cp = np.array([float((l.weights[l.atoms > 0] @ l.atoms[l.atoms > 0]) / max(l.weights[l.atoms > 0].sum(), 1e-12)) for l in laws])
    ratio = np.log(np.maximum(np.abs(yv), 1e-5) / np.where(yv < 0, cn, cp))
    rows = []
    for arm in arms:
        for k in range(len(e)):
            tr = np.flatnonzero(pos + h - 1 <= pos[k] - 1)
            kn = kp = 1.
            if arm != 'parent' and len(tr) >= 40:
                def fitside(mask, col):
                    tt = tr[mask[tr]]
                    if col is None:
                        return float(np.exp(np.clip(.5 * ratio[tt].mean(), -.5, .5)))  # half-shrunk constant
                    x = F[col].reindex(e.day).to_numpy(float)
                    ok = np.isfinite(x[tt])
                    tt = tt[ok]
                    if len(tt) < 20:
                        return 1.
                    A = np.c_[np.ones(len(tt)), x[tt]]
                    b, *_ = np.linalg.lstsq(A, ratio[tt], rcond=None)
                    xv = x[k] if np.isfinite(x[k]) else x[tt].mean()
                    return float(np.exp(np.clip(.5 * (b[0] + b[1] * xv), -.5, .5)))
                neg, posm = yv < 0, yv > 0
                if arm == 'bias_only':
                    kn, kp = fitside(neg, None), fitside(posm, None)
                elif arm == 'symmetric_total':
                    both = np.ones(len(yv), bool)
                    kn = kp = fitside(both, 'total_risk5')
                elif arm == 'asymmetric_semivariance':
                    kn, kp = fitside(neg, 'down_level5'), fitside(posm, 'up_level5')
                elif arm == 'asymmetric_delayed':
                    kn, kp = fitside(neg, 'down_level5_d'), fitside(posm, 'up_level5_d')
                elif arm == 'downside_only':
                    kn = fitside(neg, 'down_level5')
            l = laws[k]
            atoms = np.where(l.atoms < 0, l.atoms * kn, l.atoms * kp)
            law = Law.build(atoms, l.weights)
            sc = score(law, float(yv[k]), h)
            q5, q95 = law.quantiles([.05, .95])
            rows.append(dict(day=e.day.iloc[k], horizon=h, cohort=e.cohort.iloc[k], arm=arm, k_neg=kn, k_pos=kp, crps=sc['crps'], brier=sc['brier'], mae=sc['mae'], magnitude_mae=sc['magnitude_mae'],
                             below_q5=int(yv[k] < q5), above_q95=int(yv[k] > q95), width90=float(q95 - q5), actual=float(yv[k])))
    return pd.DataFrame(rows)


def main():
    if (OUT / 'directional/direction-cases.csv.gz').exists():
        raise RuntimeError('Preserve completed directional experiments')
    m = data()
    F = features(m)
    F['down_level5_d'] = F.down_level5.shift(5)
    F['up_level5_d'] = F.up_level5.shift(5)
    write('directional/origin-features.csv', F.reset_index())
    D, N, M = [], [], []
    for h in [5, 21]:
        D.append(direction_run(h, F, ['parent', 'bias_only'] + CONTROLS + ASYM))
        D.append(direction_run(h, F, ['asym5', 'rv_iv_surprise', 'on_imbalance5', 'finance_x_asym5'], delay=5).assign(arm=lambda t: t.arm + '_delayed5'))
        M.append(magnitude_run(h, F, ['parent', 'bias_only', 'symmetric_total', 'asymmetric_semivariance', 'downside_only', 'asymmetric_delayed']))
        for seed in range(39):
            t = direction_run(h, F, ASYM, shuffle_seed=SEED + 300 + seed)
            N.append(t.groupby('arm')[['brier', 'crps', 'log_loss']].mean().reset_index().assign(horizon=h, seed=seed))
        print('directional h', h, 'done', flush=True)
    d = pd.concat(D, ignore_index=True)
    write('directional/direction-cases.csv.gz', d)
    write('directional/magnitude-cases.csv.gz', pd.concat(M, ignore_index=True))
    write('directional/shuffled-feature-nulls.csv', pd.concat(N, ignore_index=True))
    print(d.groupby(['horizon', 'arm'])[['brier', 'log_loss', 'crps']].mean().round(6).to_string())
    print(pd.concat(M).groupby(['horizon', 'arm'])[['crps', 'magnitude_mae', 'below_q5', 'above_q95', 'width90']].mean().round(6).to_string())


if __name__ == '__main__':
    main()


def magnitude_run_amended(h, F, arms):
    """AMENDMENT (recorded after the original magnitude run): the original arm regressed log(|y|/c), whose mean is
    negative even for a calibrated law (Jensen), so every arm shrank the parent. Here k is fitted in LEVELS:
    |y|/c regressed on the standardized feature, k = 1 + 0.5 (prediction - 1), clipped to [0.6, 1.6]."""
    e, laws = load_parent(h, MAG_PARENTS[h])
    m = data()
    pos = np.array([m.index.get_loc(d) for d in e.day])
    yv = e.actual.to_numpy(float)
    cn = np.array([float(-(l.weights[l.atoms < 0] @ l.atoms[l.atoms < 0]) / max(l.weights[l.atoms < 0].sum(), 1e-12)) for l in laws])
    cp = np.array([float((l.weights[l.atoms > 0] @ l.atoms[l.atoms > 0]) / max(l.weights[l.atoms > 0].sum(), 1e-12)) for l in laws])
    ratio = np.abs(yv) / np.where(yv < 0, cn, cp)
    rows = []
    for arm in arms:
        for k in range(len(e)):
            tr = np.flatnonzero(pos + h - 1 <= pos[k] - 1)
            kn = kp = 1.
            if arm != 'parent' and len(tr) >= 40:
                def fitside(mask, col):
                    tt = tr[mask[tr]]
                    if len(tt) < 20:
                        return 1.
                    if col is None:
                        pred = ratio[tt].mean()
                    else:
                        x = F[col].reindex(e.day).to_numpy(float)
                        tt = tt[np.isfinite(x[tt])]
                        mu, sd = x[tt].mean(), x[tt].std() + 1e-12
                        A = np.c_[np.ones(len(tt)), (x[tt] - mu) / sd]
                        b, *_ = np.linalg.lstsq(A, ratio[tt], rcond=None)
                        xv = (x[k] - mu) / sd if np.isfinite(x[k]) else 0.
                        pred = b[0] + b[1] * xv
                    return float(np.clip(1 + .5 * (pred - 1), .6, 1.6))
                neg, posm = yv < 0, yv > 0
                if arm == 'bias_only':
                    kn, kp = fitside(neg, None), fitside(posm, None)
                elif arm == 'symmetric_total':
                    kn = kp = fitside(np.ones(len(yv), bool), 'total_risk5')
                elif arm == 'asymmetric_semivariance':
                    kn, kp = fitside(neg, 'down_level5'), fitside(posm, 'up_level5')
                elif arm == 'asymmetric_delayed':
                    kn, kp = fitside(neg, 'down_level5_d'), fitside(posm, 'up_level5_d')
                elif arm == 'downside_only':
                    kn = fitside(neg, 'down_level5')
            l = laws[k]
            law = Law.build(np.where(l.atoms < 0, l.atoms * kn, l.atoms * kp), l.weights)
            sc = score(law, float(yv[k]), h)
            q5, q95 = law.quantiles([.05, .95])
            rows.append(dict(day=e.day.iloc[k], horizon=h, cohort=e.cohort.iloc[k], arm=arm, k_neg=kn, k_pos=kp, crps=sc['crps'], brier=sc['brier'], mae=sc['mae'], magnitude_mae=sc['magnitude_mae'],
                             below_q5=int(yv[k] < q5), above_q95=int(yv[k] > q95), width90=float(q95 - q5), actual=float(yv[k])))
    return pd.DataFrame(rows)


def amend():
    if (OUT / 'directional/magnitude-cases-amended.csv.gz').exists():
        raise RuntimeError('Preserve completed amendment')
    m = data()
    F = features(m)
    F['down_level5_d'] = F.down_level5.shift(5)
    F['up_level5_d'] = F.up_level5.shift(5)
    arms = ['parent', 'bias_only', 'symmetric_total', 'asymmetric_semivariance', 'downside_only', 'asymmetric_delayed']
    t = pd.concat([magnitude_run_amended(h, F, arms) for h in [5, 21]], ignore_index=True)
    write('directional/magnitude-cases-amended.csv.gz', t)
    save('directional/magnitude-amendment.json', dict(recorded_at_utc=now(), reason='Original log-ratio fit is Jensen-biased toward shrinkage (k<1 for every arm, including bias-only). Original results preserved unchanged in magnitude-cases.csv.gz.', change='Level-ratio fit, half-shrunk, clipped [0.6,1.6]; same parents, features, chronology and arms.'))
    print(t.groupby(['horizon', 'arm'])[['crps', 'magnitude_mae', 'below_q5', 'above_q95', 'width90', 'k_neg', 'k_pos']].mean().round(6).to_string())
