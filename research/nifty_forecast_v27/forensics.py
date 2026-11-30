"""Phase 8: centering-consistent Gaussian-EGARCH mechanism factorial using the unchanged V25 simulator.

V25's simulator EGARCH recursion is  lv' = (1-b) mu_sim + b lv + a(|z| - 0.75) + lam z.
For a fitted model with long-run log-variance mu that is driven by noise with E|z| = e, the centering-consistent
simulation intercept is  mu_sim = mu + a (0.75 - e) / (1 - b), so that E[a(|z| - e)] = 0 inside the recursion.
  Normal noise: e = sqrt(2/pi);  unit-variance Student-t(6): e = 0.75 exactly;  empirical: e = mean|z_emp|.
V26's 'GaussianFit_Student6Noise' used mu_sim for NORMAL noise while driving t6 noise (a mismatch). It is not reused.
Every cell uses the same V25 common random panel (same uniforms/donors/excursions); only the named factor changes.
"""
import copy, joblib
import numpy as np, pandas as pd
from scipy.optimize import minimize
from .common import *
from .lab import *
from research.nifty_forecast_v25 import generate as original
from research.nifty_forecast_v26.transitions import normal_filter, normal_fit

original.SPECS['V27_zero_egarch_normal'] = ('zero', 'egarch', 'normal', 'hold')


def center_mu(p, e):
    return p['mu'] + p['alpha'] * (STUDENT6_ABS - e) / (1 - p['beta'])


def normal_fit_capped(r, beta_cap=.95):
    percent = np.asarray(r) * 100
    initial = max(float(np.mean(percent[:25] ** 2)), .06)
    guess = [np.log(max(.06, np.var(percent))), min(.92, beta_cap - .01), .15, -.05]
    bounds = [(-4, 3), (.12, beta_cap), (.012, .55), (-.38, .24)]

    def unpack(v):
        return dict(mu=float(v[0]), beta=float(v[1]), alpha=float(v[2]), leverage=float(v[3]))

    def objective(v):
        variance = normal_filter(percent, unpack(v), initial)[:-1]
        shock = percent / np.sqrt(variance)
        return float(np.mean(.5 * (np.log(2 * np.pi) + shock[12:] ** 2 + np.log(variance[12:]))))
    fit = minimize(objective, guess, bounds=bounds, method='L-BFGS-B', options={'maxiter': 40, 'ftol': 1e-8})
    return unpack(fit.x) | dict(initial=initial, optimizer_ok=bool(fit.success))


def block_bootstrap_fits(r, B, seed, block=5):
    rng = np.random.default_rng(seed)
    n = len(r)
    out = []
    for b in range(B):
        starts = rng.integers(0, n - block, size=int(np.ceil(n / block)))
        ix = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out.append(normal_fit(r[ix]))
    return out


def standardized_residuals(p, r):
    percent = np.asarray(r) * 100
    v = normal_filter(percent, p, p['initial'])[:-1]
    z = percent / np.sqrt(v)
    z = z[12:]
    return (z - z.mean()) / z.std()


