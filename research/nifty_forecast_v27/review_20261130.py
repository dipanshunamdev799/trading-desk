"""Non-overwriting V27 review: independent law audit and repairs to H02/H10.

Run from the repository with python -m research.nifty_forecast_v27.review_20261130.
The November 26 run is read-only. This module writes only to the November 30 run.
No network, task scheduler, live issue, or order interfaces are imported here.
"""
from pathlib import Path
import copy
import datetime as dt
import hashlib
import json
import sys

import joblib
import numpy as np
import pandas as pd
from scipy.special import ndtri

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / 'artifacts/nifty_forecast_v27/2026-11-26/run-001'
OUT = ROOT / 'artifacts/nifty_forecast_v27/2026-11-30/run-001'
AUDIT = OUT / 'statistical_review'


def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save(name, x):
    p = (AUDIT / name).resolve()
    assert p.is_relative_to(AUDIT.resolve())
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, indent=2, allow_nan=False), encoding='utf-8')


def csv(name, x):
    p = (AUDIT / name).resolve()
    assert p.is_relative_to(AUDIT.resolve())
    p.parent.mkdir(parents=True, exist_ok=True)
    x.to_csv(p, index=False)


def registration():
    AUDIT.mkdir(parents=True, exist_ok=True)
    p = AUDIT / 'review-intent.json'
    if p.exists():
        raise RuntimeError('Preserve the completed review; use a new run for another review')
    save(p.name, dict(recorded_before_new_calculations_utc=stamp(),
        original_manifest_sha256=sha(OLD / 'manifest.json'),
        brief_sha256=sha(Path(r'C:\Users\dipanshu.namdev\.codex\attachments\9b4099e6-7ebe-4d35-86ea-922bc1415edb\Pasted text.txt')),
        scope='Verify existing November 26 V27; do not overwrite it or relabel it as a newly executed study.',
        existing_hypotheses=['H02 component decomposition', 'H10 fit/state/noise attribution'],
        corrections=['H02 removes the full-sample mean closing-adjustment variance from historical training labels; use each matured label own future regular RV plus own closing adjustment variance.',
                     'H10 adds the two missing cells Gparams/Sstate/t6 and Sparams/Gstate/normal, completing the 2x2x2 factorial. Existing six cells remain unchanged.'],
        no_new_primary_hypotheses=True, exposed_data=True, independent_holdout=False,
        decisions='No model promotion, no new prospective panel membership, no 2027 target or pre-2025 observation.',
        verification='Independent CDF-integral CRPS, direct event sums, source hashes, source-level future poisoning, chronological label checks.'))


def integrity():
    rows = []
    for version in (26, 27):
        base = ROOT / f'artifacts/nifty_forecast_v{version}/2026-11-26/run-001'
        j = json.loads((base / 'manifest.json').read_text(encoding='utf-8-sig'))
        files = j['files']
        if isinstance(files, dict):
            files = [dict(path=k, **(v if isinstance(v, dict) else dict(sha256=v))) for k, v in files.items()]
        for x in files:
            p = base / x['path']
            rows.append(dict(version=version, path=x['path'], present=p.is_file(),
                bytes_ok=p.is_file() and ('bytes' not in x or p.stat().st_size == x['bytes']),
                hash_ok=p.is_file() and sha(p) == x['sha256']))
        print('manifest checked', version, len(files), flush=True)
    r = pd.DataFrame(rows)
    csv('manifest-checks.csv', r)
    assert r[['present', 'bytes_ok', 'hash_ok']].all().all()
    src = []
    for p in sorted((OLD / 'code_snapshot').glob('*.py')):
        live = ROOT / 'research/nifty_forecast_v27' / p.name
        src.append(dict(file=p.name, sha256=sha(p), current_source_match=sha(p) == sha(live)))
    csv('source-snapshot-checks.csv', pd.DataFrame(src))
    assert all(x['current_source_match'] for x in src)
    return dict(manifest_files=len(r), manifests={str(v): int((r.version == v).sum()) for v in (26, 27)},
                current_sources_checked=len(src), all_passed=True)


