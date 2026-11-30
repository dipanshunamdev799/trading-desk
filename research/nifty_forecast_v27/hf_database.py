"""Phase 2/3: per-session realized-risk database from the authenticated V26 one-minute archive.

Price grid for a regular session with B eligible one-minute bars:
  P[0] = open of the first bar (09:15 bar; equals the official open on 465/466 sessions),
  P[m] = close of bar m-1, m = 1..B (P[B] ~ 15:30 last traded index value, NOT the official close).
The official close is reconciled separately: final_discrepancy = log(official_close / P[B]).
Missing minutes are carried forward (the return across a gap spans >1 minute); flagged per day.
"""
import numpy as np, pandas as pd
from scipy.special import gamma as G
from .common import *

MINUTES = V26 / 'database/intraday-minute-quotes.npz'
COVERAGE = V26 / 'database/intraday-day-coverage.csv'
DAILY = V25 / 'database/daily-observations.csv'
FREQS = [1, 2, 5, 10, 15, 30]
MU1 = np.sqrt(2 / np.pi)
MEDRV_C = np.pi / (6 - 4 * np.sqrt(3) + np.pi)
MU43 = 2 ** (2 / 3) * G(7 / 6) / G(1 / 2)


def grid_returns(P, k, offset):
    """k-minute log returns on grid {0, offset, offset+k, ..., B} with partial edge intervals."""
    B = len(P) - 1
    pts = sorted(set([0] + list(range(offset, B + 1, k)) + [B]))
    return np.diff(np.log(P[pts]))


def regular(P, k=5):
    pts = list(range(0, len(P), k))
    if pts[-1] != len(P) - 1:
        pts.append(len(P) - 1)
    return np.diff(np.log(P[pts]))


def bipower(r):
    n = len(r)
    return MU1 ** -2 * n / (n - 1) * np.sum(np.abs(r[1:]) * np.abs(r[:-1])) if n > 2 else np.nan


def medrv(r):
    n = len(r)
    if n < 4:
        return np.nan
    a = np.abs(r)
    m = np.median(np.stack([a[:-2], a[1:-1], a[2:]]), axis=0)
    return MEDRV_C * n / (n - 2) * np.sum(m * m)


def tripower_quarticity(r):
    n = len(r)
    a = np.abs(r) ** (4 / 3)
    return n * MU43 ** -3 * n / (n - 2) * np.sum(a[2:] * a[1:-1] * a[:-2])


def realized_kernel(r, H):
    """Parzen realized kernel on one-minute returns; noise-robust under i.i.d. noise or short staleness."""
    def parzen(x):
        x = abs(x)
        return 1 - 6 * x * x + 6 * x ** 3 if x <= .5 else 2 * (1 - x) ** 3 if x <= 1 else 0.
    g0 = np.dot(r, r)
    out = g0
    for h in range(1, H + 1):
        gh = np.dot(r[h:], r[:-h])
        out += 2 * parzen(h / (H + 1)) * gh
    return out


def day_measures(P, special, n_missing):
    r1 = np.diff(np.log(P))
    B = len(P) - 1
    row = dict(bars=B, missing_minutes=n_missing, special_session=special)
    for k in FREQS:
        row[f'rv_{k}m'] = float(np.sum(regular(P, k) ** 2))
        if k > 1:
            row[f'rv_{k}m_ss'] = float(np.mean([np.sum(grid_returns(P, k, o) ** 2) for o in range(k)]))
            offs = [np.sum(grid_returns(P, k, o) ** 2) for o in range(k)]
            row[f'rv_{k}m_offset_cv'] = float(np.std(offs) / max(np.mean(offs), 1e-18))
    r5 = regular(P, 5)
    n5 = len(r5)
    row['bv_5m'] = float(bipower(r5))
    row['bv_1m'] = float(bipower(r1))
    row['medrv_5m'] = float(medrv(r5))
    row['rs_pos_5m'] = float(np.sum(r5[r5 > 0] ** 2))
    row['rs_neg_5m'] = float(np.sum(r5[r5 < 0] ** 2))
    row['rq_5m'] = float(n5 / 3 * np.sum(r5 ** 4))
    row['tq_5m'] = float(tripower_quarticity(r5))
    row['rk_1m_parzen'] = float(realized_kernel(r1, max(2, int(round(.5 * B ** .6)))))
    row['jump_5m'] = max(row['rv_5m'] - row['bv_5m'], 0.)
    # BNS ratio statistic (finite-sample adjusted); a large value is a jump-SENSITIVE flag, not a confirmed jump.
    rv, bv, tq = row['rv_5m'], row['bv_5m'], row['tq_5m']
    theta = (np.pi / 2) ** 2 + np.pi - 5
    row['bns_z_5m'] = float(((rv - bv) / rv) / np.sqrt(theta / n5 * max(1, tq / bv ** 2))) if rv > 0 and bv > 0 else np.nan
    row['max_abs_5m'] = float(np.max(np.abs(r5)))
    row['max_std_5m'] = float(np.max(np.abs(r5)) / np.sqrt(max(row['bv_5m'], 1e-20) / n5))
    row['max_abs_1m'] = float(np.max(np.abs(r1)))
    row['zero_frac_1m'] = float(np.mean(r1 == 0))
    row['acf1_1m'] = float(np.corrcoef(r1[1:], r1[:-1])[0, 1]) if B > 10 else np.nan
    row['acf1_5m'] = float(np.corrcoef(r5[1:], r5[:-1])[0, 1]) if n5 > 10 else np.nan
    # Time-of-day blocks from one-minute returns (bars counted from 09:15 for regular sessions).
    sq = r1 ** 2
    if not special and B == 375:
        blocks = dict(first15=(0, 15), first30=(0, 30), first60=(0, 60), morning=(0, 188), afternoon=(188, 375),
                      midday=(120, 240), last60=(315, 375), last30=(345, 375), after60=(60, 375))
        for name, (a, b) in blocks.items():
            row[f'blk_{name}'] = float(sq[a:b].sum())
        q = sq.reshape(25, 15).sum(axis=1)
        share = q / max(q.sum(), 1e-20)
        row['hhi_15m'] = float(np.sum(share ** 2))
        row['max_share_15m'] = float(share.max())
        row['argmax_block_15m'] = int(share.argmax())
    return row


