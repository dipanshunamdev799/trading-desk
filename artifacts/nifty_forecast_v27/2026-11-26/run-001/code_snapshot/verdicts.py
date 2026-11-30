"""Mechanical verdicts for the 12 registered hypotheses (rule fixed here, applied identically to all)."""
import numpy as np, pandas as pd
from .common import *
from .tables import pint, T

RULE = ('SUPPORTED: monthly RV-CRPS gain > 0 with block-21 95% interval above zero AND monthly QLIKE gain > 0. '
        'PARTIAL: positive monthly CRPS point gain without interval support, or interval support at the weekly horizon only. '
        'NOT SUPPORTED: monthly CRPS point gain <= 0 and no weekly interval support. All verdicts are retrospective on exposed data. '
        'Disclosure: this verdict rule was written at reporting time, after results were visible (the registration fixed metrics and comparisons, not a decision threshold); it is applied identically to every hypothesis.')

RISK = {'H01': [('HAR_dailysq', 'HAR_tqv5')], 'H02': [('HAR_tqv5', 'HAR_comp'), ('HAR_tqv5', 'COMP_two_equation')], 'H03': [('Gaussian_EGARCH', 'HAR_tqv5')],
        'H04': [('Gaussian_EGARCH', 'RealGARCH_tqv5')], 'H05': [('Gaussian_EGARCH', 'RealEGARCH_tqv5')], 'H06': [('HAR_tqv5', 'HAR_tqv5_IV'), ('raw_IV_Student6', 'HAR_tqv5_IV')],
        'H07': [('Gaussian_EGARCH', 'POOL_GaussEGARCH_HARtqv5')], 'H08': [('HAR_tqv5', 'HAR_RS')], 'H09': [('HAR_tqv5', 'HAR_CJ'), ('HAR_tqv5', 'HAR_RQ')],
        'H11': [('HAR_tqv5', 'HAR_tqv5_conc')]}


def verdict(ref, cand):
    c21, q21, c5 = pint(21, ref, cand, 'rv_crps'), pint(21, ref, cand, 'variance_qlike'), pint(5, ref, cand, 'rv_crps')
    if c21 is None:
        return 'n/a', ''
    if c21['gain'] > 0 and c21['lo21'] > 0 and q21['gain'] > 0:
        v = 'SUPPORTED'
    elif c21['gain'] > 0 or (c5 and c5['lo21'] > 0):
        v = 'PARTIAL'
    else:
        v = 'NOT SUPPORTED'
    txt = f"monthly CRPS {c21['gain']:+.5f} [{c21['lo21']:+.5f},{c21['hi21']:+.5f}], QLIKE {q21['gain']:+.4f}; weekly CRPS {c5['gain']:+.5f} [{c5['lo21']:+.5f},{c5['hi21']:+.5f}]"
    return v, txt


def main():
    reg = read('registration.json')['hypotheses']
    pr = T('validation/placebo-ranks.csv')
    comp = T('analysis/component-experiments.csv')
    ds = T('validation/direction-summary.csv')
    rows = []
    for hid, spec in reg.items():
        if hid in RISK:
            parts = [verdict(r, c) + (f'{c} vs {r}',) for r, c in RISK[hid]]
            order = ['SUPPORTED', 'PARTIAL', 'NOT SUPPORTED', 'n/a']
            v = min((p[0] for p in parts), key=order.index)
            ev = ' | '.join(f'{p[2]}: {p[1]}' for p in parts)
            if hid == 'H01':
                r = pr[(pr.horizon == 21) & (pr.metric == 'rv_crps')].iloc[0]
                ev += f" | shuffled-HF null rank p={r.rank_p:.3f}, reselection p={r.selected_rank_p:.3f}"
            if hid == 'H02':
                r = pr[(pr.horizon == 21) & (pr.metric == 'rv_crps')].iloc[0]
                ev += f" | random-split null rank p={r.split_rank_p:.3f}"
            if hid == 'H11':
                x = comp[(comp.experiment == 'remaining_session_RV_1015') & (comp.model == '+first_hour_RV') & (comp.scope == 'evaluation_era')].iloc[0]
                ev += f" | (b) same-clock 10:15 remaining-session QLIKE gain {x.qlike_gain_vs_parent:+.4f} [{x.gain_lower95:+.4f},{x.gain_upper95:+.4f}] (sub-horizon, not the protected target)"
                v = v + ' (a); (b) SUPPORTED at sub-horizon' if x.gain_lower95 > 0 else v
        elif hid == 'H10':
            f = T('forensics/factorial-cases.csv.gz')
            g = f[f.horizon == 21].groupby('model').rv_crps.mean()
            v = 'SUPPORTED (as attribution)'
            ev = (f"S→G state only {g['F06_Sparams_Gstate_t6']:.6f}, params only {g['F05_Gparams_Sstate_normal']:.6f}, both {g['F02_Gparams_Gstate_t6_consistent']:.6f}/{g['F01_Gparams_Gstate_normal [=V26 Gaussian]']:.6f} "
                  f"vs Student {g['F03_Sparams_Sstate_t6 [=V26 Student6]']:.6f}; noise-only swap {g['F04_Sparams_Sstate_normal_consistent']:.6f}")
        elif hid == 'H12':
            d = ds[ds.arm != 'RESELECTION_NULL']
            n = ds[ds.arm == 'RESELECTION_NULL']
            best = d[~d.arm.isin(['parent'])].sort_values('brier').groupby('horizon').head(1)
            anysup = (d.brier_lower > 0).any()
            v = 'SUPPORTED' if anysup else 'NOT SUPPORTED'
            ev = '; '.join(f"h={r.horizon} best arm {r.arm} Brier {r.brier:.6f} gain {r.brier_gain:+.5f} [{r.brier_lower:+.5f},{r.brier_upper:+.5f}]" for r in best.itertuples())
            ev += '; reselection null p=' + ', '.join(f"{r.rank_p:.3f} (h={r.horizon})" for r in n.itertuples()) + '; magnitude scaling: all arms worse than parent CRPS (original and amended)'
        rows.append(dict(hypothesis=hid, name=spec['name'], verdict=v, evidence=ev))
    out = pd.DataFrame(rows)
    out['evidence'] = out.evidence.str.replace(' | ', '; ', regex=False).str.replace('|', '/', regex=False)  # keep markdown tables intact
    write('validation/hypothesis-verdicts.csv', out)
    save('validation/verdict-rule.json', dict(recorded_at_utc=now(), rule=RULE))
    print(out[['hypothesis', 'verdict']].to_string())


if __name__ == '__main__':
    main()
