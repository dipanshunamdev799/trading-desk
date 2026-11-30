"""Phases 12-13: unified leaderboards, dependence-aware paired intervals, cohort/phase/leave-out stability, and placebo ranks."""
import numpy as np, pandas as pd
from .common import *
from .lab import H

RISK_METRICS = ['rv_mae', 'rv_crps', 'variance_qlike', 'variance_qlike_ev', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier', 'enter_high_brier',
                'expand25_log_loss', 'rv_se']
KEY = ['rv_crps', 'variance_qlike', 'rv_mae', 'expand25_brier']
LOWER_IS_BETTER = {k: True for k in RISK_METRICS} | {'rv_cover80': None, 'rv_width80': None}


def risk_cases():
    har = pd.read_csv(OUT / 'models/har-cases.csv.gz')
    har = har[har.law_form.isin(['lognormal', 'linear_pool', 'v26_simulated'])].copy()
    rz = pd.read_csv(OUT / 'models/realized-cases.csv.gz')
    fx = pd.read_csv(OUT / 'forensics/factorial-cases.csv.gz')
    fx = fx[~fx.model.str.startswith(('F01', 'F03'))]  # identical to V26 laws already present
    t = pd.concat([har, rz, fx], ignore_index=True)
    t['enter_high_brier'] = t['enter_high_brier'] if 'enter_high_brier' in t else np.nan
    return t


def paired(t, h, ref, metric, blocks=(21, 42)):
    a = t[(t.horizon == h) & (t.model == ref)].set_index('day')[metric]
    out = []
    for name, g in t[t.horizon == h].groupby('model'):
        if name == ref:
            continue
        b = g.set_index('day')[metric].reindex(a.index)
        d = (a - b).to_numpy()
        row = dict(horizon=h, reference=ref, model=name, metric=metric)
        for bl in blocks:
            ci = block_intervals(d, bl, SEED + h + bl + len(name))
            row.update({f'gain': ci['gain'], f'lower_b{bl}': ci['lower'], f'upper_b{bl}': ci['upper']})
        out.append(row)
    return out


def stability(t, h, ref, model, metric, cases_meta):
    a = t[(t.horizon == h) & (t.model == ref)].set_index('day')[metric]
    b = t[(t.horizon == h) & (t.model == model)].set_index('day')[metric].reindex(a.index)
    d = (a - b)
    meta = cases_meta.set_index('day').reindex(a.index)
    phases = [float(d.iloc[p::h].mean()) for p in range(h)]
    months = sorted(set(x[:7] for x in d.index))
    lmo = [float(d[[x[:7] != mo for x in d.index]].mean()) for mo in months]
    top = meta.actual_cc >= meta.actual_cc.quantile(.9)
    return dict(horizon=h, reference=ref, model=model, metric=metric, gain=float(d.mean()), early=float(d[meta.cohort.eq('early')].mean()), later=float(d[meta.cohort.eq('later')].mean()),
                phase_min=min(phases), phase_max=max(phases), phases_positive=int(sum(x > 0 for x in phases)), n_phases=h,
                leave_month_out_min=min(lmo), leave_month_out_max=max(lmo), leave_top_decile_vol_out=float(d[~top.to_numpy()].mean()))