def cdf_crps(a, y, weights=None):
    """Exact integral of (F(x)-1{x>=y})^2, distinct from the original pair-distance formula."""
    a = np.asarray(a, float)
    w = np.ones(len(a)) / len(a) if weights is None else np.asarray(weights, float) / np.sum(weights)
    order = np.argsort(a)
    a, w = a[order], w[order]
    knots = np.sort(np.r_[a, y])
    ix = np.searchsorted(a, knots[:-1], side='right')
    f = np.r_[0., np.cumsum(w)][ix]
    return float(np.sum(np.diff(knots) * (f - (knots[:-1] >= y)) ** 2))


def independent_scores(a, actual, anchor, cut, w=None):
    a = np.asarray(a, float)
    assert np.isfinite(a).all() and (a >= 0).all()
    w = np.full(len(a), 1 / len(a)) if w is None else np.asarray(w) / np.sum(w)
    mean = float(a @ w)
    q = (actual / mean) ** 2
    p = float(w @ (a >= 1.25 * anchor))
    return dict(rv_mean=mean, rv_mae=abs(mean - actual), rv_crps=cdf_crps(a, actual, w),
                variance_qlike=float(q - np.log(q) - 1), expand25_p=p,
                expand25_brier=(p - (actual >= 1.25 * anchor)) ** 2,
                high_state_p=float(w @ (a >= cut)))


def laws_and_database():
    from .lab import case_frame, v26_laws
    frames = {h: case_frame(h).set_index('day') for h in (5, 21)}
    original, _ = v26_laws()
    hc = pd.read_csv(OLD / 'models/har-cases.csv.gz')
    rc = pd.read_csv(OLD / 'models/realized-cases.csv.gz')
    z = np.load(OLD / 'models/realized-rv-laws.npz')
    rz = {str(k): v for k, v in zip(z['keys'], z['values'])}
    maximum = {}
    counts = {}
    def check(row, atoms, weights=None):
        c = frames[int(row.horizon)].loc[row.day]
        sc = independent_scores(atoms, c.actual_cc, c.anchor, c.cut, weights)
        for metric, value in sc.items():
            if hasattr(row, metric):
                d = abs(value - float(getattr(row, metric)))
                maximum[metric] = max(maximum.get(metric, 0.), d)
                assert d < 1e-10, (row.model, row.day, metric, value, getattr(row, metric))
        counts[row.law_form] = counts.get(row.law_form, 0) + 1
    for row in rc.itertuples():
        check(row, rz[f'{row.model}|{row.day}|{row.horizon}'][0])
    grid = ndtri((np.arange(1024) + .5) / 1024)
    for row in hc[hc.law_form.isin(['lognormal', 'v26_simulated'])].itertuples():
        a = np.sqrt(np.exp(row.log_mean + row.log_sd * grid)) if row.law_form == 'lognormal' else original[(row.day, int(row.horizon), row.model)][0]
        check(row, a)
    csv('law-score-maximum-errors.csv', pd.DataFrame([dict(metric=k, max_abs_error=v) for k, v in maximum.items()]))
    # Independent direct checks of the entire retained minute sample, not just report values.
    m = pd.read_csv(OLD / 'database/daily-realized-measures.csv', index_col=0)
    b = ROOT / 'artifacts/nifty_forecast_v26/2026-11-26/run-001/database'
    q = np.load(b / 'intraday-minute-quotes.npz')
    cov = pd.read_csv(b / 'intraday-day-coverage.csv').set_index('day')
    errs, missing = [], 0
    for day in m.index:
        sel = (q['days'] == day) & q['eligible'] & ~q['conflicting']
        times, ohlc = q['start_utc_ns'][sel], q['ohlc'][sel]
        order = np.argsort(times)
        times, ohlc = times[order], ohlc[order]
        c = cov.loc[day]
        start = pd.Timestamp(f'{day} {c.expected_start}', tz='Asia/Kolkata').tz_convert('UTC').value
        ts = start + np.arange(int(c.expected_minutes)) * 60_000_000_000
        close = pd.Series(ohlc[:, 3], index=times).reindex(ts)
        missing += int(close.isna().sum())
        p = np.r_[ohlc[0, 0], close.ffill().to_numpy()]
        one = np.log(p[1:] / p[:-1])
        offset_vars = []
        for off in range(5):
            indices = np.unique(np.r_[0, np.arange(off, len(p), 5), len(p)-1])
            r = np.log(p[indices[1:]] / p[indices[:-1]])
            offset_vars.append(float(r @ r))
        r5ix = np.unique(np.r_[np.arange(0, len(p), 5), len(p)-1])
        r5 = np.log(p[r5ix[1:]] / p[r5ix[:-1]])
        estimates = dict(rv_1m=float(one @ one), rv_5m_ss=float(np.mean(offset_vars)),
                         rs_pos_5m=float(np.sum(r5[r5>0]**2)), rs_neg_5m=float(np.sum(r5[r5<0]**2)),
                         final_discrepancy_log=float(np.log(m.at[day, 'close']/p[-1])))
        for metric, value in estimates.items():
            errs.append(dict(day=day, metric=metric, abs_error=abs(value-m.at[day, metric])))
    e = pd.DataFrame(errs)
    assert e.abs_error.max() < 1e-11
    csv('minute-measure-checks.csv', e)
    identity = m.daily_sq - m.overnight_sq - m.regular_sq - m.cross_term
    assert identity.abs().max() < 1e-12
    save('independent-laws-and-measures.json', dict(recorded_at_utc=stamp(), law_counts=counts,
        score_errors=maximum, minute_days=len(m), raw_minute_rows=len(q['days']),
        minute_estimates_checked=len(e), maximum_minute_estimator_error=float(e.abs_error.max()),
        missing_minutes=missing, maximum_daily_variance_identity_error=float(identity.abs().max()),
        first_day=str(m.index.min()), last_day=str(m.index.max()),
        limitations='Scores checked against archived laws; this is arithmetic/custody verification, not independent predictive validation. Gamma, empirical HAR and full joint paths are separately reconstructible; not all are independently reconstructed in this law-score sweep.'))
    return frames


