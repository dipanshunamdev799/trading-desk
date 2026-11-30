"""Write the 17 V27 reports from saved result tables only (no fitting, no new forecasts)."""
import numpy as np, pandas as pd
from .common import *
from .tables import *

DATA_NOTE = 'All fitted observations are 2025-01-01 to 2026-11-17 (466 official sessions; 174,137 authenticated one-minute rows). No pre-2025 data, no fitted pre-2025 state, no 2027 target, no orders. All history is research-exposed through V1–V26; V27 statistics do not remove cumulative selection effects.'
HM = ['Gaussian_EGARCH', 'Student6_EGARCH', 'Student6_GJR', 'raw_IV_Student6', 'fixed75IV25RMS_Student6']


def r01():
    s = T('operations/status.json')
    chk = pd.DataFrame(s['checks'])[['check', 'passed']]
    pend = pd.DataFrame(s['pending_settlements'])
    st = T('operations/staged-gaussian-egarch-candidate.json')
    body = f"""
Checked {s['checked_at_ist']} (IST). **The existing V26 forecast-only operation is intact, unmodified and was not duplicated: {s['passed']}/{s['total']} static checks pass, no new scheduler was created, no forecast was issued by V27, nothing was settled early and no orders exist.** The 18:05 IST November 26 settlement trigger was **{s['evening_settlement_trigger']}**; no execution receipt after the November 26 10:08 UTC launch-probe exists, so V27 makes no claim that the 18:05 or the November 27 08:15/09:10 runs have executed.

## A1. Operational state

The registered task is `{s['configuration']['task_name']}`: `{s['configuration']['command']} {s['configuration']['arguments']}`, triggers {', '.join(s['configuration']['starts'])}, end boundary {s['configuration']['ends'][0]}, logon {s['configuration']['logon']}, multiple instances {s['configuration']['multiple_instances']}, execution limit {s['configuration']['execution_limit']}, StartWhenAvailable {s['configuration']['start_when_available']}. Task XML SHA-256 `{s['task_xml_sha256']}` equals the hash recorded at V26 registration.

{md(chk)}
**Live scheduler readback was not performed.** {s['live_scheduler_readback']} To confirm the live registration yourself, run `! schtasks /query /tn Codex_NIFTY_V26_Forecast_Only_2026 /v /fo list` in this session.

Calendar, cutoff, idempotency and duplicate-issue protections are the V26 runner's own guards (25 runner checks, exclusive-file archive, 18:00 IST outcome guard, 2027 refusal), re-verified here only to the extent that the runner source copies and seeded runtime state are byte-identical to the V26 bootstrap record. Runtime output remains confined to `artifacts/nifty_forecast_v26/forward_runtime`; V27 wrote nothing there. Runtime issue files: {len(s['runtime_issue_files'])}; settlement files: {len(s['runtime_settlement_files'])}. Execution receipts present: {len(s['execution_receipts'])} (the November 26 MISSED CUTOFF guard receipt, 0 orders, 0 issues).

## A2. Existing candidates

The verified V26 research panel is preserved unchanged. The four blocked items remain blocked and are **not** substituted with approximations under their original identifiers: full V23 worst-environment weekly direction (international/GIFT feature and error states not reproducible), V24 rolling-shape production, new-day GIFT opening continuation, and VAR production. V27 did not attempt their repair; all V27 compute went to the statistical workstream. This is a deferral, not a resolution.

## A3. Settlement

{md(pend)}
{s['settlement_action']} Original probabilities, complete laws, issue timestamps and late/genuine classifications remain exactly as preserved in the V26 ledger.

## A4. New risk candidate

Gaussian EGARCH is staged as `{st['candidate_id']}`: {st['status']}. Reproduction: {st['reproduction']['v26_path_hash_matches_in_V27_factorial']}/{st['reproduction']['origins']} origin-level path hashes match V26 in the V27 factorial and {st['reproduction']['v26_path_hash_matches_in_V27_paths']}/{st['reproduction']['path_hash_checks']} in the path experiment; the four monthly reference metrics recompute exactly. GJR and Student-EGARCH references are unchanged. {st['promotion_rule']} Full specification: [staged candidate](operations/staged-gaussian-egarch-candidate.json) · [status evidence](operations/status.json).
"""
    report(1, body)


def r02():
    s = T('operations/status.json')
    body = f"""
**V27 adds zero issued forecasts and zero settlements to the forward record.** All 17 inherited issue records, the resolved V4 diagnostic, the genuine November 26 GIFT opening forecast and the four original V5 distributions remain exactly as preserved in the V26 ledger (byte-pinned, not rewritten).

## Pending

{md(pd.DataFrame(s['pending_settlements']))}
These resolve only through the V26 runner after the original 18:00 IST guard, against dual authoritative sources (official NSE and authenticated Upstox daily OHLC agreeing within 0.05 points). A favorable or unfavorable outcome of two related records is not evidence of skill.

## Research-only prospective plan (not issued)

| Candidate | Status | What would count as prospective evidence |
|---|---|---|
| V27_STAGED_Gaussian_EGARCH_risk_v1 | staged spec, not wired into the runner | monthly/weekly RV law + expansion events issued before 09:10 IST and scored after each target's 18:00 IST guard; at most ~1 non-overlapping monthly window remains in 2026 |
| GIFT-informed overnight-variance forecast (Report 6) | research finding only | issued at 08:55–09:10 for that session's opening gap variance; scored at 09:15 open — the cleanest daily prospective test available in December |
| First-hour remaining-session RV (Report 7) | research finding only | issued at 10:15 for 10:15–15:30 RV; scored at 15:30 |

No December 2026 target is issued by V27; no target beyond 2026 is authorized. With roughly 23 sessions left in 2026, prospective evidence will be small for daily risk targets and negligible for monthly ones.
"""
    report(2, body)


def r03():
    pr = T('reproduction/references.csv')
    dr = T('reproduction/directional-references.csv')
    pp = T('reproduction/protected-points.csv')
    cross = T('reproduction/crossed-fit-noise.csv')
    sv = T('validation/sensitivity-summary.csv')
    bud = sv[sv.variant.isin(['baseline', 'budget_as_announced'])].pivot_table(index=['horizon', 'model'], columns='variant', values='rv_crps').reset_index()
    fx = T('forensics/exact-copy-hash-checks.csv')
    body = f"""
**Every requested V26 benchmark reproduces exactly from preserved laws, and the original populations are unchanged (weekly 173/92/265, monthly 141/76/217).** The four monthly Gaussian-EGARCH references (RV MAE 0.032533, CRPS 0.021846, QLIKE 0.170057, expansion Brier 0.151577) recompute from the exact 1,024-atom V26 laws using V27's independent target, anchor, canonical V14 high-state cut and scoring code. The exact V25 simulator regenerates byte-identical V26 Gaussian paths on {int(fx[fx.cell.eq('F01')].match.sum())}/{int(fx[fx.cell.eq('F01')].shape[0])} origins and Student6 paths on {int(fx[fx.cell.eq('F03')].v26_hash_match.sum())}/{int(fx[fx.cell.eq('F03')].shape[0])}.

## Monthly and weekly risk references (exact V26 laws, V27 scoring)

{md(pr)}
## Protected point references (V26 reproduction cases, unchanged)

{md(pp)}
## Original directional references

{md(dr)}
## Fixed-volatility and crossed fit/noise diagnostics

{md(cross)}
The V26 Gaussian-fit/Student-noise arm (MAE 0.032178) kept the Gaussian simulation intercept while driving Student-t(6) noise, so the recursion's expected log-variance increment was nonzero. V27's centering-consistent version (F02, intercept `mu + a(0.75 − E|z|)/(1 − b)` with E|z| = 0.75 for unit-variance t6) gives MAE {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'rv_mae'))}, CRPS {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'rv_crps'))}, QLIKE {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'variance_qlike'))}, expansion Brier {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'expand25_brier'))} and 80% coverage {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'rv_cover80'), 3)} (over-covers). It is not promoted (Report 10).

## February 1, 2025 Budget session

The session **is present** in the official daily frame and in the minute archive (375 bars); the omission is confined to V26's as-announced calendar helper used for schedule-exposure features. It precedes every evaluation origin. V27's statistical populations use observed sessions, which is the corrected calendar. A separately labelled as-announced sensitivity (Budget session folded into the next session) changes monthly HAR CRPS by at most {f(float((bud['budget_as_announced'] - bud['baseline']).abs().max()), 7)}:

{md(bud)}
Sources: [references](reproduction/references.csv) · [hash checks](forensics/exact-copy-hash-checks.csv) · [V26 integrity re-hash](validation/predecessor-integrity.json).
"""
    report(3, body)