def main():
    from .lab import case_frame
    t = risk_cases()
    meta = pd.concat([case_frame(h)[['day', 'horizon', 'cohort', 'actual_cc']] for h in H])
    board = t.groupby(['horizon', 'model'])[[c for c in RISK_METRICS if c in t]].mean().reset_index()
    for scope in ['early', 'later']:
        s = t[t.cohort.eq(scope)].groupby(['horizon', 'model'])[KEY].mean().add_suffix('_' + scope).reset_index()
        board = board.merge(s, on=['horizon', 'model'], how='left')
    board['n'] = t.groupby(['horizon', 'model']).size().values
    write('validation/risk-leaderboard.csv', board)
    rows = []
    for h in H:
        for ref in ['Gaussian_EGARCH', 'Student6_EGARCH', 'Student6_GJR', 'HAR_dailysq', 'HAR_tqv5', 'raw_IV_Student6']:
            for metric in KEY:
                rows += paired(t, h, ref, metric)
    pi = pd.DataFrame(rows)
    write('validation/risk-paired-intervals.csv', pi)
    stab = []
    focus = [('HAR_dailysq', 'HAR_tqv5'), ('HAR_tqv5', 'HAR_comp'), ('HAR_tqv5', 'COMP_two_equation'), ('HAR_tqv5', 'HAR_RS'), ('HAR_tqv5', 'HAR_CJ'), ('HAR_tqv5', 'HAR_RQ'), ('HAR_tqv5', 'HAR_tqv5_IV'),
             ('HAR_tqv5', 'HAR_tqv5_conc'), ('HAR_tqv5', 'HAR_tqv5_gift'), ('Gaussian_EGARCH', 'HAR_tqv5'), ('Gaussian_EGARCH', 'RealEGARCH_tqv5'), ('Gaussian_EGARCH', 'RealGARCH_tqv5'),
             ('Gaussian_EGARCH', 'RealEGARCH_dailysq'), ('RealEGARCH_dailysq', 'RealEGARCH_tqv5'), ('Gaussian_EGARCH', 'POOL_GaussEGARCH_HARtqv5'), ('Gaussian_EGARCH', 'POOL_GaussEGARCH_RealEGARCH'),
             ('Gaussian_EGARCH', 'POOL_GaussEGARCH_StudentEGARCH'), ('Gaussian_EGARCH', 'F02_Gparams_Gstate_t6_consistent'), ('Student6_EGARCH', 'Gaussian_EGARCH'),
             ('Student6_EGARCH', 'F06_Sparams_Gstate_t6'), ('Student6_EGARCH', 'F05_Gparams_Sstate_normal'), ('raw_IV_Student6', 'HAR_tqv5_IV'), ('HAR_dailysq', 'HAR_range')]
    for h in H:
        for ref, model in focus:
            for metric in KEY:
                if ((t.horizon == h) & (t.model == model)).any() and ((t.horizon == h) & (t.model == ref)).any():
                    stab.append(stability(t, h, ref, model, metric, meta[meta.horizon == h]))
    write('validation/risk-stability.csv', pd.DataFrame(stab))
    # Placebo ranks
    null = pd.read_csv(OUT / 'validation/har-placebo-nulls.csv')
    obs = t.groupby(['horizon', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier']].mean()
    ranks = []
    family = ['HAR_tqv5', 'HAR_tqv1', 'HAR_rk', 'HAR_comp', 'HAR_RS', 'HAR_CJ', 'HAR_RQ', 'HAR_intraday_only']
    for h in H:
        ctrl = obs.loc[(h, 'HAR_dailysq')]
        for metric in ['rv_crps', 'variance_qlike', 'rv_mae', 'expand25_brier']:
            g_obs = ctrl[metric] - obs.loc[(h, 'HAR_tqv5'), metric]
            nn = null[(null.null == 'shuffled_hf') & (null.horizon == h) & (null.model == 'HAR_tqv5')]
            g_null = ctrl[metric] - nn[metric].to_numpy()
            sel_obs_model = min(family, key=lambda k: obs.loc[(h, k), 'rv_crps'])
            sel_obs = ctrl[metric] - obs.loc[(h, sel_obs_model), metric]
            sel_null = []
            for seed, g in null[(null.null == 'shuffled_hf') & (null.horizon == h)].groupby('seed'):
                best = g.loc[g.rv_crps.idxmin()]
                sel_null.append(ctrl[metric] - best[metric])
            sp = null[(null.null == 'random_split') & (null.horizon == h)]
            g_split = obs.loc[(h, 'HAR_comp'), metric]
            ranks.append(dict(horizon=h, metric=metric, HF_vs_daily_gain=float(g_obs), null_mean_gain=float(np.mean(g_null)), nulls_ge_observed=int(np.sum(g_null >= g_obs)), rank_p=float((1 + np.sum(g_null >= g_obs)) / 40),
                              selected_model=sel_obs_model, selected_gain=float(sel_obs), selected_nulls_ge=int(np.sum(np.array(sel_null) >= sel_obs)), selected_rank_p=float((1 + np.sum(np.array(sel_null) >= sel_obs)) / 40),
                              HAR_comp_observed=float(g_split), random_split_null_mean=float(sp[metric].mean()), random_split_nulls_le_observed=int(np.sum(sp[metric].to_numpy() <= g_split)),
                              split_rank_p=float((1 + np.sum(sp[metric].to_numpy() <= g_split)) / 40)))
    write('validation/placebo-ranks.csv', pd.DataFrame(ranks))
    # Sensitivities
    sens = pd.read_csv(OUT / 'validation/har-sensitivity-cases.csv.gz')
    base = t[t.model.isin(['HAR_tqv5', 'HAR_comp', 'HAR_RS'])].groupby(['horizon', 'model'])[KEY].mean().assign(variant='baseline').reset_index()
    sv = pd.concat([base, sens.groupby(['variant', 'horizon', 'model'])[KEY].mean().reset_index()])
    write('validation/sensitivity-summary.csv', sv)
    har = pd.read_csv(OUT / 'models/har-cases.csv.gz')
    freq = har[har.model.str.startswith('HAR_tqv_freq_')].groupby(['horizon', 'model'])[KEY].mean().reset_index()
    write('validation/frequency-offset-summary.csv', freq)
    forms = har[har.model.isin(['HAR_tqv5', 'HAR_dailysq', 'HAR_RS', 'HAR_comp', 'HAR_tqv5_IV'])].groupby(['horizon', 'model', 'law_form'])[RISK_METRICS[:-1]].mean().reset_index()
    write('validation/law-form-summary.csv', forms)
    # Directional
    d = pd.read_csv(OUT / 'directional/direction-cases.csv.gz')
    dn = pd.read_csv(OUT / 'directional/shuffled-feature-nulls.csv')
    mg = pd.concat([pd.read_csv(OUT / 'directional/magnitude-cases.csv.gz').assign(version='original_log_ratio'),
                    pd.read_csv(OUT / 'directional/magnitude-cases-amended.csv.gz').assign(version='amended_level_ratio')], ignore_index=True)
    drows, mrows = [], []
    for h in H:
        par = d[(d.horizon == h) & (d.arm == 'parent')].set_index('day')
        for arm, g in d[d.horizon == h].groupby('arm'):
            g = g.set_index('day').reindex(par.index)
            row = dict(horizon=h, arm=arm, brier=g.brier.mean(), log_loss=g.log_loss.mean(), crps=g.crps.mean(), brier_early=g.brier[g.cohort.eq('early')].mean(), brier_later=g.brier[g.cohort.eq('later')].mean())
            for metric in ['brier', 'crps']:
                ci = block_intervals((par[metric] - g[metric]).to_numpy(), 21, SEED + h)
                row.update({f'{metric}_gain': ci['gain'], f'{metric}_lower': ci['lower'], f'{metric}_upper': ci['upper']})
            drows.append(row)
        asym = ['asym5', 'asym1', 'on_imbalance5', 'rv_iv_surprise', 'cont_change', 'jump_change', 'concentration5', 'finance_x_asym5', 'downside_share_gap5']
        obs_d = d[(d.horizon == h) & d.arm.isin(asym)].groupby('arm').brier.mean()
        sel = obs_d.idxmin()
        nsel = dn[dn.horizon == h].groupby('seed').brier.min()
        drows.append(dict(horizon=h, arm='RESELECTION_NULL', selected_arm=sel, selected_brier=float(obs_d.min()), nulls_le_selected=int((nsel <= obs_d.min()).sum()), rank_p=float((1 + (nsel <= obs_d.min()).sum()) / 40),
                          null_selected_mean=float(nsel.mean())))
        for ver, mv in mg.groupby('version'):
          mp = mv[(mv.horizon == h) & (mv.arm == 'parent')].set_index('day')
          for arm, g in mv[mv.horizon == h].groupby('arm'):
            g = g.set_index('day').reindex(mp.index)
            ci = block_intervals((mp.crps - g.crps).to_numpy(), 21, SEED + 7 * h)
            mrows.append(dict(version=ver, horizon=h, arm=arm, crps=g.crps.mean(), magnitude_mae=g.magnitude_mae.mean(), below_q5=g.below_q5.mean(), above_q95=g.above_q95.mean(), width90=g.width90.mean(),
                              crps_gain=ci['gain'], crps_lower=ci['lower'], crps_upper=ci['upper'], crps_early=g.crps[g.cohort.eq('early')].mean(), crps_later=g.crps[g.cohort.eq('later')].mean(),
                              mean_k_neg=g.k_neg.mean(), mean_k_pos=g.k_pos.mean()))
    write('validation/direction-summary.csv', pd.DataFrame(drows))
    write('validation/magnitude-summary.csv', pd.DataFrame(mrows))
    # Paths
    p = pd.read_csv(OUT / 'paths/cases.csv.gz')
    prow = []
    for h in H:
        ref = p[(p.horizon == h) & p.model.str.startswith('P01')].set_index('day')
        for name, g in p[p.horizon == h].groupby('model'):
            g = g.set_index('day').reindex(ref.index)
            row = dict(horizon=h, model=name)
            for metric in ['endpoint_crps', 'rv_crps', 'range_crps', 'drawdown_crps', 'path_high_crps', 'path_low_crps', 'up_touch_brier', 'down_touch_brier', 'expansion_brier', 'range_cover80', 'drawdown_cover80', 'variance_qlike']:
                row[metric] = g[metric].mean()
                if metric.endswith(('crps', 'brier', 'qlike')):
                    ci = block_intervals((ref[metric] - g[metric]).to_numpy(), 21, SEED + h + 3)
                    row[metric + '_gain_vs_P01'] = ci['gain']
                    row[metric + '_lower'] = ci['lower']
                    row[metric + '_upper'] = ci['upper']
            prow.append(row)
    write('validation/path-summary.csv', pd.DataFrame(prow))
    # State-estimation accuracy (one-step QLIKE against the next session's HF total variance and squared return)
    st = pd.read_csv(OUT / 'forensics/origin-states.csv')
    ps = pd.read_csv(OUT / 'paths/origin-states.csv')
    st = st.merge(ps[['day', 'RE_vol', 'HAR_vol', 'GIFT_vol']], on='day')
    srows = []
    for col in ['G_state_vol', 'S_state_vol', 'RE_vol', 'HAR_vol', 'GIFT_vol']:
        f = (st[col] ** 2)
        for proxy in ['next_tqv_vol', 'next_daily_abs']:
            y = st[proxy] ** 2 if proxy == 'next_tqv_vol' else 252 * st[proxy] ** 2
            q = np.maximum(y, 1e-10) / f
            srows.append(dict(state=col, proxy=proxy, qlike=float(np.mean(q - np.log(q) - 1)), mean_state_vol=float(st[col].mean()), mean_proxy_vol=float(np.sqrt(y.mean()))))
    write('validation/state-accuracy.csv', pd.DataFrame(srows))
    print(board[board.horizon == 21].sort_values('rv_crps')[['model', 'rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier']].head(25).round(6).to_string())
    print(pd.DataFrame(ranks).round(4).to_string())


if __name__ == '__main__':
    main()
