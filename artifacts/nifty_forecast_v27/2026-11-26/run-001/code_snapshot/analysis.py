"""Phases 4-6: chronological one-step experiments on overnight/intraday components, intraday concentration
(including a same-clock 10:15 post-open decision) and continuous vs jump-sensitive variation.

Every regression is refit at each decision using only rows whose label was complete before that decision.
Loss: robust QLIKE  L = y/f - log(y/f) - 1 on variance (f = exp(mean + s^2/2)), plus squared log error.
Primary evaluation window = the V27 evaluation era (sessions on/after 2025-10-15); the full window from session 60 is also reported.
"""
import numpy as np, pandas as pd
from .common import *
from .lab import data
from .har import lag3, lg, FLOOR

EVAL_START = '2025-10-15'


def oos(y, X, start=60, window=252, lag_label=1):
    """One-step chronological OLS. Row t is predicted from rows j <= t - lag_label (labels complete before decision)."""
    n = len(y)
    pred = np.full(n, np.nan)
    sd = np.full(n, np.nan)
    ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
    for t in range(start, n):
        if not ok[t]:
            continue
        tr = np.arange(max(0, t - lag_label - window + 1), t - lag_label + 1)
        tr = tr[ok[tr]]
        if len(tr) < 40:
            continue
        A = np.column_stack([np.ones(len(tr)), X[tr]])
        b, *_ = np.linalg.lstsq(A, y[tr], rcond=None)
        e = y[tr] - A @ b
        pred[t] = b[0] + X[t] @ b[1:]
        sd[t] = e.std()
    return pred, sd


def losses(y, pred, sd):
    f = np.exp(pred + sd * sd / 2)
    v = np.exp(y)
    q = v / f
    return q - np.log(q) - 1, (y - pred) ** 2


def compare(name, y, models, days, parent, start=60, lag_label=1, window_start=EVAL_START):
    res = {}
    for k, X in models.items():
        p, s = oos(y, X, start, lag_label=lag_label)
        res[k] = losses(y, p, s)
    common = np.ones(len(y), bool)
    for k in res:
        common &= np.isfinite(res[k][0])
    rows = []
    for scope, mask in [('evaluation_era', common & (days >= window_start)), ('full', common)]:
        base = res[parent]
        for k, (ql, se) in res.items():
            d = base[0][mask] - ql[mask]
            ci = block_intervals(d, 21, SEED + len(k)) if k != parent else dict(gain=0., lower=0., upper=0.)
            rows.append(dict(experiment=name, scope=scope, model=k, parent=parent, n=int(mask.sum()), qlike=float(ql[mask].mean()), sq_log_error=float(se[mask].mean()),
                             qlike_gain_vs_parent=ci['gain'], gain_lower95=ci['lower'], gain_upper95=ci['upper']))
    return rows


def acf(x, lags=(1, 2, 5, 10, 22)):
    x = np.asarray(x, float)
    x = x - np.nanmean(x)
    return {f'acf{l}': float(np.nanmean(x[l:] * x[:-l]) / np.nanmean(x * x)) for l in lags}


