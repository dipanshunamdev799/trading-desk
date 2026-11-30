"""Finish review tables and source-backed addendum; never write the sealed November 26 run."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .review_20261130 import ROOT, OLD, OUT, AUDIT, csv, save, stamp, sha
from .common import block_intervals


def persistence():
    from .lab import data, case_frame, V26
    m = data()
    original = pd.read_csv(V26 / 'transitions/canonical-transition-cases.csv.gz')
    base = original[original.model.eq('Gaussian_EGARCH')].set_index(['day', 'horizon'])
    frames = {h: case_frame(h).set_index('day') for h in (5,21)}
    identities=[]
    for (day,h), row in base.iterrows():
        i = m.index.get_loc(day)
        r = m.daily_log.iloc[i:i+h].to_numpy()
        split=max(1,h//2)
        first=np.sqrt(252*np.mean(r[:split]**2))
        last=np.sqrt(252*np.mean(r[split:]**2))
        event=bool(first>=row.highcut and last>=row.highcut)
        assert event==bool(row.persist_high_event)
        identities.append(dict(day=day,horizon=h,actual_first_half=first,actual_last_half=last,
                               cut=row.highcut,canonical_event_match=True))
    csv('persistence-target-identities.csv',pd.DataFrame(identities))
    framesource=[]
    for path,source in [(OLD/'models/realized-cases.csv.gz','V27 realized models'),
                        (OLD/'forensics/factorial-cases.csv.gz','V27 original factorial')]:
        t=pd.read_csv(path)
        framesource.append(t[['day','horizon','cohort','model','persist_high_p']].assign(source=source))
    z=np.load(AUDIT/'factorial-additional-laws.npz')
    new=[]
    for key,law in zip(z['keys'],z['values']):
        name,day,hs=str(key).split('|')
        h=int(hs)
        c=frames[h].loc[day]
        p=float(np.mean((law[1]>=c.cut)&(law[2]>=c.cut)))
        new.append(dict(day=day,horizon=h,cohort=c.cohort,model=name,persist_high_p=p,source='November30 completion'))
    framesource.append(pd.DataFrame(new))
    framesource.append(original[['day','horizon','cohort','model','persist_high_p']].assign(source='V26 canonical'))
    t=pd.concat(framesource,ignore_index=True)
    t=t.merge(base[['persist_high_event']].reset_index(),on=['day','horizon'],validate='many_to_one')
    t['persist_high_event']=t.persist_high_event.astype(int)
    t['persist_high_brier']=(t.persist_high_p-t.persist_high_event)**2
    pc=t.persist_high_p.clip(1e-5,1-1e-5)
    t['persist_high_log_loss']=-np.where(t.persist_high_event,np.log(pc),np.log1p(-pc))
    csv('canonical-persistence-cases.csv.gz',t)
    b=t.groupby(['source','horizon','model']).agg(n=('day','size'),event_rate=('persist_high_event','mean'),
        mean_probability=('persist_high_p','mean'),brier=('persist_high_brier','mean'),log_loss=('persist_high_log_loss','mean')).reset_index()
    csv('canonical-persistence-summary.csv',b)


def component_intervals():
    old=pd.read_csv(OLD/'models/har-cases.csv.gz')
    fixed=pd.read_csv(AUDIT/'component-corrected-cases.csv.gz')
    rows=[]
    for h in (5,21):
        cand=fixed[fixed.horizon.eq(h)].set_index('day')
        for ref in ['Gaussian_EGARCH','HAR_tqv5','COMP_two_equation']:
            r=old[old.horizon.eq(h)&old.model.eq(ref)&old.law_form.isin(['lognormal','v26_simulated'])].set_index('day').reindex(cand.index)
            for metric in ['rv_mae','rv_crps','variance_qlike','expand25_brier']:
                diff=r[metric]-cand[metric]
                ci=block_intervals(diff.to_numpy(),21,273011+h+len(ref))
                rows.append(dict(horizon=h,reference=ref,candidate='COMP_two_equation_corrected',metric=metric,
                    early=float(diff[cand.cohort.eq('early')].mean()),later=float(diff[cand.cohort.eq('later')].mean()),**ci))
    csv('component-corrected-intervals.csv',pd.DataFrame(rows))


def supplementary_stability():
    """Same frozen predictions; exclude evaluation months/extremes, without claiming refits."""
    from .lab import case_frame
    old=pd.read_csv(OLD/'forensics/factorial-cases.csv.gz')
    new=pd.read_csv(AUDIT/'factorial-additional-cases.csv.gz')
    arms=pd.concat([old,new],ignore_index=True)
    har=pd.read_csv(OLD/'models/har-cases.csv.gz')
    fixed=pd.read_csv(AUDIT/'component-corrected-cases.csv.gz')
    rows=[]
    for h in (5,21):
        meta=case_frame(h).set_index('day')
        pairs=[]
        for reference,candidate in [('F03','F14'),('F04','F15'),('F03','F06'),('F14','F02')]:
            r=arms[arms.horizon.eq(h)&arms.model.str.startswith(reference+'_')].set_index('day')
            c=arms[arms.horizon.eq(h)&arms.model.str.startswith(candidate+'_')].set_index('day')
            pairs.append((reference,candidate,r,c))
        for reference in ['Gaussian_EGARCH','HAR_tqv5']:
            r=har[har.horizon.eq(h)&har.model.eq(reference)&har.law_form.isin(['lognormal','v26_simulated'])].set_index('day')
            c=fixed[fixed.horizon.eq(h)].set_index('day')
            pairs.append((reference,'COMP_two_equation_corrected',r,c))
        for reference,candidate,r,c in pairs:
            c=c.reindex(r.index)
            mm=meta.reindex(r.index)
            for metric in ['rv_mae','rv_crps','variance_qlike','expand25_brier']:
                d=r[metric]-c[metric]
                phases=[float(d.iloc[p::h].mean()) for p in range(h)]
                months=sorted(set(d.index.str[:7]))
                leave_month=[float(d[d.index.str[:7]!=mo].mean()) for mo in months]
                high=mm.actual_cc>=mm.actual_cc.quantile(.9)
                ci42=block_intervals(d.to_numpy(),42,273011+h+len(reference)+len(candidate))
                rows.append(dict(horizon=h,reference=reference,candidate=candidate,metric=metric,gain=float(d.mean()),
                    n_phases=h,phases_positive=sum(g>0 for g in phases),phase_min=min(phases),phase_max=max(phases),
                    leave_evaluation_month_out_min=min(leave_month),leave_evaluation_month_out_max=max(leave_month),
                    leave_top_decile_evaluation_vol_out=float(d[~high].mean()),
                    lower_block42=ci42['lower'],upper_block42=ci42['upper']))
    csv('supplementary-stability.csv',pd.DataFrame(rows))


def complete_level_metrics():
    """Expose RMSE explicitly, with full rows rather than combining different model winners."""
    from .validation import risk_cases
    from .lab import case_frame, score_rv
    from scipy.special import ndtri
    base=risk_cases()
    extra=pd.read_csv(AUDIT/'factorial-additional-cases.csv.gz')
    fixed=pd.read_csv(AUDIT/'component-corrected-cases.csv.gz')
    frames={h:case_frame(h).set_index('day') for h in (5,21)}
    full=[]
    grid=ndtri((np.arange(1024)+.5)/1024)
    for r in fixed.itertuples():
        c=frames[r.horizon].loc[r.day]
        a=np.sqrt(np.exp(r.log_mean+r.log_sd*grid))
        scores=score_rv(a,None,c.actual_cc,c.anchor,c.cut)
        assert abs(scores['rv_crps']-r.rv_crps)<1e-12
        full.append(dict(day=r.day,horizon=r.horizon,cohort=r.cohort,model=r.model,**scores))
    full=pd.DataFrame(full)
    csv('component-corrected-complete-cases.csv.gz',full)
    t=pd.concat([base,extra,full],ignore_index=True)
    metrics=['rv_mae','rv_se','rv_crps','variance_qlike','variance_qlike_ev','rv_cover80','rv_width80',
             'expand25_brier','expand25_log_loss','expand50_brier','expand50_log_loss',
             'contract20_brier','contract20_log_loss','high_state_brier','enter_high_brier']
    board=t.groupby(['horizon','model'])[metrics].mean().reset_index()
    board['rv_rmse']=np.sqrt(board.rv_se)
    n=t.groupby(['horizon','model']).size().rename('n').reset_index()
    board=board.merge(n,on=['horizon','model'],validate='one_to_one')
    csv('complete-risk-level-distribution-metrics.csv',board)
    bins=[]
    for (h,model),g in t.groupby(['horizon','model']):
        for event in ['expand25','expand50','contract20','high_state','enter_high']:
            valid=g[[event+'_p',event+'_event']].dropna()
            b=np.minimum((valid[event+'_p']*5).astype(int),4)
            for k,v in valid.groupby(b):
                bins.append(dict(horizon=h,model=model,event=event,bin=int(k),n=len(v),
                    mean_probability=float(v[event+'_p'].mean()),event_frequency=float(v[event+'_event'].mean())))
    csv('risk-event-calibration-bins.csv',pd.DataFrame(bins))


def table(t, cols, digits=6):
    t=t[cols]
    lines=['| '+' | '.join(cols)+' |','|'+'---|'*len(cols)]
    for r in t.itertuples(index=False,name=None):
        lines.append('| '+' | '.join(f'{v:.{digits}f}' if isinstance(v,(float,np.floating)) else str(v) for v in r)+' |')
    return '\n'.join(lines)


def reports():
    summary=pd.read_csv(AUDIT/'factorial-complete-summary.csv')
    corrected=pd.read_csv(AUDIT/'component-corrected-summary.csv')
    intervals=pd.read_csv(AUDIT/'factorial-component-intervals.csv')
    law=json.loads((AUDIT/'independent-laws-and-measures.json').read_text())
    pers=pd.read_csv(AUDIT/'canonical-persistence-summary.csv')
    monthly=summary[summary.horizon.eq(21)]
    cols=['model','rv_mae','rv_crps','variance_qlike','rv_cover80','expand25_brier']
    body=f'''# V27 — November 30 statistical addendum

The November 26 V27 study already existed when the current brief was inspected. Its 17 reports and 99 manifest-listed files are preserved. This addendum verifies its principal numerical results, repairs one demonstrated information leak, and completes one mechanism comparison. It supplements, rather than re-dates, the original study.

**The practical result remains: no high-frequency candidate has established a superior protected monthly volatility distribution or new weekly/monthly directional signal.** Gaussian EGARCH remains a staged research candidate. All 2025–2026 data remain research-exposed; this review supplies no independent holdout.

## Independent numerical verification

- V26: 1,052/1,052 manifest entries match. V27: 99/99 match. All 20 original V27 source modules match their archived snapshots.
- {sum(law['law_counts'].values()):,} archived or reconstructed law-score rows checked: 2,892 Realized GARCH/EGARCH simulation laws, 17,352 lognormal HAR laws, 2,410 original V26 reference laws. These are rows across models and overlapping windows, not independent outcomes.
- CRPS was independently calculated as the integral of squared CDF error, rather than with the original pair-distance implementation. Maximum discrepancy: {law['score_errors']['rv_crps']:.3g}; maximum QLIKE discrepancy: {law['score_errors']['variance_qlike']:.3g}; expansion probabilities match exactly.
- All 466 archived sessions independently reconstructed from 174,137 minute records; 2,330 selected estimator values checked. Maximum discrepancy {law['maximum_minute_estimator_error']:.3g}. Three missing minutes retained and flagged. Daily squared-return identity, including the overnight/intraday cross term, agrees within {law['maximum_daily_variance_identity_error']:.3g}.
- Freeze stays November 17, 2026. Later completed observations are used only in the separately documented operational review. Original early/later populations remain 173/92 weekly and 141/76 monthly.
- This audit did not independently regenerate every empirical/gamma HAR law, optimization, full OHLC path or placebo world. Their original code, receipts and hashes remain inspectable. Arithmetic agreement is not evidence of future forecasting skill.
- Preserve the benchmark metric definition: the main variance QLIKE uses `(actual RV / E[RV])^2`; the separately reported `variance_qlike_ev` uses `actual RV^2 / E[RV^2]`. These are distinct point functionals of a full risk law. RV numbers are annualized decimal volatility; 0.032533 is 3.2533 volatility percentage points.

## H02 repair: full-sample closing-adjustment average

The original `component_model` uses `252 * mean(final_sq)` over all 466 sessions when constructing its regular-session training labels. That makes a historical forecast depend slightly on later official-close reconciliation measurements. The original future sentinel changed feature rows only, so it could not detect this label-construction dependency.

The corrected model uses each fully matured training label's own horizon average of `rv_5m_ss + final_sq`; it retains the same component regression, total-return calibration, training window, target and original populations. The labels end before the forecast origin. A source-level poison changes the original model's forecast log-mean by as much as 0.058191 across 11 sampled origins; the corrected model's log-mean and log-SD changes are exactly zero on those same tests. This is a sampled sentinel, not a universal proof.

{table(corrected,['horizon','model','rv_mae','rv_crps','variance_qlike','expand25_brier'])}

The original monthly component CRPS was 0.030617; corrected CRPS is 0.030586. Gaussian EGARCH remains 0.021846 and HF HAR remains 0.028684. The repair removes a real leak without reversing H02's unfavorable result. The affected old component row must not be described as a completely chronological result.

## H10 repair: complete fit × state × noise comparison

The original six cells omit G-parameters/S-state/Student noise and S-parameters/G-state/Gaussian noise. Consequently, F03 → F05 changed both parameters and innovations, despite prose describing it as “parameters only.” Two new arms, F14 and F15, complete all eight cells using the identical V25 random panel, 1,024 paths, historical excursions, monthly fitted parameters and frozen origins. Their 964 additional horizon-specific risk laws, 530 full-path hashes, and executable reconstruction are retained.

Each recursion uses its intended innovation-law centering: E|Z| = sqrt(2/pi) for Gaussian; 0.75 for standardized Student-t(6). The compensation remains `mu_sim = mu + alpha * (0.75 - E|Z|) / (1-beta)` in the unchanged simulator.

Monthly, original protected future close-to-close RV:

{table(monthly,cols)}

Pure parameter swap at fixed Student state and Student noise: F03 0.024021 → F14 0.022824 CRPS. Pure state swap at fixed Student parameters and Student noise: F03 0.024021 → F06 0.022765. Both swaps: F02 0.021782. Their effects interact and should not be added as independent contributions. Pure Gaussian-noise substitution on the Student fit/state gives F04 0.024566, which is worse.

Dependence-aware paired CRPS gains (positive favors candidate; 21-session circular-block percentile intervals):

{table(intervals[intervals.horizon.eq(21)&intervals.metric.eq('rv_crps')],['comparison','reference','candidate','gain','lower','upper','early','later'])}

These are descriptive exposed-history intervals, without cumulative V1–V27 selection adjustment. Several attribution intervals include zero. The evidence supports state and dynamics contributions within this simulator, not a causal economic proof or a new model promotion. F02's tiny aggregate CRPS edge accompanies worse QLIKE, expansion Brier and excessive interval coverage, so it is not a complete-metric winner.

[Supplementary stability](statistical_review/supplementary-stability.csv) includes all 5/21 disjoint-window phases, exclusion of each evaluation month, exclusion of the highest-decile realized-volatility outcomes, and 42-session block intervals for the new comparisons. Evaluation exclusions keep fitted states fixed; they are not training-episode deletion/refit experiments.

## Canonical persistence, now fully scored

[Complete level/distribution metric rows](statistical_review/complete-risk-level-distribution-metrics.csv) now expose **RMSE = sqrt(mean squared RV forecast error)** explicitly alongside MAE, CRPS, both QLIKE conventions, coverage, width and event Brier/log losses. [Event calibration bins](statistical_review/risk-event-calibration-bins.csv) retain counts; they are descriptive bins of overlapping exposed outcomes. The corrected component law has a full [metric casebook](statistical_review/component-corrected-complete-cases.csv.gz), beyond the compact table above.

The old V27 casebooks retained `persist_high_p` but their principal summary displayed mean probabilities, not proper persistence scores. This addendum verifies all 482 original event identities directly from the two future halves and scores all available path-simulating arms. Persistence means **both future halves above the original canonical cut, on all origins**. Entry into high risk remains eligible only when the starting anchor is below the cut; these are different events.

{table(pers[pers.horizon.eq(21)&pers.model.isin(['Gaussian_EGARCH','Student6_EGARCH','RealEGARCH_tqv5','RealGARCH_tqv5','F14_Gparams_Sstate_t6_consistent','F15_Sparams_Gstate_normal_consistent'])],['model','n','event_rate','mean_probability','brier','log_loss'])}

The mean probability is not a Brier score. No persistence law is invented for a HAR marginal RV distribution that does not define the two future half-paths.

## Interpretation and documentation corrections

1. Opening reconciliation is `log(first-minute open / official open)`, as implemented in the database code. The database report reverses that ratio in prose. The implemented identity is correct; no stored values change.
2. The forensic prose says the Gaussian ARCH coefficient is smaller while reporting 0.1639 versus 0.1546. It is larger on that reported average. It also says every innovation swap changes CRPS by at most 0.000187; that bound applies to the Gaussian-fit/Gaussian-state alternatives, not all cells (F03 → F04 differs by 0.000545).
3. A flat volatility-signature curve and a 0.96% zero-return fraction do not prove that staleness, asynchronous constituent updates or measurement noise are immaterial. They are limited diagnostics from minute-sampled index OHLC; spreads and signed order flow are unobserved.
4. Overnight variance shares and persistence differences suggest a possible explanation for the short-horizon versus monthly contrast. They do not establish that one mechanism causes all model differences. The cross term is retained; gap² + intraday RV is a proxy, not an algebraic identity for daily squared return.
5. The old `HAR_RS_sym` comment describes matched parameter counts, but its constructed matrix has four columns versus six for `HAR_RS` after dropping duplicate symmetric columns. Treat it as a simpler symmetry control. It is not a full complexity-matched identification of downside information.
6. The old Budget “as-announced” sensitivity perturbs input measures and keeps the original observed-session target/population. It is not a complete re-estimation of every calendar-dependent model without February 1. The observed-session database includes that Budget session; original benchmarks remain unchanged.
7. “Not supported” means these experiments did not establish incremental predictive value. It does not prove that all high-frequency information is useless. The same-clock 10:15 remaining-session result (QLIKE gain 0.019196, interval [0.006339, 0.032622]) and the GIFT overnight result remain narrower exposed-history findings.
8. The Realized-EGARCH daily-squared-return measurement control has 19/20 optimizer-success flags in the archived run; its HF-measure counterparts and Realized GARCH have 20/20. Preserve that fitting limitation when comparing these arms. This review did not silently refit the failed control or change its old score.

## Evidence and reproducibility

The operational repair lane also now has an exact stateless V24 rolling adapter: **`shape_rolling_median_idr`**, distinct from `rolling_frequency` and `shape_rolling_mean_variance`. It selects the last 126 fully matured 2025+ India 21-session outcomes before the origin's 08:55 IST snapshot, then maps the donor log-return median and interdecile range to the exact `anchor_aggregate_position` parent. All 217 original monthly laws reproduce within 3e-12 atom/2e-12 weight tolerance: CRPS **0.022704702**, Brier **0.212336855**. All 217 future-donor poison tests leave the forecast law byte-identical. [Replay receipt](statistical_review/v24-rolling-replay.json) and [donor recipes](statistical_review/v24-rolling-donor-recipes.json) are retained. This is an endpoint transformation, not a joint OHLC path model. It is staged only: source-bound current donor continuation and the exact current parent must pass before issuance. It is not added to the frozen prospective panel by this review.

[Original 17-report study](../../2026-11-26/run-001/README.md) · [Review intent](statistical_review/review-intent.json) · [Independent checks](statistical_review/independent-laws-and-measures.json) · [Manifest checks](statistical_review/manifest-checks.csv) · [Corrected component casebook](statistical_review/component-corrected-cases.csv.gz) · [Source-level sentinels](statistical_review/component-source-future-sentinels.csv) · [Complete factorial](statistical_review/factorial-complete-summary.csv) · [New risk laws](statistical_review/factorial-additional-laws.npz) · [Canonical persistence scores](statistical_review/canonical-persistence-summary.csv).

Commands: `python -X utf8 -W ignore -m research.nifty_forecast_v27.review_20261130` (refuses to overwrite a completed review) and `python -X utf8 -W ignore -m research.nifty_forecast_v27.review_addendum_20261130`. Preserve the source snapshot and use a new output run to repeat the primary review. No order or live-issuance interfaces are used by either statistical review module.
'''
    (OUT/'V27_STATISTICAL_REVIEW_ADDENDUM.md').write_text(body,encoding='utf-8')
    save('addendum-completion.json',dict(recorded_at_utc=stamp(),source_sha256=sha(Path(__file__)),
        persistence_events_independently_verified=482,original_run_overwritten=False))


def main():
    persistence()
    component_intervals()
    supplementary_stability()
    complete_level_metrics()
    reports()
    print('Addendum and canonical persistence scores written',flush=True)


if __name__=='__main__':
    main()