def component_predictions(m, h, cf, kind):
    """H02 repair: each fully matured label has its own closing adjustment, no global average."""
    from .har import features, train_index
    X = features('HAR_comp', m)
    n = len(m)
    y = {k: np.full(n, np.nan) for k in ('on', 'reg', 'cc')}
    for i in range(n-h+1):
        sl = m.iloc[i:i+h]
        y['on'][i] = np.log(max(252*sl.overnight_sq.mean(), 1e-6))
        reg = 252*(sl.rv_5m_ss.mean() + (sl.final_sq.mean() if kind == 'corrected' else m.final_sq.mean()))
        y['reg'][i] = np.log(reg)
        y['cc'][i] = np.log(252*sl.daily_sq.mean())
    rows = []
    for c in cf.itertuples():
        i = int(c.i)
        tr = train_index(i, h)
        tr = tr[np.isfinite(X[tr]).all(axis=1)]
        assert tr[-1] + h - 1 < i
        A = np.c_[np.ones(len(tr)), X[tr]]
        xi = np.r_[1., X[i]]
        terms, atorigin = [], []
        for key in ('on', 'reg'):
            b = np.linalg.lstsq(A, y[key][tr], rcond=None)[0]
            e = y[key][tr] - A @ b
            terms.append(np.exp(A @ b + e.var()/2))
            atorigin.append(np.exp(xi @ b + e.var()/2))
        S = np.log(terms[0]+terms[1])
        C = np.c_[np.ones(len(tr)), S]
        b = np.linalg.lstsq(C, y['cc'][tr], rcond=None)[0]
        e = y['cc'][tr] - C @ b
        mu = float(np.r_[1., np.log(sum(atorigin))] @ b)
        sd = float(e.std()*np.sqrt(len(tr)/(len(tr)-2)))
        atoms = np.sqrt(np.exp(mu+sd*ndtri((np.arange(1024)+.5)/1024)))
        actual = np.sqrt(252*m.daily_sq.iloc[i:i+h].mean())
        sc = independent_scores(atoms, actual, c.anchor, c.cut)
        rows.append(dict(day=c.day, horizon=h, cohort=c.cohort, model='COMP_two_equation_'+kind,
                         log_mean=mu, log_sd=sd, train_last=int(tr[-1]),
                         last_label_session=str(m.index[int(tr[-1])+h-1]), **sc))
    return pd.DataFrame(rows)


