"""Phases 7/9/12: full HAR family, law-form alternatives, linear pools and every registered control/null."""
import numpy as np, pandas as pd
from .common import *
from .lab import *
from .har import *

PRIMARY = ['HAR_dailysq', 'HAR_dailysq_IV', 'HAR_absgap_regsq', 'HAR_range', 'HAR_tqv5', 'HAR_tqv1', 'HAR_rk', 'HAR_intraday_only', 'HAR_comp', 'HAR_RS', 'HAR_RS_sym',
           'HAR_CJ', 'HAR_RQ', 'HAR_tqv5_IV', 'IV_only', 'HAR_tqv5_conc', 'HAR_tqv5_morning', 'HAR_tqv5_lasthour', 'HAR_tqv5_gift', 'HAR_tqv5_global', 'HAR_tqv5_vix']
FREQ = ['rv_1m', 'rv_2m', 'rv_2m_ss', 'rv_5m', 'rv_5m_ss', 'rv_10m', 'rv_10m_ss', 'rv_15m', 'rv_15m_ss', 'rv_30m', 'rv_30m_ss', 'bv_5m', 'medrv_5m', 'rk_1m_parzen']
FAMILY = ['HAR_tqv5', 'HAR_tqv1', 'HAR_rk', 'HAR_comp', 'HAR_RS', 'HAR_CJ', 'HAR_RQ', 'HAR_intraday_only']  # reselection family (all minute-based)
METRICS = ['rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier']