def build():
    z = np.load(MINUTES)
    cov = pd.read_csv(COVERAGE).set_index('day')
    f = pd.read_csv(DAILY, index_col=0)
    assert len(f) == 466 and f.index.min() >= FIRST and f.index.max() == FREEZE
    q = pd.DataFrame(dict(day=z['days'], start=z['start_utc_ns'], o=z['ohlc'][:, 0], h=z['ohlc'][:, 1], l=z['ohlc'][:, 2],
                          c=z['ohlc'][:, 3], eligible=z['eligible'], conflicting=z['conflicting']))
    q = q[q.eligible & ~q.conflicting].sort_values(['day', 'start'])
    rows = []
    profile = []
    for day, g in q.groupby('day', sort=True):
        c = cov.loc[day]
        special = c.session_kind == 'muhurat_special'
        start = pd.Timestamp(f'{day} {c.expected_start}', tz='Asia/Kolkata').tz_convert('UTC').value
        expected = start + 60_000_000_000 * np.arange(int(c.expected_minutes))
        s = g.set_index('start')
        full = s.reindex(expected)
        n_missing = int(full.c.isna().sum())
        closes = full.c.ffill().to_numpy()
        first_open = float(full.o.iloc[0]) if np.isfinite(full.o.iloc[0]) else float(s.o.iloc[0])
        P = np.r_[first_open, closes]
        assert np.isfinite(P).all()
        row = dict(day=day, **day_measures(P, special, n_missing))
        off = f.loc[day]
        row['minute_high'] = float(np.log(s.h.max() / first_open))
        row['minute_low'] = float(np.log(s.l.min() / first_open))
        row['opening_auction_log'] = float(np.log(first_open / off.open))  # official open vs first-minute open
        row['minute_session_log'] = float(np.log(P[-1] / P[0]))
        row['final_discrepancy_log'] = float(np.log(off.close / P[-1]))  # official close vs last minute close
        rows.append(row)
        if not special and len(P) == 376:
            profile.append(np.diff(np.log(P)) ** 2)
    m = pd.DataFrame(rows).set_index('day')
    m = m.join(f[['open', 'high', 'low', 'close', 'previous_close', 'overnight_log', 'regular_log', 'daily_log', 'iv_prev', 'gift_proxy', 'expected_gap', 'vix_level', 'domestic_rotation_finance', 'issue_ns', 'snapshot_ns', 'mature_ns']])
    # Reconciliation identity: regular_log = opening_auction + minute_session + final_discrepancy
    m['reconciliation_error'] = m.regular_log - (m.opening_auction_log + m.minute_session_log + m.final_discrepancy_log)
    m['overnight_sq'] = m.overnight_log ** 2
    m['daily_sq'] = m.daily_log ** 2
    m['regular_sq'] = m.regular_log ** 2
    m['cross_term'] = 2 * m.overnight_log * m.regular_log
    m['final_sq'] = m.final_discrepancy_log ** 2
    # Range estimators on the official regular-session OHLC.
    hl = np.log(m.high / m.low)
    co = np.log(m.close / m.open)
    m['parkinson'] = hl ** 2 / (4 * np.log(2))
    m['garman_klass'] = .5 * hl ** 2 - (2 * np.log(2) - 1) * co ** 2
    m['rogers_satchell'] = np.log(m.high / m.close) * np.log(m.high / m.open) + np.log(m.low / m.close) * np.log(m.low / m.open)
    # Total quadratic-variation proxies (overnight gap squared + regular-session measure + explicit close reconciliation).
    m['tqv_5m'] = m.overnight_sq + m.rv_5m_ss + m.final_sq
    m['tqv_1m'] = m.overnight_sq + m.rv_1m + m.final_sq
    m['tqv_bv'] = m.overnight_sq + m.bv_5m + m.final_sq
    write('database/daily-realized-measures.csv', m.reset_index())
    prof = np.vstack(profile)
    write('database/minute-variance-profile.csv', pd.DataFrame(dict(bar=np.arange(375), clock=[f'{9 + (15 + k) // 60:02d}:{(15 + k) % 60:02d}' for k in range(375)],
                                                                   mean_sq_return=prof.mean(axis=0), median_sq_return=np.median(prof, axis=0),
                                                                   share_of_mean_rv=prof.mean(axis=0) / prof.mean(axis=0).sum())))
    return m


