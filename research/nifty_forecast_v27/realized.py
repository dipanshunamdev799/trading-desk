"""Phase 7 candidates D/E: Realized GARCH (log-linear) and Realized EGARCH with a high-frequency measurement equation.

Units: percent daily returns q_t = 100 r_t, variance h_t in percent^2, measurement x_t in percent^2.
Realized EGARCH (Hansen-Huang 2016, single measure):
    q_t = sqrt(h_t) z_t,  z_t ~ N(0,1)
    log h_{t+1} = w + b log h_t + t1 z_t + t2 (z_t^2-1) + g u_t
    log x_t     = xi + phi log h_t + d1 z_t + d2 (z_t^2-1) + u_t,  u_t ~ N(0, su^2)
Realized GARCH (Hansen-Huang-Shek 2012, log-linear):
    log h_{t+1} = w + b log h_t + g log x_t ;  same measurement equation.
Quasi-likelihood: -0.5 * sum[log h + z^2 + log su^2 + u^2/su^2]. Monthly refits use EXACTLY the V25 monthly training
index sets that V26 used for Gaussian EGARCH; the origin state is filtered with returns AND measurements through i-1.
Simulation: the SAME 1024 standard-normal innovations as V25 common_random(i) (used by V26 Gaussian EGARCH),
plus independent N(0,1) measurement shocks; zero location; V25 variance clip [0.15%, 8%] daily.
"""
import json, joblib
import numpy as np, pandas as pd
from scipy.optimize import minimize
from .common import *
from .lab import *
from research.nifty_forecast_v25.generate import common_random

LOGH_CLIP = (np.log(.15 ** 2), np.log(8. ** 2))


def measurement(name, m):
    if name == 'tqv5':
        return (m.overnight_sq + m.rv_5m_ss + m.final_sq).to_numpy() * 1e4
    if name == 'rv5':
        return m.rv_5m_ss.to_numpy() * 1e4
    if name == 'bv':
        return (m.overnight_sq + m.bv_5m + m.final_sq).to_numpy() * 1e4
    if name == 'dailysq':  # placebo-style control: the measurement is just the squared return (floored)
        return np.maximum(m.daily_sq.to_numpy(), 1e-6) * 1e4
    if name == 'range':
        return (m.overnight_sq + m.parkinson).to_numpy() * 1e4
    raise KeyError(name)


PARAMS = dict(egarch=['w', 'b', 't1', 't2', 'g', 'xi', 'phi', 'd1', 'd2', 'lsu'], garch=['w', 'b', 'g', 'xi', 'phi', 'd1', 'd2', 'lsu'])
BOUNDS = dict(w=(-2, 2), b=(0, .995), t1=(-.5, .5), t2=(-.3, .5), g=(-1, 1.5), xi=(-3, 3), phi=(.2, 2), d1=(-1, 1), d2=(-1, 1), lsu=(np.log(.05), np.log(3)))


def unpack(kind, v):
    return dict(zip(PARAMS[kind], map(float, v)))


def filt(kind, p, q, lx, lh0):
    """Return log h path (len n+1), standardized z and measurement residual u (len n)."""
    n = len(q)
    lh = np.empty(n + 1)
    lh[0] = lh0
    z = np.empty(n)
    u = np.empty(n)
    for t in range(n):
        z[t] = np.clip(q[t] * np.exp(-.5 * lh[t]), -8, 8)
        u[t] = lx[t] - p['xi'] - p['phi'] * lh[t] - p['d1'] * z[t] - p['d2'] * (z[t] * z[t] - 1)
        if kind == 'egarch':
            nxt = p['w'] + p['b'] * lh[t] + p['t1'] * z[t] + p['t2'] * (z[t] * z[t] - 1) + p['g'] * u[t]
        else:
            nxt = p['w'] + p['b'] * lh[t] + p['g'] * lx[t]
        lh[t + 1] = min(max(nxt, LOGH_CLIP[0]), LOGH_CLIP[1])
    return lh, z, u


def fit(kind, q, x):
    lx = np.log(x)
    lh0 = float(np.log(max(np.mean(q[:25] ** 2), .06)))
    ux = float(np.mean(lx) - np.log(np.mean(q * q)))

    def obj(v):
        p = unpack(kind, v)
        lh, z, u = filt(kind, p, q, lx, lh0)
        su2 = np.exp(2 * p['lsu'])
        ll = lh[:-1] + z * z + np.log(su2) + u * u / su2
        return float(.5 * np.mean(ll[12:]))
    if kind == 'egarch':
        g0 = [.03, .9, -.05, .05, .3, ux, 1., -.05, .05, np.log(.5)]
    else:
        g0 = [.05, .55, .4, ux, 1., -.05, .05, np.log(.5)]
    bnds = [BOUNDS[k] for k in PARAMS[kind]]
    g0 = [min(max(a, lo + 1e-6), hi - 1e-6) for a, (lo, hi) in zip(g0, bnds)]
    best = minimize(obj, g0, bounds=bnds, method='L-BFGS-B', options=dict(maxiter=400, ftol=1e-10))
    p = unpack(kind, best.x)
    p.update(kind=kind, initial_log_h=lh0, optimizer_ok=bool(best.success), objective=float(best.fun), message=str(best.message), nobs=len(q))
    # persistence of log h in reduced form
    p['persistence'] = p['b'] if kind == 'egarch' else p['b'] + p['g'] * p['phi']
    return p


