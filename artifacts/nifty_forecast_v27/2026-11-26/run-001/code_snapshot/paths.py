"""Phase 11: coherent volatility-informed market paths with controlled single-component ablations.

All arms call the unchanged V25 simulator with the SAME common random panel (innovations, excursion donors,
gap residuals) and the same 1024-path budget; within the Gaussian-EGARCH family only ONE factor changes per arm:
  P04-P07 replace only the origin conditional variance (state) by a high-frequency / GIFT-informed estimate,
  P08 removes only the leverage term. Range, drawdown, barrier and endpoint outcomes are scored jointly on one
path support with uniform weights (V25 risk_score); intrabar first-passage ordering remains unclaimed.
"""
import copy, joblib
import numpy as np, pandas as pd
from .common import *
from .lab import *
from .har import lag3, lg
from .realized import filt, measurement
from research.nifty_forecast_v25 import generate as original
from research.nifty_forecast_v26.transitions import normal_filter
from research.nifty_forecast_v23.laws import Law
from research.nifty_forecast_v24.laws import score

original.SPECS['V27_zero_egarch_normal'] = ('zero', 'egarch', 'normal', 'hold')


def har_state(m, i, extra=None):
    """One-step chronological HAR forecast of next-session total variance (close-to-close scale) for session i."""
    tqv = (m.overnight_sq + m.rv_5m_ss + m.final_sq).to_numpy()
    X = lg(lag3(tqv))
    if extra is not None:
        X = np.c_[X, extra]
    y = lg(m.daily_sq.to_numpy())  # calibrate directly to the close-to-close squared return scale
    tr = np.arange(max(23, i - 252), i)
    tr = tr[np.isfinite(X[tr]).all(axis=1) & np.isfinite(y[tr])]
    A = np.c_[np.ones(len(tr)), X[tr]]
    b, *_ = np.linalg.lstsq(A, y[tr], rcond=None)
    e = y[tr] - A @ b
    return float(np.exp(b[0] + X[i] @ b[1:] + e.var() / 2))