def main():
    if (OUT / 'analysis/component-experiments.csv').exists():
        raise RuntimeError('Preserve completed component experiments')
    m = data()
    days = m.index.to_numpy()
    c = lambda k: m[k].to_numpy(float)
    on, rv5, fin, dsq = c('overnight_sq'), c('rv_5m_ss'), c('final_sq'), c('daily_sq')
    tqv = on + rv5 + fin
    rows = []
    # ---------- persistence ----------
    pers = []
    for k, x in dict(overnight_sq=on, rv_5m_ss=rv5, tqv_5m=tqv, daily_sq=dsq, bv_5m=c('bv_5m'), jump_share=c('jump_5m') / np.maximum(rv5, FLOOR),
                     rs_neg=c('rs_neg_5m'), rs_pos=c('rs_pos_5m'), abs_gap=np.abs(c('overnight_log')), hhi_15m=c('hhi_15m')).items():
        xx = np.log(np.maximum(x, FLOOR)) if k not in ['jump_share', 'hhi_15m', 'abs_gap'] else x
        pers.append(dict(series=k, transform='log' if k not in ['jump_share', 'hhi_15m', 'abs_gap'] else 'level', **acf(xx[1:])))
    write('analysis/persistence-acf.csv', pd.DataFrame(pers))
    # ---------- Phase 4: component cross-prediction ----------
    Lon, Lrv = lg(lag3(on)), lg(lag3(rv5 + fin))
    gap_today = lg(on)[:, None]  # known at the 09:15 opening print
    gift = lg(c('expected_gap') ** 2 + 1e-7)[:, None]
    iv = lg(c('iv_prev') ** 2 / 252)[:, None]
    fsd = np.log(np.maximum(c('foreign_sd'), 1e-4))[:, None]
    vix = lg(c('vix_level') ** 2 / 1e4 / 252)[:, None]
    y_rv, y_on, y_tqv = lg(rv5 + fin), lg(on), lg(tqv)
    rows += compare('intraday_RV_next_session_0910', y_rv, {'own_HAR': Lrv, '+prior_overnight_HAR': np.c_[Lrv, Lon], '+gift_expected_gap': np.c_[Lrv, Lon, gift],
                                                           '+iv': np.c_[Lrv, Lon, iv], '+foreign_sd': np.c_[Lrv, Lon, fsd], '+vix': np.c_[Lrv, Lon, vix]}, days, 'own_HAR')
    rows += compare('intraday_RV_after_open_0915', y_rv, {'parent_0915_HAR+gift': np.c_[Lrv, Lon, gift], '+actual_gap_known_at_open': np.c_[Lrv, Lon, gift, gap_today],
                                                         '+actual_gap_only_no_gift': np.c_[Lrv, Lon, gap_today]}, days, 'parent_0915_HAR+gift')
    rows += compare('overnight_next_0910', y_on, {'own_HAR': Lon, '+prior_intraday_HAR': np.c_[Lon, Lrv], '+gift_expected_gap': np.c_[Lon, Lrv, gift],
                                                 '+foreign_sd': np.c_[Lon, Lrv, fsd], '+vix': np.c_[Lon, Lrv, vix], '+iv': np.c_[Lon, Lrv, iv]}, days, 'own_HAR')
    rows += compare('total_tqv_next_0910', y_tqv, {'total_HAR': lg(lag3(tqv)), 'component_HAR': np.c_[Lon, Lrv], 'daily_sq_HAR': lg(lag3(dsq)),
                                                  'total_HAR+gift': np.c_[lg(lag3(tqv)), gift]}, days, 'total_HAR')
    y_cc = lg(dsq)
    rows += compare('close_to_close_sq_next_0910', y_cc, {'daily_sq_HAR': lg(lag3(dsq)), 'total_HF_HAR': lg(lag3(tqv)), 'component_HAR': np.c_[Lon, Lrv],
                                                         'component_HAR+gift': np.c_[Lon, Lrv, gift]}, days, 'daily_sq_HAR')
    # ---------- Phase 5: concentration ----------
    tot1 = np.maximum(c('rv_1m'), FLOOR)
    first60s = pd.Series(c('blk_first60') / tot1).shift(1).to_numpy()[:, None]
    last60 = lg(pd.Series(c('blk_last60')).shift(1).to_numpy())[:, None]
    hhi = pd.Series(c('hhi_15m')).shift(1).to_numpy()[:, None]
    L = lg(lag3(tqv))
    rows += compare('next_session_tqv_concentration_0910', y_tqv, {'total_HAR': L, '+prior_first60_share': np.c_[L, first60s], '+prior_last60_log': np.c_[L, last60],
                                                                  '+prior_hhi15': np.c_[L, hhi], '+all_three': np.c_[L, first60s, last60, hhi]}, days, 'total_HAR')
    # same-clock 10:15 post-open experiment (regular sessions only; seasonality from earlier sessions only)
    reg = ~m.special_session.astype(bool).to_numpy()
    after = lg(c('blk_after60'))
    after[~reg] = np.nan
    first = lg(c('blk_first60'))[:, None]
    seasonal = np.full(len(m), np.nan)
    ratio = c('blk_after60') / np.maximum(c('blk_first60'), FLOOR)
    for t in range(60, len(m)):
        prev = np.arange(t)
        prev = prev[reg[prev]]
        seasonal[t] = np.log(np.median(ratio[prev]))
    parent = np.c_[Lrv, Lon, gap_today]
    rows += compare('remaining_session_RV_1015', after, {'parent_1015_no_firsthour': parent, '+first_hour_RV': np.c_[parent, first],
                                                        'first_hour_x_past_seasonal_ratio_only': (first[:, 0] + seasonal)[:, None]}, days, 'parent_1015_no_firsthour')
    # weekly-ahead (next 5 sessions from t+1) close-to-close variance decided at 10:15 on t
    fwd5 = np.full(len(m), np.nan)
    for t in range(len(m) - 5):
        fwd5[t] = np.log(np.mean(dsq[t + 1:t + 6]))
    rows += compare('next5_closeclose_var_1015', fwd5, {'parent_1015_no_firsthour': parent, '+first_hour_RV': np.c_[parent, first], '+first_hour_share': np.c_[parent, first[:, 0] - lg(rv5 + fin)[:, None][:, 0] * 0 - Lrv[:, 0]]}, days,
                    'parent_1015_no_firsthour', lag_label=6)
    # ---------- Phase 6: continuous vs jump-sensitive ----------
    cont = on + c('bv_5m') + fin
    jshare = pd.Series(c('jump_5m') / np.maximum(rv5, FLOOR)).shift(1).to_numpy()[:, None]
    jflag = pd.Series((c('bns_z_5m') > 3.09).astype(float)).shift(1).to_numpy()[:, None]
    bigmove = pd.Series((c('max_std_5m') > 5).astype(float)).shift(1).to_numpy()[:, None]
    rsn = lg(pd.Series(c('rs_neg_5m')).shift(1).to_numpy())[:, None]
    rsp = lg(pd.Series(c('rs_pos_5m')).shift(1).to_numpy())[:, None]
    rows += compare('next_session_tqv_continuous_jump_0910', y_tqv, {'total_HAR': L, 'continuous_HAR': lg(lag3(cont)), 'continuous_HAR+jump_share': np.c_[lg(lag3(cont)), jshare],
                                                                    'total_HAR+BNS_flag': np.c_[L, jflag], 'total_HAR+big_5min_move_flag': np.c_[L, bigmove],
                                                                    'semivariance_split_D': np.c_[rsn, rsp, L[:, 1:]], 'medrv_HAR': lg(lag3(on + c('medrv_5m') + fin))}, days, 'total_HAR')
    res = pd.DataFrame(rows)
    write('analysis/component-experiments.csv', res)
    # descriptive frequencies and seasonality
    regm = m[reg]
    desc = dict(recorded_at_utc=now(), bns_flag_rate_p001=float((regm.bns_z_5m > 3.09).mean()), big5min_move_rate=float((regm.max_std_5m > 5).mean()),
                mean_jump_share=float((regm.jump_5m / regm.rv_5m_ss).mean()), median_jump_share=float((regm.jump_5m / regm.rv_5m_ss).median()),
                mean_block_shares={k: float((regm[f'blk_{k}'] / regm.rv_1m).mean()) for k in ['first15', 'first30', 'first60', 'midday', 'last60', 'last30', 'morning', 'afternoon']},
                uniform_time_shares=dict(first15=15 / 375, first30=30 / 375, first60=60 / 375, midday=120 / 375, last60=60 / 375, last30=30 / 375, morning=188 / 375, afternoon=187 / 375),
                mean_hhi_15m=float(regm.hhi_15m.mean()), uniform_hhi=1 / 25, corr_overnight_regular_return=float(np.corrcoef(m.overnight_log.iloc[1:], m.regular_log.iloc[1:])[0, 1]),
                cross_term_share_mean=float(m.cross_term.iloc[1:].mean() / m.daily_sq.iloc[1:].mean()),
                variance_shares_median_based=dict(overnight=float(m.overnight_sq.median() / (m.overnight_sq.median() + m.rv_5m_ss.median()))),
                top5_gap_days=m.overnight_sq.nlargest(5).index.tolist(), top5_gap_share_of_total_overnight_var=float(m.overnight_sq.nlargest(5).sum() / m.overnight_sq.sum()),
                eval_era_variance_shares=dict(overnight=float(m.loc[EVAL_START:].overnight_sq.mean() / m.loc[EVAL_START:].daily_sq.mean()), rv5=float(m.loc[EVAL_START:].rv_5m_ss.mean() / m.loc[EVAL_START:].daily_sq.mean()),
                                              cross=float(m.loc[EVAL_START:].cross_term.mean() / m.loc[EVAL_START:].daily_sq.mean())))
    save('analysis/descriptive.json', desc)
    print(res[res.scope.eq('evaluation_era')][['experiment', 'model', 'n', 'qlike', 'qlike_gain_vs_parent', 'gain_lower95', 'gain_upper95']].to_string())
    print(json.dumps(desc, indent=1)[:3000])


if __name__ == '__main__':
    main()