def summarize(t):
    return t.groupby(['horizon', 'model', 'law_form'])[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier']].mean().reset_index()


def pool(a, b, wa=.5):
    return np.r_[a, b], np.r_[np.full(len(a), wa / len(a)), np.full(len(b), (1 - wa) / len(b))]


def main():
    if (OUT / 'models/har-cases.csv.gz').exists():
        raise RuntimeError('Preserve completed HAR experiments')
    m = data()
    cfs = {h: case_frame(h) for h in H}
    rows, states = [], []
    for h in H:
        for name in PRIMARY:
            t, st = run_model(name, h, m, cf=cfs[h], law_forms=('lognormal', 'empirical', 'gamma'), keep_states=True)
            rows.append(t)
            states += st
        t, st = component_model(h, m, cf=cfs[h], keep_states=True)
        rows.append(t)
        states += st
        for col in FREQ:
            t, _ = run_model('HAR_tqv_freq_' + col, h, m, cf=cfs[h])
            rows.append(t)
        print('HAR family done for h', h, flush=True)
    cases = pd.concat(rows, ignore_index=True)
    # Linear pools with exact V26 Gaussian EGARCH and realized laws
    laws, _ = v26_laws()
    rz = np.load(OUT / 'models/realized-rv-laws.npz')
    rkeys = {k: j for j, k in enumerate(rz['keys'])}
    pools = []
    for h in H:
        cf = cfs[h]
        har = cases[(cases.horizon == h) & (cases.law_form == 'lognormal') & cases.model.isin(['HAR_tqv5', 'HAR_tqv5_gift'])].set_index(['model', 'day'])
        for c in cf.itertuples():
            ge = laws[(c.day, h, 'Gaussian_EGARCH')][0]
            se = laws[(c.day, h, 'Student6_EGARCH')][0]
            re_ = rz['values'][rkeys[f'RealEGARCH_tqv5|{c.day}|{h}']][0]
            ht = har.loc[('HAR_tqv5', c.day)]
            ha = lognormal_atoms(ht.log_mean, ht.log_sd)
            hg = har.loc[('HAR_tqv5_gift', c.day)]
            hga = lognormal_atoms(hg.log_mean, hg.log_sd)
            for name, (a, w) in {'POOL_GaussEGARCH_HARtqv5': pool(ge, ha), 'POOL_GaussEGARCH_RealEGARCH': pool(ge, re_), 'POOL_GaussEGARCH_StudentEGARCH': pool(ge, se),
                                 'POOL_GaussEGARCH75_HARtqv5_25': pool(ge, ha, .75), 'POOL_GaussEGARCH_HARgift': pool(ge, hga)}.items():
                pools.append(dict(day=c.day, horizon=h, cohort=c.cohort, model=name, law_form='linear_pool', target='cc', **score_rv(a, w, c.actual_cc, c.anchor, c.cut)))
            for name in V26_MODELS:
                pools.append(dict(day=c.day, horizon=h, cohort=c.cohort, model=name, law_form='v26_simulated', target='cc', **score_rv(laws[(c.day, h, name)][0], None, c.actual_cc, c.anchor, c.cut)))
    cases = pd.concat([cases, pd.DataFrame(pools)], ignore_index=True)
    # Auxiliary (labelled) targets: never compared with the protected benchmark
    aux = []
    for h in H:
        for name in ['HAR_tqv5', 'HAR_comp', 'HAR_dailysq']:
            for target in ['regular', 'overnight', 'tqv']:
                t, _ = run_model(name, h, m, cf=cfs[h], ytarget=target)
                aux.append(t)
    write('models/auxiliary-target-cases.csv.gz', pd.concat(aux, ignore_index=True))
    # Sensitivities
    sens = []
    for label, mm in [('delayed5', placebo_delayed(m)), ('special_session_carry', special_session_sensitivity(m)), ('missing_bar_interp', missing_bar_sensitivity(m)), ('budget_as_announced', budget_sensitivity(m))]:
        for h in H:
            for name in ['HAR_tqv5', 'HAR_comp', 'HAR_RS']:
                t, _ = run_model(name, h, mm, cf=cfs[h])
                t['variant'] = label
                sens.append(t)
    write('validation/har-sensitivity-cases.csv.gz', pd.concat(sens, ignore_index=True))
    # Exact-copy invariance and future-information sentinel
    X = features('HAR_tqv5', m)
    t1, _ = run_model('HAR_tqv5', 21, m, X=X, cf=cfs[21])
    t2, _ = run_model('HAR_tqv5', 21, m, X=np.c_[X, X[:, :1]], cf=cfs[21])
    sentinel = []
    for c in cfs[21].iloc[::20].itertuples():
        mm = m.copy()
        k = c.i
        for col in HF_COLS + ['overnight_sq', 'daily_sq', 'daily_log']:
            v = mm[col].to_numpy(float).copy()
            v[k:] = v[k:] * np.random.default_rng(k).uniform(.1, 10, size=len(v) - k)
            mm[col] = v
        mm['tqv_5m'] = mm.overnight_sq + mm.rv_5m_ss + mm.final_sq
        Xp = features('HAR_tqv5', mm)
        one = cfs[21][cfs[21].day.eq(c.day)]
        a, _ = run_model('HAR_tqv5', 21, m, X=X, cf=one)
        b, _ = run_model('HAR_tqv5', 21, m, X=Xp, cf=one)  # labels unchanged; only features after origin perturbed
        sentinel.append(dict(day=c.day, max_abs_log_mean_change=float(abs(a.log_mean.iloc[0] - b.log_mean.iloc[0]))))
    save('validation/invariance-and-sentinel.json', dict(recorded_at_utc=now(), duplicate_column_max_abs_log_mean_diff=float(np.max(np.abs(t1.log_mean.to_numpy() - t2.log_mean.to_numpy()))),
                                                          sentinel=sentinel, sentinel_max=float(max(s['max_abs_log_mean_change'] for s in sentinel)),
                                                          meaning='Duplicating a regressor leaves min-norm OLS forecasts unchanged; multiplying every feature value on/after the origin by random factors changes nothing at that origin.'))
    # Placebo nulls: (a) block-shuffled HF information, refit-and-reselection over the HF family; (b) randomized overnight/intraday split.
    null = []
    for seed in range(39):
        mm = placebo_shuffled(m, SEED + 1000 + seed)
        ms = placebo_split(m, SEED + 2000 + seed)
        for h in H:
            for name in FAMILY:
                t, _ = run_model(name, h, mm, cf=cfs[h])
                null.append(dict(seed=seed, null='shuffled_hf', horizon=h, model=name, **t[METRICS].mean().to_dict()))
            t, _ = run_model('HAR_comp', h, ms, cf=cfs[h])
            null.append(dict(seed=seed, null='random_split', horizon=h, model='HAR_comp', **t[METRICS].mean().to_dict()))
        if (seed + 1) % 10 == 0:
            print('null worlds', seed + 1, '/39', flush=True)
    write('validation/har-placebo-nulls.csv', pd.DataFrame(null))
    write('models/har-cases.csv.gz', cases)
    save('models/har-fitted-states.json', states)
    s = summarize(cases)
    write('models/har-summary.csv', s)
    print(s[s.law_form.isin(['lognormal', 'linear_pool', 'v26_simulated'])].round(6).to_string())


if __name__ == '__main__':
    main()