def main():
    if (OUT / 'paths/cases.csv.gz').exists():
        raise RuntimeError('Preserve completed V27 path experiment')
    frame = joblib.load(V26 / 'database/preparation.joblib')['frame']
    m = data()
    old = joblib.load(V25 / 'models/preparation.joblib')
    states = old['states']
    r = frame.daily_log.to_numpy()
    gfits = json.loads((V26 / 'transitions/gaussian-monthly-fits.json').read_text())
    rfits = json.loads((OUT / 'models/realized-monthly-fits.json').read_text())['RealEGARCH_tqv5']
    q = m.daily_log.to_numpy() * 100
    lx = np.log(measurement('tqv5', m))
    gift = lg(m.expected_gap.to_numpy() ** 2 + 1e-7)
    cfs = {h: case_frame(h).set_index('day') for h in H}
    days = sorted(set(cfs[5].index) | set(cfs[21].index))
    rows, srows = [], []
    for count, day in enumerate(days):
        i = frame.index.get_loc(day)
        s = states[i]
        month = day[:7]
        G = gfits[month]['parameters']
        start = int(gfits[month]['training'][0])
        G_state = float(normal_filter(r[start:i] * 100, G, G['initial'])[-1]) / 1e4
        rp = rfits[month]['parameters']
        lh, _, _ = filt('egarch', rp, q[rfits[month]['training_first']:i], lx[rfits[month]['training_first']:i], rp['initial_log_h'])
        RE_state = float(np.exp(lh[-1])) / 1e4
        HAR_state = har_state(m, i)
        GIFT_state = har_state(m, i, gift[:, None]) if np.isfinite(gift[i]) else np.nan
        gift_fallback = not np.isfinite(GIFT_state)
        GIFT_state = HAR_state if gift_fallback else GIFT_state
        assert np.isfinite([G_state, RE_state, HAR_state, GIFT_state]).all(), day
        mu = G['mu'] + G['alpha'] * (STUDENT6_ABS - NORMAL_ABS) / (1 - G['beta'])
        def egarch(state, **kw):
            ss = copy.deepcopy(s)
            ss['process']['egarch'] = dict(mu=mu, beta=G['beta'], alpha=G['alpha'], leverage=G['leverage'], next_variance=state) | kw
            return ss
        panel = original.common_random(i, 1024)
        arms = {'P01_Gaussian_EGARCH [V26]': (egarch(G_state), 'V27_zero_egarch_normal'),
                'P02_Student6_EGARCH [V26]': (s, 'zero_egarch_student'),
                'P03_Student6_GJR [V26]': (s, 'zero_gjr_student'),
                'P04_GaussEGARCH_RealEGARCH_state': (egarch(RE_state), 'V27_zero_egarch_normal'),
                'P05_GaussEGARCH_geomean_G_RE_state': (egarch(np.sqrt(G_state * RE_state)), 'V27_zero_egarch_normal'),
                'P06_GaussEGARCH_HFHAR_state': (egarch(HAR_state), 'V27_zero_egarch_normal'),
                'P07_GaussEGARCH_HFHAR_GIFT_state': (egarch(GIFT_state), 'V27_zero_egarch_normal'),
                'P08_GaussEGARCH_no_leverage': (egarch(G_state, leverage=0.), 'V27_zero_egarch_normal')}
        srows.append(dict(day=day, G_vol=np.sqrt(252 * G_state), RE_vol=np.sqrt(252 * RE_state), HAR_vol=np.sqrt(252 * HAR_state), GIFT_vol=np.sqrt(252 * GIFT_state), gift_fallback=gift_fallback,
                          S_vol=np.sqrt(252 * s['process']['egarch']['next_variance']), realized_next_abs=abs(r[i]) * np.sqrt(252)))
        for name, (st, spec) in arms.items():
            path, rec = original.simulate(st, frame, i, spec, random=panel)
            for h in H:
                if day not in cfs[h].index:
                    continue
                c = cfs[h].loc[day]
                p = path[:, :h].astype(float)
                risk = original.risk_score(p, original.actual_path(frame, i, h), h, original.trailing_risk(frame, i, h))
                actual = float(np.expm1(r[i:i + h].sum()))
                end = score(Law.build(np.expm1(p[:, -1, 3])), actual, h)
                rows.append(dict(day=day, horizon=h, cohort=c.cohort, model=name, path_sha256=rec['path_sha256'], endpoint_brier=end['brier'], endpoint_crps=end['crps'], **risk))
        if (count + 1) % 50 == 0:
            print('paths', count + 1, '/', len(days), flush=True)
    t = pd.DataFrame(rows)
    write('paths/cases.csv.gz', t)
    write('paths/origin-states.csv', pd.DataFrame(srows))
    cols = ['endpoint_crps', 'rv_crps', 'rv_mae', 'range_crps', 'range_mae', 'range_cover80', 'drawdown_crps', 'drawdown_cover80', 'path_high_crps', 'path_low_crps',
            'expansion_brier', 'contraction_brier', 'range_tail_brier', 'up_touch_brier', 'down_touch_brier', 'up_first_passage_crps', 'down_first_passage_crps', 'variance_qlike']
    s = t.groupby(['horizon', 'model'])[cols].mean().reset_index()
    write('paths/summary.csv', s)
    v26 = json.loads((V26 / 'transitions/path-recipes.json').read_text())
    ref = {(q['day'], q['model']): q['path_sha256'] for q in v26}
    chk = t[t.model.str.startswith(('P01', 'P02', 'P03'))].drop_duplicates(['day', 'model'])
    name = {'P01_Gaussian_EGARCH [V26]': 'Gaussian_EGARCH', 'P02_Student6_EGARCH [V26]': 'Student6_EGARCH', 'P03_Student6_GJR [V26]': 'Student6_GJR'}
    ok = [ref[(d, name[mm])] == hh for d, mm, hh in zip(chk.day, chk.model, chk.path_sha256)]
    save('paths/receipt.json', dict(recorded_at_utc=now(), origins=len(days), arms=list(arms), v26_path_hash_matches=int(sum(ok)), v26_path_hash_checks=len(ok), draws=1024,
                                    note='Same V25 panel for every arm; P04-P07 change only the origin variance; P08 only leverage. First passage is session-level only.'))
    print(s.round(6).to_string())
    print('hash matches', sum(ok), '/', len(ok))


if __name__ == '__main__':
    main()
