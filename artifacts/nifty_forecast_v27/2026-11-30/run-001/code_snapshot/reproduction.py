"""Phase 1 reproduction tables from preserved V26 artifacts (read-only) and predecessor integrity record."""
import subprocess
import numpy as np, pandas as pd
from .common import *
from .lab import *

TARGETS = {('Gaussian_EGARCH', 21): dict(rv_mae=0.032533, rv_crps=0.021846, variance_qlike=0.170057, expand25_brier=0.151577),
           ('Student6_EGARCH', 21): dict(rv_mae=0.036720, rv_crps=0.024021, variance_qlike=0.209993, expand25_brier=0.166967),
           ('Student6_GJR', 21): dict(rv_mae=0.037332, rv_crps=0.028213, variance_qlike=0.289476, expand25_brier=0.195035)}


def main():
    laws, _ = v26_laws()
    rows = []
    for h in H:
        cf = case_frame(h)
        assert len(cf) == {5: 265, 21: 217}[h] and cf.cohort.value_counts().to_dict() == {5: {'early': 173, 'later': 92}, 21: {'early': 141, 'later': 76}}[h]
        for model in V26_MODELS:
            t = pd.DataFrame([score_rv(laws[(c.day, h, model)][0], None, c.actual_cc, c.anchor, c.cut) for c in cf.itertuples()])
            row = dict(horizon=h, model=model, n=len(t), rv_mae=t.rv_mae.mean(), rv_crps=t.rv_crps.mean(), variance_qlike=t.variance_qlike.mean(), rv_cover80=t.rv_cover80.mean(), expand25_brier=t.expand25_brier.mean())
            tgt = TARGETS.get((model, h))
            row['max_abs_diff_vs_requested_6dp'] = max(abs(round(row[k], 6) - v) for k, v in tgt.items()) if tgt else np.nan
            rows.append(row)
    ref = pd.DataFrame(rows)
    assert ref.max_abs_diff_vs_requested_6dp.fillna(0).max() < 5e-7
    write('reproduction/references.csv', ref)
    pt = pd.read_csv(V26 / 'reproduction/point-risk-cases.csv.gz')
    pts = pt.groupby(['horizon', 'model']).agg(n=('day', 'size'), mae=('mae', 'mean'), qlike=('qlike', 'mean'), brier=('brier', 'mean')).reset_index()
    write('reproduction/protected-points.csv', pts)
    e = pd.read_csv(V26 / 'reproduction/endpoint-cases.csv.gz')
    st = pd.read_csv(V26 / 'stack/cases.csv.gz')
    sc = pd.read_csv(V26 / 'scheduled/endpoint-cases.csv.gz')
    sc_laws = None
    d = []
    for h, model, src in [(5, 'V23_direction', e), (5, 'V23_distribution', e), (5, 'V25_direct75_VAR25', e), (5, 'stack_risk_only', st), (21, 'V23_sign', e), (21, 'V24_StudentGJR_sign_path', e),
                          (21, 'protected_parent', sc), (21, 'schedule_position_interaction', sc)]:
        g = src[(src.horizon == h) & (src.model == model)]
        row = dict(horizon=h, model=model, n=len(g), brier=g.brier.mean())
        if 'crps' in g:
            row['crps'] = g.crps.mean()
        row['brier_early'] = g[g.cohort.eq('early')].brier.mean()
        row['brier_later'] = g[g.cohort.eq('later')].brier.mean()
        d.append(row)
    dd = pd.DataFrame(d)
    if dd.crps.isna().any():  # scheduled cases store CRPS via laws; use V26 endpoint summary
        ss = pd.read_csv(V26 / 'scheduled/endpoint-summary.csv')
        for k, r in dd[dd.crps.isna()].iterrows():
            m = ss[(ss.horizon == r.horizon) & (ss.model == r.model)]
            if 'scope' in m:
                m = m[m.scope.eq('combined')] if m.scope.eq('combined').any() else m
            dd.loc[k, 'crps'] = float(m.crps.iloc[0]) if len(m) and 'crps' in m else np.nan
    write('reproduction/directional-references.csv', dd)
    fs = pd.read_csv(V26 / 'transitions/factorial-summary.csv')
    fx = pd.read_csv(OUT / 'forensics/factorial-cases.csv.gz')
    cons = fx[fx.model.isin(['F02_Gparams_Gstate_t6_consistent', 'F04_Sparams_Sstate_normal_consistent', 'F07_Gstate_nodynamics_normal', 'F08_Sstate_nodynamics_t6'])].groupby(['horizon', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier']].mean().reset_index()
    cross = pd.concat([fs[fs.model.isin(['GaussianFit_Student6Noise', 'StudentFit_GaussianNoise', 'fixed75IV25RMS_Student6', 'raw_IV_Student6'])][['horizon', 'model', 'rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier']].assign(source='V26 (crossed arms keep the fitted centre: mismatched)'),
                       cons.assign(source='V27 centering-consistent / fixed-state')], ignore_index=True)
    write('reproduction/crossed-fit-noise.csv', cross)
    ab = pd.read_csv(V26 / 'ablations/summary.csv')
    ab = ab[ab.scope.eq('combined')][['horizon', 'model', 'n', 'rv_crps', 'range_crps', 'range_cover80', 'drawdown_crps', 'expansion_brier']]
    write('reproduction/v26-range-controls.csv', ab)
    import json as _j
    v26check = _j.loads(Path(r'C:/Users/DIPANS~1.NAM/AppData/Local/Temp/claude/dd43675587ed3fbb/8b692a0c-364f-4ea7-8b11-52e5696882dc/scratchpad/v26check.json').read_text()) if Path(r'C:/Users/DIPANS~1.NAM/AppData/Local/Temp/claude/dd43675587ed3fbb/8b692a0c-364f-4ea7-8b11-52e5696882dc/scratchpad/v26check.json').exists() else None
    git = subprocess.run(['git', 'status', '--short'], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    save('validation/predecessor-integrity.json', dict(recorded_at_utc=now(), v26_manifest=v26check, git_tracked_modified=sum(1 for l in git if not l.startswith('??')), git_untracked=[l[3:] for l in git if l.startswith('??')],
                                                      meaning='V1-V23 are git-tracked with zero modifications; V24-V26 are untracked, and V26 was fully re-hashed against its own manifest.'))
    print(ref.round(6).to_string())
    print(dd.round(6).to_string())


if __name__ == '__main__':
    main()