def simulate(kind, p, lh_next, i, h, n=1024, measurement_shocks=None):
    panel = common_random(i, n)
    z = panel['normal'][:, :h]
    rng = np.random.default_rng(SEED + 7919 * i + 17)
    e = rng.normal(size=(n, h)) if measurement_shocks is None else measurement_shocks
    su = np.exp(p['lsu'])
    lh = np.full(n, lh_next)
    r = np.empty((n, h))
    for k in range(h):
        sig = np.sqrt(np.clip(np.exp(lh), .15 ** 2, 8. ** 2))
        r[:, k] = np.clip(sig * z[:, k] / 100, -.5, .5)
        zz = z[:, k]
        u = su * e[:, k]
        if kind == 'egarch':
            nxt = p['w'] + p['b'] * lh + p['t1'] * zz + p['t2'] * (zz * zz - 1) + p['g'] * u
        else:
            lx = p['xi'] + p['phi'] * lh + p['d1'] * zz + p['d2'] * (zz * zz - 1) + u
            nxt = p['w'] + p['b'] * lh + p['g'] * lx
        lh = np.clip(nxt, *LOGH_CLIP)
    return r


def monthly_fits(kind, meas, m):
    old = joblib.load(V25 / 'models/preparation.joblib')
    q = m.daily_log.to_numpy() * 100
    x = measurement(meas, m)
    fits = {}
    for month, mm in old['monthly'].items():
        ix = np.asarray(mm['training'], int)
        assert (np.diff(ix) == 1).all() and ix[0] >= 1
        fits[month] = dict(training_first=int(ix[0]), training_last=int(ix[-1]), fit_last=mm['fit_last'], parameters=fit(kind, q[ix], x[ix]))
    return fits


def run(kind, meas, m=None, fits=None, keep_laws=False):
    m = data() if m is None else m
    fits = monthly_fits(kind, meas, m) if fits is None else fits
    q = m.daily_log.to_numpy() * 100
    lx = np.log(measurement(meas, m))
    name = ('RealEGARCH_' if kind == 'egarch' else 'RealGARCH_') + meas
    rows, laws = [], {}
    for h in H:
        cf = case_frame(h)
        for c in cf.itertuples():
            i = c.i
            f = fits[c.day[:7]]
            p = f['parameters']
            start = f['training_first']
            lh, _, _ = filt(kind, p, q[start:i], lx[start:i], p['initial_log_h'])
            r = simulate(kind, p, lh[-1], i, h)
            rv = np.sqrt(252 * np.mean(r * r, axis=1))
            first = np.sqrt(252 * np.mean(r[:, :max(1, h // 2)] ** 2, axis=1))
            last = np.sqrt(252 * np.mean(r[:, max(1, h // 2):] ** 2, axis=1))
            row = dict(day=c.day, horizon=h, cohort=c.cohort, model=name, law_form='simulated', target='cc', origin_daily_vol=float(np.exp(.5 * lh[-1]) / 100), **score_rv(rv, None, c.actual_cc, c.anchor, c.cut))
            # canonical persist_high: both future halves above the cut (all origins)
            pp = float(np.mean((first >= c.cut) & (last >= c.cut)))
            rows.append(row | dict(persist_high_p=pp))
            if keep_laws:
                laws[(c.day, h)] = np.stack([rv, first, last]).astype(np.float64)
    return pd.DataFrame(rows), fits, laws


def main():
    if (OUT / 'models/realized-cases.csv.gz').exists():
        raise RuntimeError('Preserve completed realized-GARCH experiment')
    m = data()
    allrows, allfits = [], {}
    store = {}
    for kind, meas in [('egarch', 'tqv5'), ('garch', 'tqv5'), ('egarch', 'rv5'), ('egarch', 'bv'), ('egarch', 'range'), ('egarch', 'dailysq')]:
        t, fits, laws = run(kind, meas, m, keep_laws=True)
        name = t.model.iloc[0]
        allrows.append(t)
        allfits[name] = fits
        for k, v in laws.items():
            store[(name,) + k] = v
        print(name, t.groupby('horizon')[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier']].mean().round(6).to_dict('index'), flush=True)
    cases = pd.concat(allrows, ignore_index=True)
    write('models/realized-cases.csv.gz', cases)
    save('models/realized-monthly-fits.json', allfits)
    keys = sorted(store)
    np.savez_compressed(guard(OUT / 'models/realized-rv-laws.npz'), keys=np.array(['|'.join(map(str, k)) for k in keys]), values=np.stack([store[k] for k in keys]))
    save('models/realized-receipt.json', dict(recorded_at_utc=now(), models=sorted(allfits), monthly_fits=20, optimizer_ok={k: sum(v['parameters']['optimizer_ok'] for v in f.values()) for k, f in allfits.items()},
                                             innovations='V25 common_random(i,1024) normals shared with V26 Gaussian EGARCH; measurement shocks seeded SEED+7919*i+17',
                                             laws='values[k] = (rv, firsthalf_rv, lasthalf_rv) x 1024 equal-weight scenarios for key model|day|h'))


if __name__ == '__main__':
    main()