def rv_of(path, h):
    c = path[:, :h, 3].astype(float)
    r = np.diff(np.c_[np.zeros(len(c)), c], axis=1)
    return np.sqrt(252 * np.mean(r * r, axis=1)), np.sqrt(252 * np.mean(r[:, :max(1, h // 2)] ** 2, axis=1)), np.sqrt(252 * np.mean(r[:, max(1, h // 2):] ** 2, axis=1))


def main():
    if (OUT / 'forensics/factorial-cases.csv.gz').exists():
        raise RuntimeError('Preserve completed V27 EGARCH factorial')
    m = joblib.load(V26 / 'database/preparation.joblib')['frame']  # exact frame V26 passed to the V25 simulator
    hf = data()
    assert (hf.index == m.index).all()
    old = joblib.load(V25 / 'models/preparation.joblib')
    states = old['states']
    r = m.daily_log.to_numpy()
    gfits = json.loads((V26 / 'transitions/gaussian-monthly-fits.json').read_text())
    recipes = {(q['day'], q['model']): q['path_sha256'] for q in json.loads((V26 / 'transitions/path-recipes.json').read_text())}
    months = sorted(gfits)
    capped, boots = {}, {}
    for month in months:
        ix = np.asarray(gfits[month]['training'], int)
        capped[month] = normal_fit_capped(r[ix])
        boots[month] = block_bootstrap_fits(r[ix], 8, SEED + int(month.replace('-', '')))
    save('forensics/capped-beta-fits.json', capped)
    save('forensics/bootstrap-parameter-fits.json', boots)
    fixed_month = '2025-10'
    days = sorted(set(case_frame(5).day) | set(case_frame(21).day))
    cfs = {h: case_frame(h).set_index('day') for h in H}
    rows, hash_checks, state_rows = [], [], []
    for count, day in enumerate(days):
        i = m.index.get_loc(day)
        s = states[i]
        month = day[:7]
        fit = gfits[month]
        start = int(fit['training'][0])
        G = copy.deepcopy(fit['parameters'])
        G_state = float(normal_filter(r[start:i] * 100, G, G['initial'])[-1]) / 1e4
        S = {k: float(v) for k, v in s['process']['egarch'].items() if k in ['mu', 'beta', 'alpha', 'leverage', 'next_variance']}
        S_state = S['next_variance']
        panel = original.common_random(i, 1024)
        zemp = standardized_residuals(G, r[np.asarray(fit['training'], int)])
        emp_panel = dict(panel)
        emp_panel['normal'] = zemp[np.minimum((panel['uniform'] * len(zemp)).astype(int), len(zemp) - 1)]
        t6_panel = dict(panel)
        t6_panel['normal'] = panel['student']
        e_emp = float(np.mean(np.abs(zemp)))
        Fx = copy.deepcopy(gfits[fixed_month]['parameters'])
        Fx_state = float(normal_filter(r[int(gfits[fixed_month]['training'][0]):i] * 100, Fx, Fx['initial'])[-1]) / 1e4
        C = capped[month]
        C_state = float(normal_filter(r[start:i] * 100, C, C['initial'])[-1]) / 1e4
        Smu_G = S['mu'] + S['alpha'] * (STUDENT6_ABS - STUDENT6_ABS) / (1 - S['beta'])  # S long-run level (t6-consistent)
        cells = {
            'F01_Gparams_Gstate_normal [=V26 Gaussian]': (G, G_state, NORMAL_ABS, panel),
            'F02_Gparams_Gstate_t6_consistent': (G, G_state, STUDENT6_ABS, t6_panel),
            'F03_Sparams_Sstate_t6 [=V26 Student6]': (S, S_state, STUDENT6_ABS, t6_panel),
            'F04_Sparams_Sstate_normal_consistent': (S, S_state, NORMAL_ABS, panel),
            'F05_Gparams_Sstate_normal': (G, S_state, NORMAL_ABS, panel),
            'F06_Sparams_Gstate_t6': (S, G_state, STUDENT6_ABS, t6_panel),
            'F07_Gstate_nodynamics_normal': (dict(G, beta=1. - 1e-12, alpha=0., leverage=0.), G_state, NORMAL_ABS, panel),
            'F08_Sstate_nodynamics_t6': (dict(S, beta=1. - 1e-12, alpha=0., leverage=0.), S_state, STUDENT6_ABS, t6_panel),
            'F09_Gparams_Gstate_empirical_consistent': (G, G_state, e_emp, emp_panel),
            'F10_Gcapped_beta095_normal': (C, C_state, NORMAL_ABS, panel),
            'F11_Gfixed_2025-10_params_normal': (Fx, Fx_state, NORMAL_ABS, panel),
            'F12_Gdynamics_Slevel_normal': (dict(G, mu=Smu_G), G_state, NORMAL_ABS, panel),
        }
        boot_paths = []
        for b, bp in enumerate(boots[month]):
            bstate = float(normal_filter(r[start:i] * 100, bp, bp['initial'])[-1]) / 1e4
            ss = copy.deepcopy(s)
            ss['process']['egarch'] = dict(bp, mu=center_mu(bp, NORMAL_ABS), next_variance=bstate)
            path, _ = original.simulate(ss, m, i, 'V27_zero_egarch_normal', random=panel)
            boot_paths.append(path[b * 128:(b + 1) * 128])
        paths = {'F13_Gparameter_uncertainty_8boot_normal': np.concatenate(boot_paths)}
        for name, (p, state, e, pnl) in cells.items():
            ss = copy.deepcopy(s)
            ss['process']['egarch'] = dict(mu=center_mu(p, e), beta=p['beta'], alpha=p['alpha'], leverage=p['leverage'], next_variance=state)
            path, rec = original.simulate(ss, m, i, 'V27_zero_egarch_normal', random=pnl)
            paths[name] = path
            if name.startswith('F01'):
                hash_checks.append(dict(day=day, cell='F01', match=rec['path_sha256'] == recipes[(day, 'Gaussian_EGARCH')]))
            if name.startswith('F03'):
                # V26 Student6 used the t6 'student' shape spec; our F03 uses the normal-shape spec fed t6 draws.
                ref, refrec = original.simulate(s, m, i, 'zero_egarch_student', random=panel)
                hash_checks.append(dict(day=day, cell='F03', match=bool(np.array_equal(ref, path)), v26_hash_match=refrec['path_sha256'] == recipes[(day, 'Student6_EGARCH')]))
        state_rows.append(dict(day=day, i=i, G_state_vol=np.sqrt(252 * G_state), S_state_vol=np.sqrt(252 * S_state), next_tqv_vol=np.sqrt(252 * hf.tqv_5m.iloc[i]), next_daily_abs=abs(r[i]),
                               G_mu=G['mu'], G_beta=G['beta'], G_alpha=G['alpha'], G_leverage=G['leverage'], S_mu=S['mu'], S_beta=S['beta'], S_alpha=S['alpha'], S_leverage=S['leverage'],
                               G_longrun_vol=np.sqrt(252 * np.exp(G['mu']) / 1e4), S_longrun_vol=np.sqrt(252 * np.exp(S['mu']) / 1e4), empirical_abs_center=e_emp))
        for h in H:
            if day not in cfs[h].index:
                continue
            c = cfs[h].loc[day]
            for name, path in paths.items():
                rv, first, last = rv_of(path, h)
                row = dict(day=day, horizon=h, cohort=c.cohort, model=name, **score_rv(rv, None, c.actual_cc, c.anchor, c.cut))
                row['persist_high_p'] = float(np.mean((first >= c.cut) & (last >= c.cut)))
                rows.append(row)
        if (count + 1) % 50 == 0:
            print('factorial', count + 1, '/', len(days), flush=True)
    cases = pd.DataFrame(rows)
    write('forensics/factorial-cases.csv.gz', cases)
    write('forensics/origin-states.csv', pd.DataFrame(state_rows))
    hc = pd.DataFrame(hash_checks)
    write('forensics/exact-copy-hash-checks.csv', hc)
    save('forensics/receipt.json', dict(recorded_at_utc=now(), origins=len(days), cells=list(cells) + list(paths)[:1], F01_v26_hash_matches=int(hc[hc.cell.eq('F01')].match.sum()),
                                        F03_identity_matches=int(hc[hc.cell.eq('F03')].match.sum()), centering='mu_sim = mu + alpha*(0.75 - E|z|)/(1-beta)', fixed_parameter_month=fixed_month,
                                        bootstrap='8 five-session block-bootstrap Gaussian refits per month; scenario block b uses refit b (128 paths each), same randoms'))
    print(cases.groupby(['horizon', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier']].mean().round(6).to_string())
    print('hash checks', hc.groupby('cell').match.mean().to_dict())


if __name__ == '__main__':
    main()