def r04():
    rc = T('database/receipt.json')
    sh = rc['mean_variance_shares_regular']
    body = f"""
**The 466-session one-minute archive supports realized-risk measurement with negligible construction problems: 3 missing minutes in total, a flat volatility-signature curve and exact reconciliation of minute-derived returns to official daily returns (max error {rc['max_abs_reconciliation_error']:.1e}).** The economically important discovery is that overnight gaps carry about as much close-to-close variance as the entire regular session.

## Construction

Per session: price grid P0 = open of the 09:15 bar, Pm = close of bar m (completed-bar timestamps); missing minutes carried forward and flagged ({', '.join(rc['sessions_with_missing_minutes'])}, one minute each). Special Muhurat sessions ({', '.join(rc['special_sessions'])}: 60/70 bars) are measured over their own window and flagged; time-of-day blocks are undefined for them. Availability: a session's measures are complete at 15:30 IST and used only for origins on later sessions.

Daily log return decomposition, with nothing forced:

`r_daily = r_overnight + opening_auction + minute_session + final_discrepancy`, where opening_auction = log(official open / first-bar open), minute_session = log(P_last / P_0), final_discrepancy = log(official close / last-minute close).

- Opening auction term nonzero on {rc['opening_auction_nonzero_sessions']} session (max {rc['max_abs_opening_auction_bp']:.2f} bp): the official open equals the first-bar open.
- Final discrepancy: mean {rc['final_discrepancy_bp']['mean']:.3f} bp, SD {rc['final_discrepancy_bp']['sd']:.2f} bp, max {rc['final_discrepancy_bp']['max_abs']:.1f} bp, exactly zero on {rc['final_discrepancy_bp']['zero_sessions']} sessions. It is kept as an explicit reconciliation term (its square enters the total-QV proxy), never absorbed.

## Variance budget (regular sessions, mean of daily squared return = 1)

| component | share |
|---|---:|
| overnight gap² | {sh['overnight_sq']:.4f} |
| regular-session RV (5-min subsampled) | {sh['rv_5m_ss']:.4f} |
| squared regular-session return | {sh['regular_sq']:.4f} |
| cross term 2·r_on·r_regular | {sh['cross_term']:.4f} |
| final reconciliation² | {sh['final_sq']:.4f} |

The cross term is negative (overnight gaps partially reverse intraday; return correlation {T('analysis/descriptive.json')['corr_overnight_regular_return']:.3f}), so component shares do not add to one. The overnight share is tail-driven: by medians it is only {T('analysis/descriptive.json')['variance_shares_median_based']['overnight']:.3f}, and the five largest gaps ({', '.join(T('analysis/descriptive.json')['top5_gap_days'])}) account for {T('analysis/descriptive.json')['top5_gap_share_of_total_overnight_var']:.1%} of all overnight variance.

## Data-construction diagnostics

Mean first-order autocorrelation of one-minute returns is {rc['mean_acf1_1m']:+.4f} (slight positive: consistent with stale constituent updates in index construction, not bid-ask bounce); at five minutes {rc['mean_acf1_5m']:+.4f}. Zero one-minute returns occur {rc['mean_zero_frac_1m']:.2%} of the time, so price discreteness is immaterial at this index level. Index OHLC contains no spread or signed order-flow information and none is inferred.

Files: [daily realized measures](database/daily-realized-measures.csv) · [minute variance profile](database/minute-variance-profile.csv) · [signature table](database/signature-and-estimator-comparison.csv) · [receipt with source hashes](database/receipt.json).
"""
    report(4, body)


def r05():
    sig = T('database/signature-and-estimator-comparison.csv')
    fq = T('validation/frequency-offset-summary.csv')
    fq = fq.assign(measure=fq.model.str.replace('HAR_tqv_freq_', '', regex=False)).drop(columns='model')
    body = f"""
**Better present-volatility measurement did not translate into better forecasts of the protected future close-to-close volatility.** Within one log-HAR design, the 5-minute total-QV measure beats daily squared returns (monthly RV CRPS {f(val(21, 'HAR_tqv5', 'rv_crps'))} vs {f(val(21, 'HAR_dailysq', 'rv_crps'))}). But every HAR built on any estimator stays far behind the daily-return Gaussian EGARCH ({f(val(21, 'Gaussian_EGARCH', 'rv_crps'))}). The choice among reasonable estimators matters much less than model structure.

## Estimators (all in daily variance units; annualize ×252)

| estimator | definition | sampling | assumption / note |
|---|---|---|---|
| RV_k | Σ r²_k on the k-minute grid (k = 1, 2, 5, 10, 15, 30) | regular-session grid, partial edge intervals | consistent for quadratic variation without noise |
| RV_k,ss | mean over all k offsets | subsampled | lower variance than one offset |
| BV | (π/2)·n/(n−1)·Σ\\|r_j\\|\\|r_j−1\\| | 5-min and 1-min | jump-robust continuous variation |
| MedRV | Andersen–Dobrev–Schaumburg median of three | 5-min | jump-robust; downward small-sample bias |
| RS± | Σ r² 1(r ≷ 0) | 5-min | realized semivariances |
| RQ, TQ | (n/3)Σr⁴, tripower quarticity | 5-min | measurement-error / BNS denominator |
| RK | Parzen realized kernel, H ≈ 0.5·n^0.6 | 1-min | noise-robust under short-lived noise or staleness |
| Parkinson, Garman–Klass, Rogers–Satchell | official regular-session OHLC | daily | drift-free range assumptions |
| tqv | overnight² + RV5,ss + final² | — | total close-to-close quadratic-variation proxy |

## Signature and estimator agreement (464 regular sessions)

{md(sig, 4)}
The signature curve is flat (1-min RV/5-min RV = {sig.set_index('estimator').loc['rv_1m', 'ratio_to_rv5_ss']:.3f}), so the noise-robust kernel adds nothing measurable. Offset dispersion grows with interval (CV {sig.set_index('estimator').loc['rv_30m_ss', 'mean_offset_cv']:.2f} at 30 min). BV/RV ≈ {sig.set_index('estimator').loc['bv_5m', 'ratio_to_rv5_ss']:.2f} is the expected jump-sensitive gap (Report 8). Range estimators match RV in mean but are much noisier day-to-day (log correlation ≈ 0.8). The squared regular-session return alone correlates only {sig.set_index('estimator').loc['regular_sq', 'corr_log_with_rv5_ss']:.2f} with RV.

## Does measurement choice change the ORIGINAL target forecast?

Same log-HAR (D/W/M), overnight² and final² always included; only the regular-session estimator changes:

{md(fq)}
Original target, labels and evaluation are unchanged throughout. Auxiliary targets (future regular RV, future overnight variance, future tqv) are reported separately in [auxiliary cases](models/auxiliary-target-cases.csv.gz) and are never compared with the protected benchmark.
"""
    report(5, body)