def component_repair(frames):
    from .lab import data
    m = data().copy()
    rows, sentinels = [], []
    old = pd.read_csv(OLD / 'models/har-cases.csv.gz')
    for h in (5, 21):
        cf = frames[h].reset_index()
        same = component_predictions(m, h, cf, 'original')
        ref = old[(old.horizon==h)&(old.model=='COMP_two_equation')].set_index('day')
        assert np.max(np.abs(same.log_mean.to_numpy()-ref.loc[same.day,'log_mean'].to_numpy())) < 1e-10
        fixed = component_predictions(m, h, cf, 'corrected')
        rows.append(fixed)
        # Poison only unobserved measurements. All training labels are fully matured.
        for c in cf.iloc[::50].itertuples():
            mm = m.copy()
            for col in ('final_sq', 'rv_5m_ss', 'overnight_sq', 'daily_sq'):
                a = mm[col].to_numpy().copy()
                a[c.i:] = a[c.i:]*100 + 1e-4
                mm[col] = a
            one = cf[cf.day.eq(c.day)]
            orig0 = same[same.day.eq(c.day)].iloc[0]
            orig1 = component_predictions(mm, h, one, 'original').iloc[0]
            fix0 = fixed[fixed.day.eq(c.day)].iloc[0]
            fix1 = component_predictions(mm, h, one, 'corrected').iloc[0]
            sentinels.append(dict(day=c.day, horizon=h,
                original_abs_log_mean_change=abs(orig1.log_mean-orig0.log_mean),
                corrected_abs_log_mean_change=abs(fix1.log_mean-fix0.log_mean),
                corrected_abs_log_sd_change=abs(fix1.log_sd-fix0.log_sd)))
    t = pd.concat(rows, ignore_index=True)
    csv('component-corrected-cases.csv.gz', t)
    csv('component-source-future-sentinels.csv', pd.DataFrame(sentinels))
    assert max(x['corrected_abs_log_mean_change'] for x in sentinels) < 1e-12
    assert max(x['corrected_abs_log_sd_change'] for x in sentinels) < 1e-12
    csv('component-corrected-summary.csv', t.groupby(['horizon','model'])[['rv_mae','rv_crps','variance_qlike','expand25_brier']].mean().reset_index())
    print('H02 corrected and sentinel checked', len(t), flush=True)