def signature(m):
    reg = m[~m.special_session.astype(bool)]
    rows = []
    for k in FREQS:
        for col in [f'rv_{k}m'] + ([f'rv_{k}m_ss'] if k > 1 else []):
            v = reg[col]
            rows.append(dict(estimator=col, frequency_min=k, subsampled=col.endswith('_ss'), mean_annualized_vol=float(np.sqrt(252 * v.mean())),
                             median_annualized_vol=float(np.sqrt(252 * v.median())), ratio_to_rv5_ss=float(v.mean() / reg.rv_5m_ss.mean()),
                             corr_log_with_rv5_ss=float(np.corrcoef(np.log(v), np.log(reg.rv_5m_ss))[0, 1]),
                             mean_offset_cv=float(reg.get(f'rv_{k}m_offset_cv', pd.Series(np.nan)).mean())))
    for col in ['bv_1m', 'bv_5m', 'medrv_5m', 'rk_1m_parzen', 'parkinson', 'garman_klass', 'rogers_satchell', 'regular_sq']:
        v = reg[col]
        rows.append(dict(estimator=col, frequency_min=np.nan, subsampled=False, mean_annualized_vol=float(np.sqrt(252 * v.mean())), median_annualized_vol=float(np.sqrt(252 * max(v.median(), 0))),
                         ratio_to_rv5_ss=float(v.mean() / reg.rv_5m_ss.mean()), corr_log_with_rv5_ss=float(np.corrcoef(np.log(np.maximum(v, 1e-12)), np.log(reg.rv_5m_ss))[0, 1]), mean_offset_cv=np.nan))
    sig = pd.DataFrame(rows)
    write('database/signature-and-estimator-comparison.csv', sig)
    return sig


def main():
    if (OUT / 'database/daily-realized-measures.csv').exists():
        raise RuntimeError('Preserve the completed V27 realized-measure database')
    m = build()
    sig = signature(m)
    reg = m[~m.special_session.astype(bool)]
    summary = dict(recorded_at_utc=now(), sessions=len(m), regular_sessions=len(reg), special_sessions=m.index[m.special_session.astype(bool)].tolist(),
                   sessions_with_missing_minutes=m.index[m.missing_minutes > 0].tolist(), total_missing_minutes=int(m.missing_minutes.sum()),
                   opening_auction_nonzero_sessions=int((m.opening_auction_log.abs() > 1e-12).sum()),
                   max_abs_opening_auction_bp=float(1e4 * m.opening_auction_log.abs().max()),
                   final_discrepancy_bp=dict(mean=float(1e4 * m.final_discrepancy_log.mean()), sd=float(1e4 * m.final_discrepancy_log.std()), max_abs=float(1e4 * m.final_discrepancy_log.abs().max()), zero_sessions=int((m.final_discrepancy_log.abs() < 1e-12).sum())),
                   max_abs_reconciliation_error=float(m.reconciliation_error.abs().max()),
                   mean_variance_shares_regular=dict(overnight_sq=float(reg.overnight_sq.mean() / reg.daily_sq.mean()), rv_5m_ss=float(reg.rv_5m_ss.mean() / reg.daily_sq.mean()),
                                                     regular_sq=float(reg.regular_sq.mean() / reg.daily_sq.mean()), cross_term=float(reg.cross_term.mean() / reg.daily_sq.mean()), final_sq=float(reg.final_sq.mean() / reg.daily_sq.mean())),
                   mean_acf1_1m=float(reg.acf1_1m.mean()), mean_acf1_5m=float(reg.acf1_5m.mean()), mean_zero_frac_1m=float(reg.zero_frac_1m.mean()),
                   sources=[dict(file=str(p.relative_to(ROOT)), sha256=sha(p)) for p in [MINUTES, COVERAGE, DAILY]],
                   availability='A session\'s minute measures are complete at 15:30 IST and the official close at ~15:31; used only for origins on LATER sessions (09:10 native clock).')
    save('database/receipt.json', summary)
    print('HF database:', len(m), 'sessions; reconciliation max', summary['max_abs_reconciliation_error'])
    print(sig.to_string())


if __name__ == '__main__':
    main()