def comp_table(exp):
    c = T('analysis/component-experiments.csv')
    c = c[(c.experiment == exp) & (c.scope == 'evaluation_era')]
    return c[['model', 'n', 'qlike', 'sq_log_error', 'qlike_gain_vs_parent', 'gain_lower95', 'gain_upper95']]


def r06():
    pers = T('analysis/persistence-acf.csv')
    aux = T('models/auxiliary-target-cases.csv.gz').groupby(['horizon', 'target', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike']].mean().reset_index()
    body = f"""
**Overnight and regular-session risk behave very differently, and the most useful new information is overnight-specific, but separate component forecasts do not improve the protected close-to-close target.**

- **Persistence:** overnight variance is far less persistent than regular-session RV (log-ACF lag 1: {pers.set_index('series').loc['overnight_sq', 'acf1']:.3f} vs {pers.set_index('series').loc['rv_5m_ss', 'acf1']:.3f}; lag 22: {pers.set_index('series').loc['overnight_sq', 'acf22']:.3f} vs {pers.set_index('series').loc['rv_5m_ss', 'acf22']:.3f}).
- **GIFT is the decisive overnight input:** the 08:55 GIFT expected gap cuts next-session overnight-variance QLIKE from {comp_table('overnight_next_0910').set_index('model').loc['own_HAR', 'qlike']:.3f} to {comp_table('overnight_next_0910').set_index('model').loc['+gift_expected_gap', 'qlike']:.3f}, an interval-supported gain.
- **No cross-component effect in either direction:** prior overnight variance does not help predict the next regular session, and prior intraday RV does not reliably predict the next gap.

## Persistence (log series unless noted)

{md(pers, 3)}
## Chronological one-step experiments (evaluation era, sessions from 2025-10-15; QLIKE on variance; gain = parent − model, block-21 95% interval)

Next-session regular RV at 09:10:
{md(comp_table('intraday_RV_next_session_0910'))}
Regular-session RV at the 09:15 open (gap known):
{md(comp_table('intraday_RV_after_open_0915'))}
Next-session overnight variance at 09:10:
{md(comp_table('overnight_next_0910'))}
Next-session total QV and next-session squared close-to-close return:
{md(comp_table('total_tqv_next_0910'))}
{md(comp_table('close_to_close_sq_next_0910'))}
Answers to the registered questions:
- *Is overnight risk more persistent?* No, it is less persistent.
- *Does overnight variation predict intraday volatility?* Not beyond intraday's own history.
- *Does intraday volatility predict the next overnight risk?* The point estimate is positive, but the interval includes zero.
- *Does GIFT improve same-day volatility beyond its opening-price information?* For the regular session, no. Once the actual gap is known at 09:15, neither GIFT nor the gap adds to the regular-session RV forecast. GIFT's value is the gap itself.
- *Do global conditions act mainly overnight?* Yes, directionally. Offshore dispersion (`foreign_sd`) improves the overnight forecast (lower bound {comp_table('overnight_next_0910').set_index('model').loc['+foreign_sd', 'gain_lower95']:+.3f}) but not the regular-session forecast.
- *Does forecasting components improve total close-to-close risk?* At one day, GIFT-augmented components help the squared-return target (gain {comp_table('close_to_close_sq_next_0910').set_index('model').loc['component_HAR+gift', 'qlike_gain_vs_parent']:+.3f}, interval above zero). At the protected 5/21-session horizons they do not, as the table below shows.

## Protected target: component vs undivided HF models

{md(board(5, ['HAR_tqv5', 'HAR_comp', 'COMP_two_equation', 'HAR_tqv5_gift', 'HAR_intraday_only', 'Gaussian_EGARCH'], ('rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier')))}
{md(board(21, ['HAR_tqv5', 'HAR_comp', 'COMP_two_equation', 'HAR_tqv5_gift', 'HAR_intraday_only', 'Gaussian_EGARCH'], ('rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'expand25_brier')))}
The GIFT signal concerns a single overnight gap with little persistence, so it barely moves 5- or 21-session variance. Placing it in a persistent state recursion is actively harmful (Report 13, arm P07). The randomized overnight/intraday split null is in Report 14.

## Auxiliary targets (labelled separately; not comparable with the protected benchmark)

{md(aux)}
"""
    report(6, body)


def r07():
    d = T('analysis/descriptive.json')
    sh = pd.DataFrame([dict(block=k, mean_share_of_RV=v, uniform_time_share=d['uniform_time_shares'][k], concentration_ratio=v / d['uniform_time_shares'][k]) for k, v in d['mean_block_shares'].items()])
    body = f"""
**NIFTY variance is heavily front-loaded: the first 15 minutes carry {d['mean_block_shares']['first15']:.1%} of one-minute RV in 4% of the session, the first hour {d['mean_block_shares']['first60']:.1%}.** At a same-clock 10:15 decision, first-hour variation improves the forecast of the remaining session's RV. Prior-session concentration measures add essentially nothing to next-day or multi-day forecasts, and morning concentration does not predict weekly volatility.

## Seasonality (regular sessions; uniform benchmark = share of clock time)

{md(sh, 4)}
Mean 15-minute-block HHI is {d['mean_hhi_15m']:.4f} against {d['uniform_hhi']:.2f} for uniform variation. The full minute profile is in [minute-variance-profile.csv](database/minute-variance-profile.csv) and ![profile](figures/signature-and-profile.png). Seasonal ratios used in forecasts are estimated from earlier sessions only. Muhurat sessions are excluded from block measures, and their concentration features carry the prior regular session forward.

## Same-clock post-open experiment (10:15 IST, regular sessions)

Target: log RV from 10:15 to 15:30 of the same session. Parent: prior-close HF HAR + the realized opening gap (known at 09:15), issued at the same 10:15 clock. Candidates add the completed first-hour RV.
{md(comp_table('remaining_session_RV_1015'))}
Next-five-session close-to-close variance, decided at 10:15:
{md(comp_table('next5_closeclose_var_1015'))}
## Prior-session concentration at the native 09:10 clock

Next-session total QV:
{md(comp_table('next_session_tqv_concentration_0910'))}
Protected 5/21-session target:
{md(board(5, ['HAR_tqv5', 'HAR_tqv5_conc', 'HAR_tqv5_morning', 'HAR_tqv5_lasthour'], ('rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier')))}
{md(board(21, ['HAR_tqv5', 'HAR_tqv5_conc', 'HAR_tqv5_morning', 'HAR_tqv5_lasthour'], ('rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier')))}
Answers:
- *Does unusually concentrated morning volatility predict subsequent daily or weekly volatility?* No.
- *Does closing-hour variation predict next-session risk?* Marginally: the last-hour log RV improves next-session total-QV QLIKE, with an interval just above zero. It does not carry over to the 5/21-session targets.
- *Is there information beyond total accumulated variance?* Only intraday within the same session. A post-open forecast is never compared with a prior-close forecast here; each comparison uses a parent at the same clock.
"""
    report(7, body)


def r08():
    d = T('analysis/descriptive.json')
    pers = T('analysis/persistence-acf.csv').set_index('series')
    body = f"""
**Separating continuous (bipower) variation from the jump-sensitive residual RV − BV does not improve volatility forecasts at any horizon tested, and large-move flags carry no incremental forecasting information.** Downside/upside semivariance splits help one-day forecasts but not the protected multi-session targets.

## How much "jump-sensitive" variation is there?

Mean (median) share (RV − BV)⁺/RV at 5 minutes: {d['mean_jump_share']:.3f} ({d['median_jump_share']:.3f}). The BNS ratio statistic exceeds the 0.1% critical value on {d['bns_flag_rate_p001']:.1%} of sessions, and a 5-minute move above 5 bipower-standard-deviations occurs on {d['big5min_move_rate']:.1%}. These frequencies are far too high to be economic jumps. They reflect finite sampling (75 returns), volatility clustering inside the day and the strong opening burst (Report 7). No session is labelled a confirmed jump. The jump share is almost serially uncorrelated (lag-1 ACF {pers.loc['jump_share', 'acf1']:.3f}), while log BV is the most persistent series measured ({pers.loc['bv_5m', 'acf1']:.3f}).

## One-step chronological tests (next-session total QV, evaluation era)

{md(comp_table('next_session_tqv_continuous_jump_0910'))}
## Protected 5/21-session target

{md(board(5, ['HAR_tqv5', 'HAR_CJ', 'HAR_RQ', 'HAR_RS', 'HAR_RS_sym', 'HAR_tqv_freq_bv_5m', 'HAR_tqv_freq_medrv_5m', 'RealEGARCH_tqv5', 'RealEGARCH_bv'], ('rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier', 'expand50_brier')))}
{md(board(21, ['HAR_tqv5', 'HAR_CJ', 'HAR_RQ', 'HAR_RS', 'HAR_RS_sym', 'HAR_tqv_freq_bv_5m', 'HAR_tqv_freq_medrv_5m', 'RealEGARCH_tqv5', 'RealEGARCH_bv'], ('rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier', 'expand50_brier')))}
Answers:
- *Is persistent continuous variation more useful than isolated large movements?* The continuous component is more persistent, but replacing total RV with it does not improve forecasts.
- *Do large-movement proxies predict expansion?* No (BNS and big-move flags: negative point gains).
- *Does separating components improve EGARCH or realized-GARCH updates?* No: Realized EGARCH with the BV measure is not better than with total QV.
- *Does downside variation behave differently?* At one day, the four-way signed split (RS−, RS+, negative and positive gaps) improves next-session QLIKE ({comp_table('next_session_tqv_continuous_jump_0910').set_index('model').loc['semivariance_split_D', 'qlike_gain_vs_parent']:+.3f}, interval above zero). At the protected horizons HAR_RS's small advantage over HAR_tqv5 is not interval-supported (Report 14), and a symmetric control with the same parameter count (HAR_RS_sym) is shown for comparison.
"""
    report(8, body)


def r09():
    models = ['Gaussian_EGARCH', 'Student6_EGARCH', 'Student6_GJR', 'raw_IV_Student6', 'HAR_dailysq', 'HAR_tqv5', 'HAR_RS', 'HAR_RQ', 'HAR_tqv5_IV', 'IV_only', 'HAR_comp', 'COMP_two_equation',
              'RealGARCH_tqv5', 'RealEGARCH_tqv5', 'RealEGARCH_rv5', 'RealEGARCH_bv', 'RealEGARCH_range', 'RealEGARCH_dailysq', 'POOL_GaussEGARCH_HARtqv5', 'POOL_GaussEGARCH75_HARtqv5_25',
              'POOL_GaussEGARCH_RealEGARCH', 'POOL_GaussEGARCH_StudentEGARCH', 'POOL_GaussEGARCH_HARgift']
    cand = [m for m in models if m != 'Gaussian_EGARCH']
    fits = T('models/realized-monthly-fits.json')
    prm = pd.DataFrame([dict(model=k, month=mo, **{p: v['parameters'][p] for p in ['b', 'g', 'phi', 'lsu', 'persistence', 'optimizer_ok']}) for k, d in fits.items() for mo, v in d.items()])
    prs = prm.groupby('model')[['b', 'g', 'phi', 'lsu', 'persistence', 'optimizer_ok']].mean().reset_index()
    body = f"""
**No high-frequency-informed volatility model beats the exposed daily-return Gaussian EGARCH on the protected monthly target, and none is promoted.** Every HAR, Realized GARCH and Realized EGARCH candidate has a higher monthly RV CRPS and QLIKE, and the HAR and realized models are also too narrow (80% coverage roughly 0.60–0.66 vs Gaussian EGARCH {f(val(21, 'Gaussian_EGARCH', 'rv_cover80'), 3)}). Most telling, a Realized EGARCH whose measurement is the **daily squared return** beats the same model with the HF total-QV measurement at monthly horizon (CRPS {f(val(21, 'RealEGARCH_dailysq', 'rv_crps'))} vs {f(val(21, 'RealEGARCH_tqv5', 'rv_crps'))}). At the weekly horizon the ordering reverses (Realized EGARCH weekly CRPS {f(val(5, 'RealEGARCH_tqv5', 'rv_crps'))} with HF vs {f(val(5, 'RealEGARCH_dailysq', 'rv_crps'))} with daily squared returns), but raw ATM IV remains the strongest weekly RV law ({f(val(5, 'raw_IV_Student6', 'rv_crps'))}).

## Monthly (h = 21, 217 origins)

{md(board(21, models))}
## Weekly (h = 5, 265 origins)

{md(board(5, models))}
## Paired gains vs Gaussian EGARCH (positive = candidate better; block-21 95% interval)

Monthly:
{md(interval_table(21, 'Gaussian_EGARCH', cand))}
Weekly:
{md(interval_table(5, 'Gaussian_EGARCH', cand))}
## Why HF models lose at the monthly horizon

1. **Bias and over-confidence of direct HAR.** Out-of-sample monthly log-variance errors average +0.23, so forecasts are too low, and the out-of-sample SD of 0.68 exceeds the in-sample residual SD of 0.55 (overlapping targets, regime shifts in an exposed 2025–2026 sample). Gaussian EGARCH's monthly error SD is 0.56.
2. **The HF measurement is dominated by a short-lived component.** Overnight gaps are about half of close-to-close variance and nearly unpersistent (Report 6). A measurement equation that tracks them well also teaches the latent state to respond to shocks that do not last; fitted Realized-EGARCH persistence (mean below) is lower than Gaussian EGARCH's ≈0.98.
3. **Monthly calibration needs volatility-of-volatility.** EGARCH's persistent stochastic recursion produces the dispersion of future RV that matches realized outcomes. Freezing it at the same state collapses coverage to 48% (Report 10).

Fitted realized-model parameters (means across 20 monthly fits; persistence is b for Realized EGARCH and b + g·phi for Realized GARCH):
{md(prs, 4)}
Candidate A (HAR-RV) is a genuine high-frequency model and is distinct from the earlier daily squared-return HAR proxy (`HAR_dailysq`, retained as the control). Candidate F (IV-anchored) is strong weekly but weak monthly. Candidate H (fixed linear pools) comes closest. The 75/25 Gaussian-EGARCH/HAR pool reaches monthly CRPS {f(val(21, 'POOL_GaussEGARCH75_HARtqv5_25', 'rv_crps'))}, and the Gaussian-EGARCH/Realized-EGARCH pool has a lower monthly RV MAE than Gaussian EGARCH ({f(val(21, 'POOL_GaussEGARCH_RealEGARCH', 'rv_mae'))} vs {f(val(21, 'Gaussian_EGARCH', 'rv_mae'))}) but a worse distribution (CRPS {f(val(21, 'POOL_GaussEGARCH_RealEGARCH', 'rv_crps'))}, QLIKE {f(val(21, 'POOL_GaussEGARCH_RealEGARCH', 'variance_qlike'))}). No pool improves both point and distribution, and none is interval-separated (above). All specifications use 4–10 parameters on 150–252 training observations.
"""
    report(9, body)


def r10():
    fx = T('forensics/factorial-cases.csv.gz')
    v26 = T('models/har-cases.csv.gz')
    v26 = v26[v26.law_form.eq('v26_simulated') & v26.model.isin(['Gaussian_EGARCH', 'Student6_EGARCH'])]
    s = fx.groupby(['horizon', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'high_state_brier', 'persist_high_p']].mean().reset_index()
    coh = fx[fx.horizon.eq(21)].groupby(['model', 'cohort'])[['rv_mae', 'rv_crps', 'variance_qlike', 'expand25_brier']].mean().unstack('cohort')
    coh.columns = [f'{a}_{b}' for a, b in coh.columns]
    st = T('forensics/origin-states.csv')
    acc = T('validation/state-accuracy.csv')
    par = st[['G_mu', 'G_beta', 'G_alpha', 'G_leverage', 'S_mu', 'S_beta', 'S_alpha', 'S_leverage', 'G_longrun_vol', 'S_longrun_vol', 'G_state_vol', 'S_state_vol', 'empirical_abs_center']].describe().loc[['mean', 'std', 'min', 'max']].reset_index()
    g = lambda m, k: float(s[(s.horizon == 21) & (s.model == m)][k].iloc[0])
    body = f"""
**Gaussian EGARCH's monthly advantage over matched Student-t EGARCH comes from the fitted dynamics and the filtered current state, not from the innovation distribution.** In a centering-consistent factorial on identical random numbers and path construction, changing the simulated innovations (Gaussian ↔ Student-t(6) ↔ empirical) moves monthly RV CRPS by at most {max(abs(g('F02_Gparams_Gstate_t6_consistent', 'rv_crps') - g('F01_Gparams_Gstate_normal [=V26 Gaussian]', 'rv_crps')), abs(g('F09_Gparams_Gstate_empirical_consistent', 'rv_crps') - g('F01_Gparams_Gstate_normal [=V26 Gaussian]', 'rv_crps'))):.6f}. Swapping only the filtered state or only the fitted parameters each recovers part of the gap. The persistent recursion is what produces calibrated monthly dispersion.

## Centering rule

V25's simulator recursion is `lv' = (1−b)·mu_sim + b·lv + a(|z| − 0.75) + λz`. For a model with long-run log variance mu driven by noise with E|z| = e, the consistent intercept is `mu_sim = mu + a(0.75 − e)/(1 − b)`. Here e = √(2/π) for Gaussian noise, exactly 0.75 for unit-variance Student-t(6), and the sample mean |z| for empirical standardized residuals (mean {st.empirical_abs_center.mean():.4f}). No cell retains a Gaussian E|z| inside a Student recursion.

## Factorial (each cell changes only the named factor; same V25 random panel, excursions and budget)

{md(s)}
Monthly decomposition, starting from Student-fit/Student-state/t6 (F03 = V26 Student6, CRPS {g('F03_Sparams_Sstate_t6 [=V26 Student6]', 'rv_crps'):.6f}):
- swap only the state → F06: {g('F06_Sparams_Gstate_t6', 'rv_crps'):.6f}
- swap only the parameters → F05 (t6 → normal consistent): {g('F05_Gparams_Sstate_normal', 'rv_crps'):.6f}
- swap both → F02 (t6 noise): {g('F02_Gparams_Gstate_t6_consistent', 'rv_crps'):.6f}; F01 (normal noise): {g('F01_Gparams_Gstate_normal [=V26 Gaussian]', 'rv_crps'):.6f}
- swap only the noise on the Student model → F04: {g('F04_Sparams_Sstate_normal_consistent', 'rv_crps'):.6f}, which is worse

Mechanism controls:
- **Dynamics:** with the Gaussian state frozen (F07), monthly MAE stays good ({g('F07_Gstate_nodynamics_normal', 'rv_mae'):.6f}) but coverage collapses to {g('F07_Gstate_nodynamics_normal', 'rv_cover80'):.3f}. The level comes from the state, the dispersion from the recursion.
- **Persistence:** capping persistence at b ≤ 0.95 (F10) worsens QLIKE to {g('F10_Gcapped_beta095_normal', 'variance_qlike'):.6f}. High persistence is part of the mechanism.
- **Refitting:** freezing the October 2025 parameters (F11) worsens every monthly metric, so monthly refitting matters.
- **Long-run level:** Gaussian dynamics with the Student long-run level (F12) are worse than F01, so the Gaussian likelihood's lower long-run level contributes.
- **Parameter uncertainty:** the 5-session block-bootstrap refit mixture (F13) is markedly worse and under-covers. Short-block resampling destroys long-range volatility clustering, which biases refitted persistence downward. This is a defective representation of parameter uncertainty, preserved as a negative diagnostic rather than evidence that uncertainty is unimportant.

## Is the Gaussian state a better estimate of current risk?

One-step QLIKE of each origin state against the next session's realized HF total variance and squared return (lower is better; 265 weekly origins):
{md(acc, 4)}
## Fitted parameters across origins

{md(par, 4)}
## Cohorts (monthly)

{md(coh.reset_index(), 6)}
The Gaussian state is a better one-day estimate of next-session variance than the Student state, consistent with better current-state estimation. But the HF, Realized-EGARCH and GIFT states are better one-day estimates still (QLIKE vs next-session total QV: GIFT {acc.set_index(['state', 'proxy']).loc[('GIFT_vol', 'next_tqv_vol'), 'qlike']:.3f}, RE {acc.set_index(['state', 'proxy']).loc[('RE_vol', 'next_tqv_vol'), 'qlike']:.3f}, Gaussian {acc.set_index(['state', 'proxy']).loc[('G_state_vol', 'next_tqv_vol'), 'qlike']:.3f}), and they make monthly forecasts worse (Report 13). One-day state accuracy is therefore not the quantity that matters for the protected 21-session target. What matters is how much of today's measured risk will persist.

Conclusion: the Gaussian quasi-likelihood yields higher persistence (b ≈ {st.G_beta.mean():.3f} vs {st.S_beta.mean():.3f}), smaller ARCH response (a ≈ {st.G_alpha.mean():.3f} vs {st.S_alpha.mean():.3f}), stronger leverage (λ ≈ {st.G_leverage.mean():.3f} vs {st.S_leverage.mean():.3f}) and a lower long-run level. Together these produce a smoother but more persistent state. The evidence favors better estimation of slowly moving risk plus appropriate volatility-of-volatility over merely favorable transition probabilities. However, removing leverage altogether (Report 13, P08) does slightly better on monthly RV, so the asymmetric term is not clearly helpful. All of this is retrospective on exposed data.
"""
    report(10, body)


def r11():
    lf = T('validation/law-form-summary.csv')
    lf = lf[['horizon', 'model', 'law_form', 'rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier', 'expand25_log_loss']]
    models = ['Gaussian_EGARCH', 'Student6_EGARCH', 'Student6_GJR', 'raw_IV_Student6', 'HAR_tqv5', 'RealEGARCH_tqv5', 'RealEGARCH_dailysq', 'POOL_GaussEGARCH_HARtqv5', 'POOL_GaussEGARCH_StudentEGARCH', 'F02_Gparams_Gstate_t6_consistent']
    ev = ('expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier', 'enter_high_brier', 'expand25_log_loss', 'variance_qlike_ev', 'rv_se')
    pit = []
    allc = pd.concat([T('models/har-cases.csv.gz'), T('models/realized-cases.csv.gz')])
    for (h, m), g in allc[allc.model.isin(models) & allc.law_form.isin(['lognormal', 'v26_simulated', 'simulated', 'linear_pool'])].groupby(['horizon', 'model']):
        p = g.rv_pit.to_numpy()
        pit.append(dict(horizon=h, model=m, pit_mean=p.mean(), below_10pct=(p < .1).mean(), above_90pct=(p > .9).mean(), pit_sd=p.std()))
    body = f"""
**The Gaussian-EGARCH family has the best complete monthly volatility distributions, not only the best event Brier.** V26 Gaussian EGARCH and its exposed centering-consistent variants (F02 t6 noise, CRPS {f(val(21, 'F02_Gparams_Gstate_t6_consistent', 'rv_crps'))}; F09 empirical noise) occupy the top of the monthly CRPS leaderboard with near-nominal or conservative coverage. F02's 0.00006 CRPS edge over V26 Gaussian comes with over-coverage (0.857) and worse QLIKE/Brier; it is not a better model. HF models are mis-calibrated in a specific direction: too narrow, and with realized volatility landing above the 90th percentile too often. A favorable expansion Brier does not by itself establish a superior distribution: weekly raw IV has good event scores with weak monthly calibration.

## Complete distribution metrics (event definitions = original V14 canonical: expand ≥ 1.25×, ≥ 1.5× trailing h-session RMS; contract ≤ 0.8×; high state ≥ canonical cut looked up at the previous completed session; entry scored only on initially-low origins)

Monthly:
{md(board(21, models, ('rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80') + ev))}
Weekly:
{md(board(5, models, ('rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80') + ev))}
## PIT calibration of the RV law (uniform ⇒ mean 0.5, 10% in each tail)

{md(pd.DataFrame(pit), 4)}
## Law-form alternatives for HF HAR (same chronological point forecast)

{md(lf)}
Empirical-residual and moment-matched gamma laws do not fix HAR under-coverage. The miss comes from forecast-error variance exceeding in-sample residual variance, not from the residual shape. Persistence of high volatility (canonical both-halves-above-cut) is available only for path-simulating models; see `persist_high_p` in the [factorial](forensics/factorial-cases.csv.gz) and [realized](models/realized-cases.csv.gz) case files.
"""
    report(11, body)


def r12():
    ds = T('validation/direction-summary.csv')
    main_ = ds[ds.arm != 'RESELECTION_NULL'][['horizon', 'arm', 'brier', 'log_loss', 'crps', 'brier_gain', 'brier_lower', 'brier_upper', 'crps_gain', 'crps_lower', 'crps_upper', 'brier_early', 'brier_later']]
    nul = ds[ds.arm == 'RESELECTION_NULL'][['horizon', 'selected_arm', 'selected_brier', 'nulls_le_selected', 'rank_p', 'null_selected_mean']]
    mg = T('validation/magnitude-summary.csv')
    body = f"""
**Asymmetric realized-risk features do not produce a supported improvement in weekly or monthly direction, and they do not reliably improve conditional magnitude or tail calibration.** Every recalibration arm's Brier change against its exact V23 parent has an interval that includes zero, and the selected best asymmetric feature does not beat its own block-shuffled reselection null. Negative results are preserved below.

## (A) Direction: chronological penalized logistic recalibration of the exact V23 parents

Parents: weekly `V23_direction` (Brier 0.218097), monthly `V23_sign` (0.210496). Each arm is refit at every origin on earlier matured origins, shrunk toward the parent, and the new probability is applied by exact sign-KL projection of the parent law, so Brier and CRPS refer to one law. Controls: bias-only, symmetric total HF risk, ordinary daily RV, delayed (5 extra sessions) and block-shuffled features.

{md(main_)}
Refit-and-reselection null (choose the best of 9 asymmetric features by Brier; 39 block-shuffled feature worlds, same selection):
{md(nul)}
## (B) Sign-preserving magnitude/asymmetry scaling of the CRPS-leading parents

Parents: weekly `V25_direct75_VAR25` (CRPS 0.010064), monthly `V24_StudentGJR_sign_path` (0.022693). Negative atoms are scaled by k− and positive atoms by k+, with log k = a + b·feature fitted on matured outcomes (half-shrunk, clipped to ±0.5). Direction probabilities are unchanged by construction.

{md(mg[['version', 'horizon', 'arm', 'crps', 'crps_gain', 'crps_lower', 'crps_upper', 'magnitude_mae', 'below_q5', 'above_q95', 'width90', 'crps_early', 'crps_later', 'mean_k_neg', 'mean_k_pos']])}
The original arm fitted log(|y|/E|X|), which is negative on average even for a calibrated law, so every arm including bias-only shrank the parent (k < 1). That run is preserved, and a recorded amendment refits in levels (`amended_level_ratio`, [amendment note](directional/magnitude-amendment.json)). Both versions are worse than the parents on CRPS. Monthly bias-only scaling does recover a real feature of the parent law: realized negative outcomes are about 10% larger, and positive outcomes about 12% smaller, than its conditional means. But applying that correction chronologically still does not improve CRPS.
Hypotheses:
1. *Downside variation helps estimate negative-return magnitude.* Not supported beyond bias-only scaling.
2. *Unexpected realized risk vs IV modifies positioning-informed monthly calibration.* Not supported (see `rv_iv_surprise`).
3. *Overnight/intraday disagreement predicts asymmetry.* Not supported (`on_imbalance5`).
4. *Financial-sector leadership × asymmetric variation corrects weekly distributions.* Not supported (`finance_x_asym5`).

No future realized variation is used as a predictor. All features use sessions through the previous close plus the origin's 08:55 IV.
"""
    report(12, body)


def r13():
    ps = T('validation/path-summary.csv')
    rc = T('paths/receipt.json')
    cols = ['horizon', 'model', 'endpoint_crps', 'rv_crps', 'range_crps', 'range_cover80', 'drawdown_crps', 'drawdown_cover80', 'path_high_crps', 'path_low_crps', 'up_touch_brier', 'down_touch_brier', 'expansion_brier', 'variance_qlike']
    gains = ps[['horizon', 'model'] + [c for c in ps.columns if c.endswith(('_gain_vs_P01', '_lower', '_upper')) and c.split('_gain')[0].split('_lower')[0].split('_upper')[0] in ['rv_crps', 'range_crps', 'drawdown_crps', 'endpoint_crps']]]
    v26 = T('reproduction/v26-range-controls.csv')
    body = f"""
**High-frequency or GIFT-informed starting states do not improve coherent market paths. Injecting them into the persistent Gaussian-EGARCH recursion makes monthly volatility, range and drawdown forecasts worse.** A geometric blend of the Gaussian and Realized-EGARCH states and a no-leverage ablation give small mixed changes, none interval-supported across metrics. All {rc['origins']} origins reuse the exact V25 random panel; V26 Gaussian, Student and GJR paths regenerate byte-identically ({rc['v26_path_hash_matches']}/{rc['v26_path_hash_checks']} hashes).

## Controlled ablation design

Every arm uses the same innovations, excursion donors, gap residuals and 1,024-path budget. P04–P07 change only the origin conditional variance:
- P04: Realized-EGARCH filtered state
- P05: geometric mean of the Gaussian and Realized-EGARCH states
- P06: one-step HF HAR state
- P07: one-step HF HAR + GIFT state (5 origins without a GIFT snapshot fall back to P06)

P08 changes only the leverage term. Range, drawdown, barrier and endpoint outcomes are scored on the same path support with uniform weights. Barrier first-passage is session-level only, and intrabar ordering is not claimed. Paths are not forced to share a future realized volatility.

## Joint path outcomes

{md(ps[cols])}
## Paired gains vs P01 Gaussian EGARCH (block-21)

{md(gains)}
## Inherited V26 range controls (unchanged, for reference)

{md(v26)}
Mechanism: P06/P07 states track the next session, which is about half overnight-gap variance with little persistence (Report 6). Under b ≈ 0.98 a one-day shock in the state decays over weeks, inflating monthly RV and range forecasts (P07 monthly range coverage {ps[(ps.horizon == 21) & ps.model.str.startswith('P07')].range_cover80.iloc[0]:.3f}). Better daily measurement must enter a persistent model through a component that is itself persistent.
"""
    report(13, body)


def r14():
    reg = T('registration.json')
    pr = T('validation/placebo-ranks.csv')
    inv = T('validation/invariance-and-sentinel.json')
    integ = T('validation/predecessor-integrity.json')
    sv = T('validation/sensitivity-summary.csv')
    stb = T('validation/risk-stability.csv')
    stb21 = stb[(stb.horizon == 21) & (stb.metric == 'rv_crps')][['reference', 'model', 'gain', 'early', 'later', 'phase_min', 'phase_max', 'phases_positive', 'leave_month_out_min', 'leave_month_out_max', 'leave_top_decile_vol_out']]
    stb5 = stb[(stb.horizon == 5) & (stb.metric == 'rv_crps')][stb21.columns]
    verdicts = T('validation/hypothesis-verdicts.csv')
    body = f"""
**Of 12 registered hypotheses, none yields a validated improvement on its protected target. One within-family measurement result survives its placebo null: HF beats daily squared returns inside HAR. The useful new information is sub-horizon: GIFT for overnight gaps and the first hour for the same session.** Registration ({reg['recorded_before_experiments_utc']}) preceded every forecast score.

## Registered hypotheses and verdicts

{md(verdicts)}
## Placebo and refit-and-reselection nulls (39 worlds each)

Shuffled-HF worlds keep overnight gaps, daily returns and the slow 22-session daily-return variance level, and block-permute (5 sessions) every minute-derived measure's ratio to that level. This destroys day-specific intraday information without destroying volatility clustering. Random-split worlds keep each session's total overnight² + intraday RV and reassign the split.
{md(pr, 5)}
`rank_p` = (1 + nulls ≥ observed)/40. Reselection repeats the full choose-best-of-8 HF HAR family in each null world.

## Stability of key comparisons (gain = reference − model on RV CRPS; positive = model better)

Monthly:
{md(stb21, 6)}
Weekly:
{md(stb5, 6)}
## Sensitivities (sampling, missing bars, special sessions, delayed HF, as-announced calendar)

{md(sv, 6)}
Frequency and offset variants are in [frequency-offset-summary](validation/frequency-offset-summary.csv).

## Implementation checks

- **Exact-copy invariance:** duplicating a regressor changes forecasts by at most {inv['duplicate_column_max_abs_log_mean_diff']:.2e}.
- **Future-information sentinel:** randomly rescaling every feature value on or after the origin changes the origin forecast by at most {inv['sentinel_max']:.2e} across {len(inv['sentinel'])} tested origins.
- **Exact reproduction:** V26 paths regenerate byte-identically. V25/V26 simulators and laws are imported read-only.
- **Predecessor integrity:** {integ['v26_manifest']['checked']}/{integ['v26_manifest']['listed']} V26 manifest files re-hash identically, and git reports {integ['git_tracked_modified']} modified tracked files (V1–V23).

These checks verify code and arithmetic, not future market skill. Retrospective cohorts (early/later), all h disjoint-window phases, leave-month-out and leave-top-decile-volatility-out results are reported for transparency. With 11 non-overlapping monthly windows, monthly conclusions rest on very little independent information.
"""
    report(14, body)


def r15():
    ep = T('reproduction/directional-references.csv')
    ds = T('validation/direction-summary.csv')
    ds = ds[ds.arm != 'RESELECTION_NULL']
    mg = T('validation/magnitude-summary.csv')
    aux = T('models/auxiliary-target-cases.csv.gz').groupby(['horizon', 'target', 'model'])[['rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80']].mean().reset_index()
    ps = T('validation/path-summary.csv')
    pr = T('validation/placebo-ranks.csv')
    full = T('validation/risk-leaderboard.csv')
    best = lambda h, k: full[full.horizon == h].sort_values(k).iloc[0]
    body = f"""
Each leaderboard lists **complete metric rows of a single named model**; no row combines metrics from different models. Point estimates are retrospective on exposed data. Populations: weekly 173 early + 92 later = 265, monthly 141 + 76 = 217; 53 / 11 non-overlapping outcome windows.

Leaders on the protected risk target:
- Monthly RV CRPS: `{best(21, 'rv_crps').model}` ({best(21, 'rv_crps').rv_crps:.6f})
- Monthly RV MAE: `{best(21, 'rv_mae').model}` ({best(21, 'rv_mae').rv_mae:.6f})
- Monthly expansion Brier: `{best(21, 'expand25_brier').model}` ({best(21, 'expand25_brier').expand25_brier:.6f})
- Weekly RV CRPS: `{best(5, 'rv_crps').model}` ({best(5, 'rv_crps').rv_crps:.6f})

These leaders are different models, are not interval-separated from Gaussian EGARCH in most cases (Report 14), and include exposed ablations that are not promoted.

## 1–4. Weekly/monthly direction and endpoint distributions (original references + V27 arms)

{md(ep)}
{md(ds[['horizon', 'arm', 'brier', 'log_loss', 'crps', 'brier_early', 'brier_later']])}
## 5–7. Volatility level, complete distribution, expansion/contraction (all risk models)

Monthly:
{md(full[full.horizon == 21].sort_values('rv_crps')[['model', 'n', 'rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier', 'rv_crps_early', 'rv_crps_later']])}
Weekly:
{md(full[full.horizon == 5].sort_values('rv_crps')[['model', 'n', 'rv_mae', 'rv_crps', 'variance_qlike', 'rv_cover80', 'rv_width80', 'expand25_brier', 'expand50_brier', 'contract20_brier', 'high_state_brier', 'rv_crps_early', 'rv_crps_later']])}
## 8–9. Overnight and intraday risk (auxiliary targets; plus one-step experiments in Reports 6–7)

{md(aux)}
## 10. Asymmetric risk (magnitude/asymmetry scaling)

{md(mg[['version', 'horizon', 'arm', 'crps', 'magnitude_mae', 'below_q5', 'above_q95', 'width90']])}
## 11–12. Trading ranges, drawdowns and tails (coherent paths)

{md(ps[['horizon', 'model', 'range_crps', 'range_cover80', 'drawdown_crps', 'drawdown_cover80', 'path_high_crps', 'path_low_crps', 'up_touch_brier', 'down_touch_brier']])}
## 13. High-frequency incremental information (placebo ranks)

{md(pr[['horizon', 'metric', 'HF_vs_daily_gain', 'null_mean_gain', 'rank_p', 'selected_model', 'selected_gain', 'selected_rank_p', 'split_rank_p']], 5)}
Practical effect sizes matter more than ranks. Within HAR, HF measurement improves monthly RV CRPS by about 0.0022 over daily squared returns; that gain beats all 39 shuffled-HF worlds but its paired interval includes zero. The whole HAR family trails Gaussian EGARCH by about 0.0068, an interval-supported deficit. The largest positive V27 effect, a two-thirds cut in next-session overnight-variance QLIKE from GIFT, lies outside the protected targets.
"""
    report(15, body)


def r16():
    v = T('validation/hypothesis-verdicts.csv')
    body = f"""
## Executive summary

**Measuring the underlying risk process more accurately with one-minute data did not improve forecasts of the protected weekly or monthly close-to-close volatility, return direction or return distributions.** The exposed V26 Gaussian-EGARCH family, a daily-return model, remains the strongest set of monthly volatility distributions (V26 Gaussian RV CRPS {f(val(21, 'Gaussian_EGARCH', 'rv_crps'))}, QLIKE {f(val(21, 'Gaussian_EGARCH', 'variance_qlike'))}, 80% coverage {f(val(21, 'Gaussian_EGARCH', 'rv_cover80'), 3)}). No V27 model is promoted.

What V27 did establish:

1. **Overnight gaps are about half of NIFTY close-to-close variance, they are tail-dominated and they are barely persistent.** Intraday variance is persistent. This single fact explains most V27 results.
2. **HF measurement beats daily squared returns inside HAR** (monthly CRPS {f(val(21, 'HAR_tqv5', 'rv_crps'))} vs {f(val(21, 'HAR_dailysq', 'rv_crps'))}). The gain exceeds all 39 shuffled-intraday placebo worlds at both horizons (rank p = 0.025), so the intraday information is genuine. But the paired interval includes zero, and the family as a whole is uncompetitive at monthly horizon (biased low, too narrow).
3. **Accuracy paradox:** HF, Realized-EGARCH and GIFT states estimate the next session's variance better than the Gaussian-EGARCH state, yet substituting them makes monthly forecasts worse. Today's measured risk is dominated by components that do not persist.
4. **Realized GARCH/EGARCH lose to Gaussian EGARCH monthly.** A Realized EGARCH using the daily squared return as its measurement beats the HF-measured version monthly; HF helps only weekly.
5. **Gaussian-EGARCH mechanism:** its edge over Student EGARCH comes from fitted dynamics (high persistence, low long-run level) and the filtered state, not the innovation law. The V26 crossed Gaussian-fit/Student-noise result was a centering artifact; its consistent version is not better on the full metric set. The persistent recursion is what makes monthly distributions calibrated.
6. **Sub-horizon information that is real:** the 08:55 GIFT gap sharply improves next-session overnight-variance forecasts, and at 10:15 the first hour improves the remaining-session RV forecast. Neither carries to 5/21-session targets. Forcing them into a persistent volatility state damages monthly path forecasts.
7. **Asymmetric-risk direction:** none of the semivariance, overnight/intraday imbalance, RV-vs-IV surprise or finance-leadership features improves V23 direction or magnitude beyond controls and shuffled nulls.

## Answers to the central questions

| question | answer |
|---|---|
| Can HF realized-risk measurements improve future NIFTY volatility forecasts? | Not on the protected 5/21-session close-to-close targets; yes for same-session and next-session components |
| Can overnight and intraday volatility be forecast better as separate components? | The components have very different dynamics and different useful inputs (GIFT and offshore risk overnight), but recombining them does not beat the total at 5/21 sessions |
| Can realized GARCH/EGARCH beat standard daily models? | No (monthly); weekly they beat Student/GJR on some metrics but not raw IV |
| Why did Gaussian EGARCH produce stronger transition forecasts? | Persistent dynamics, lower long-run level and a smoother filtered state; not the Gaussian innovation law |
| Does downside variation contain information beyond total volatility? | One-day yes (signed split), multi-session no, direction no |
| Can better volatility estimation improve weekly and monthly return distributions? | Not shown: magnitude scaling and path ablations give no supported endpoint gains |
| New directional information via asymmetric risk? | No |

## Hypothesis verdicts

{md(v)}
## What this does not show

- It does not show that HF data are useless. They describe the present precisely, but the protected target is dominated by unpersistent overnight shocks and needs calibrated vol-of-vol.
- It is not an independent validation. Every 2025–2026 observation is research-exposed through V1–V27.
- It does not change operations. The V26 runner is untouched; Gaussian EGARCH is staged research-only and awaits explicit authorization and genuine prospective scoring.

## Operational summary

14/14 static checks on the V26 forecast-only task pass. Live scheduler readback was declined by this session's permission policy and is unverified here. The November 26 18:05 settlement had not yet run when checked, and V27 settled nothing. Zero issues, zero orders, zero new schedulers. All V1–V26 artifacts are unchanged (V26 re-hashed in full).
"""
    report(16, body)


def r17():
    body = """
Ranked by expected information per unit of exposure. Each should be registered before it is scored.

1. **Prospective GIFT overnight-variance forecast (daily, December 2026).** It is issued 08:55–09:10 and scored at the 09:15 open, with the opening law and the variance law kept separate. It is the only V27 signal with a large effect and a daily resolution, so about 20 genuine December outcomes are informative.
2. **Persistent-component EGARCH.** Add a realized measurement only to the persistent intraday component (e.g. a two-component log-variance with a fast overnight factor that decays within one to two sessions and a slow intraday/EGARCH factor). This directly tests the V27 mechanism: HF state is harmful when it carries transient gap shocks.
3. **Overnight-jump mixture for close-to-close laws.** Model gap variance as GIFT-conditioned with heavy tails, and regular-session variance via EGARCH/HAR. Simulate jointly with the observed negative cross-correlation (−0.10).
4. **HAR bias/overconfidence repair.** Use prequential (not in-sample) residual laws, a regime-robust intercept and a horizon-matched target (e.g. HAR on 21-session sums). Then retest the 50/50 Gaussian-EGARCH pool, the only HF-including family near the leader.
5. **Leverage ablation follow-up.** The no-leverage Gaussian EGARCH looked slightly better monthly. Register it against the staged candidate prospectively rather than tuning further on exposed history.
6. **Valid parameter-uncertainty representation.** Use a stationary bootstrap with long expected blocks (≥ 42 sessions) or a likelihood-based posterior, since the 5-session block bootstrap biases persistence down.
7. **Intraday same-session products.** Formalize the 10:15 remaining-session RV forecast as a separate prospective research target with its own same-clock parent.
8. **Operational repairs deferred from V27:** V23 worst-environment weekly state reproduction, V24 rolling-shape production, new-day GIFT continuation and VAR production. Do not substitute approximations under the original identifiers.

Constraints remain: 2025–2026 data only, no 2027 targets, no orders, and genuine prospective issues kept separate from retrospective scores.
"""
    report(17, body)


def main():
    for k, fn in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12, r13, r14, r15, r16, r17], 1):
        fn()
    print('17 reports written')


if __name__ == '__main__':
    main()