def factorial_completion(frames):
    from .lab import data, V25, V26
    from .forensics import original, normal_filter, center_mu, rv_of, NORMAL_ABS, STUDENT6_ABS
    from .lab import score_rv
    m = joblib.load(V26 / 'database/preparation.joblib')['frame']
    states = joblib.load(V25 / 'models/preparation.joblib')['states']
    gf = json.loads((V26 / 'transitions/gaussian-monthly-fits.json').read_text())
    daily = m.daily_log.to_numpy()
    days = sorted(set(frames[5].index) | set(frames[21].index))
    rows, hashes, laws, keys = [], [], [], []
    for num, day in enumerate(days):
        i = m.index.get_loc(day)
        s = states[i]
        f = gf[day[:7]]
        G = copy.deepcopy(f['parameters'])
        Gstate = float(normal_filter(100*daily[int(f['training'][0]):i], G, G['initial'])[-1])/1e4
        S = s['process']['egarch']
        panel = original.common_random(i, 1024)
        for name, p, state, e, noise in [
            ('F14_Gparams_Sstate_t6_consistent', G, S['next_variance'], STUDENT6_ABS, 'student'),
            ('F15_Sparams_Gstate_normal_consistent', S, Gstate, NORMAL_ABS, 'normal')]:
            ss = copy.deepcopy(s)
            ss['process']['egarch'] = dict(mu=center_mu(p,e), beta=p['beta'],alpha=p['alpha'], leverage=p['leverage'],next_variance=state)
            pnl = dict(panel)
            pnl['normal'] = panel[noise]
            path, rec = original.simulate(ss, m, i, 'V27_zero_egarch_normal', random=pnl)
            hashes.append(dict(day=day, model=name, path_sha256=rec['path_sha256']))
            for h in (5,21):
                if day not in frames[h].index:
                    continue
                c = frames[h].loc[day]
                a, first, last = rv_of(path,h)
                scores = score_rv(a,None,c.actual_cc,c.anchor,c.cut)
                independent = independent_scores(a,c.actual_cc,c.anchor,c.cut)
                assert max(abs(scores[k]-v) for k,v in independent.items()) < 1e-11
                rows.append(dict(day=day,horizon=h,cohort=c.cohort,model=name,**scores))
                laws.append(np.stack([a,first,last]))
                keys.append(f'{name}|{day}|{h}')
        if (num+1)%50==0:
            print('H10 factorial completion',num+1,'/',len(days),flush=True)
    t = pd.DataFrame(rows)
    csv('factorial-additional-cases.csv.gz',t)
    csv('factorial-additional-path-hashes.csv',pd.DataFrame(hashes))
    np.savez_compressed(AUDIT/'factorial-additional-laws.npz',keys=np.array(keys),values=np.stack(laws))
    old = pd.read_csv(OLD/'forensics/factorial-cases.csv.gz')
    old = old[old.model.str.startswith(('F01_','F02_','F03_','F04_','F05_','F06_'))]
    allcells = pd.concat([old,t],ignore_index=True)
    mets = ['rv_mae','rv_crps','variance_qlike','rv_cover80','expand25_brier']
    csv('factorial-complete-summary.csv', allcells.groupby(['horizon','model'])[mets].mean().reset_index())
    csv('factorial-complete-cohorts.csv', allcells.groupby(['horizon','model','cohort'])[mets].mean().reset_index())
    from .common import block_intervals
    pairs = [('parameters_t6_Sstate','F03','F14'),('parameters_normal_Sstate','F04','F05'),
             ('state_t6_Sparams','F03','F06'),('state_normal_Sparams','F04','F15'),
             ('noise_Sparams_Sstate','F03','F04'),('noise_Gparams_Sstate','F14','F05'),
             ('noise_Sparams_Gstate','F06','F15'),('noise_Gparams_Gstate','F02','F01')]
    intervals=[]
    for h in (5,21):
        for label,ref,cand in pairs:
            r=allcells[(allcells.horizon==h)&allcells.model.str.startswith(ref+'_')].set_index('day')
            c=allcells[(allcells.horizon==h)&allcells.model.str.startswith(cand+'_')].set_index('day').reindex(r.index)
            for metric in ['rv_crps','rv_mae','variance_qlike','expand25_brier']:
                d=(r[metric]-c[metric]).to_numpy()
                ci=block_intervals(d,21,273011+h+len(label))
                intervals.append(dict(horizon=h,comparison=label,reference=ref,candidate=cand,metric=metric,
                    early=float((r[metric]-c[metric])[r.cohort.eq('early')].mean()),
                    later=float((r[metric]-c[metric])[r.cohort.eq('later')].mean()),**ci))
    csv('factorial-component-intervals.csv',pd.DataFrame(intervals))
    print('H10 complete eight cells; new laws',len(t),flush=True)


def main():
    registration()
    result=integrity()
    frames=laws_and_database()
    component_repair(frames)
    factorial_completion(frames)
    result['finished_at_utc']=stamp()
    result['source_sha256']=sha(Path(__file__))
    save('completion.json',result)
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main()
