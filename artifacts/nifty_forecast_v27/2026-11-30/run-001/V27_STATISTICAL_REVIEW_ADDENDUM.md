# V27 — November 30 statistical addendum

The November 26 V27 study already existed when the current brief was inspected. Its 17 reports and 99 manifest-listed files are preserved. This addendum verifies its principal numerical results, repairs one demonstrated information leak, and completes one mechanism comparison. It supplements, rather than re-dates, the original study.

**The practical result remains: no high-frequency candidate has established a superior protected monthly volatility distribution or new weekly/monthly directional signal.** Gaussian EGARCH remains a staged research candidate. All 2025–2026 data remain research-exposed; this review supplies no independent holdout.

## Independent numerical verification

- V26: 1,052/1,052 manifest entries match. V27: 99/99 match. All 20 original V27 source modules match their archived snapshots.
- 22,654 archived or reconstructed law-score rows checked: 2,892 Realized GARCH/EGARCH simulation laws, 17,352 lognormal HAR laws, 2,410 original V26 reference laws. These are rows across models and overlapping windows, not independent outcomes.
- CRPS was independently calculated as the integral of squared CDF error, rather than with the original pair-distance implementation. Maximum discrepancy: 2.22e-16; maximum QLIKE discrepancy: 4.88e-15; expansion probabilities match exactly.
- All 466 archived sessions independently reconstructed from 174,137 minute records; 2,330 selected estimator values checked. Maximum discrepancy 1.17e-16. Three missing minutes retained and flagged. Daily squared-return identity, including the overnight/intraday cross term, agrees within 2e-16.
- Freeze stays November 17, 2026. Later completed observations are used only in the separately documented operational review. Original early/later populations remain 173/92 weekly and 141/76 monthly.
- This audit did not independently regenerate every empirical/gamma HAR law, optimization, full OHLC path or placebo world. Their original code, receipts and hashes remain inspectable. Arithmetic agreement is not evidence of future forecasting skill.
- Preserve the benchmark metric definition: the main variance QLIKE uses `(actual RV / E[RV])^2`; the separately reported `variance_qlike_ev` uses `actual RV^2 / E[RV^2]`. These are distinct point functionals of a full risk law. RV numbers are annualized decimal volatility; 0.032533 is 3.2533 volatility percentage points.

## H02 repair: full-sample closing-adjustment average

The original `component_model` uses `252 * mean(final_sq)` over all 466 sessions when constructing its regular-session training labels. That makes a historical forecast depend slightly on later official-close reconciliation measurements. The original future sentinel changed feature rows only, so it could not detect this label-construction dependency.

The corrected model uses each fully matured training label's own horizon average of `rv_5m_ss + final_sq`; it retains the same component regression, total-return calibration, training window, target and original populations. The labels end before the forecast origin. A source-level poison changes the original model's forecast log-mean by as much as 0.058191 across 11 sampled origins; the corrected model's log-mean and log-SD changes are exactly zero on those same tests. This is a sampled sentinel, not a universal proof.

| horizon | model | rv_mae | rv_crps | variance_qlike | expand25_brier |
|---|---|---|---|---|---|
| 5 | COMP_two_equation_corrected | 0.042407 | 0.030236 | 0.391358 | 0.166048 |
| 21 | COMP_two_equation_corrected | 0.040024 | 0.030586 | 0.404092 | 0.249054 |

The original monthly component CRPS was 0.030617; corrected CRPS is 0.030586. Gaussian EGARCH remains 0.021846 and HF HAR remains 0.028684. The repair removes a real leak without reversing H02's unfavorable result. The affected old component row must not be described as a completely chronological result.

## H10 repair: complete fit × state × noise comparison

The original six cells omit G-parameters/S-state/Student noise and S-parameters/G-state/Gaussian noise. Consequently, F03 → F05 changed both parameters and innovations, despite prose describing it as “parameters only.” Two new arms, F14 and F15, complete all eight cells using the identical V25 random panel, 1,024 paths, historical excursions, monthly fitted parameters and frozen origins. Their 964 additional horizon-specific risk laws, 530 full-path hashes, and executable reconstruction are retained.

Each recursion uses its intended innovation-law centering: E|Z| = sqrt(2/pi) for Gaussian; 0.75 for standardized Student-t(6). The compensation remains `mu_sim = mu + alpha * (0.75 - E|Z|) / (1-beta)` in the unchanged simulator.

Monthly, original protected future close-to-close RV:

| model | rv_mae | rv_crps | variance_qlike | rv_cover80 | expand25_brier |
|---|---|---|---|---|---|
| F01_Gparams_Gstate_normal [=V26 Gaussian] | 0.032533 | 0.021846 | 0.170057 | 0.806452 | 0.151577 |
| F02_Gparams_Gstate_t6_consistent | 0.032271 | 0.021782 | 0.172182 | 0.857143 | 0.153352 |
| F03_Sparams_Sstate_t6 [=V26 Student6] | 0.036720 | 0.024021 | 0.209993 | 0.829493 | 0.166967 |
| F04_Sparams_Sstate_normal_consistent | 0.037275 | 0.024566 | 0.209872 | 0.718894 | 0.169164 |
| F05_Gparams_Sstate_normal | 0.035218 | 0.023255 | 0.184632 | 0.751152 | 0.156948 |
| F06_Sparams_Gstate_t6 | 0.033858 | 0.022765 | 0.192271 | 0.852535 | 0.158365 |
| F14_Gparams_Sstate_t6_consistent | 0.034698 | 0.022824 | 0.184989 | 0.847926 | 0.156375 |
| F15_Sparams_Gstate_normal_consistent | 0.034181 | 0.022959 | 0.190583 | 0.769585 | 0.157438 |

Pure parameter swap at fixed Student state and Student noise: F03 0.024021 → F14 0.022824 CRPS. Pure state swap at fixed Student parameters and Student noise: F03 0.024021 → F06 0.022765. Both swaps: F02 0.021782. Their effects interact and should not be added as independent contributions. Pure Gaussian-noise substitution on the Student fit/state gives F04 0.024566, which is worse.

Dependence-aware paired CRPS gains (positive favors candidate; 21-session circular-block percentile intervals):

| comparison | reference | candidate | gain | lower | upper | early | later |
|---|---|---|---|---|---|---|---|
| parameters_t6_Sstate | F03 | F14 | 0.001197 | -0.000068 | 0.002907 | 0.001458 | 0.000714 |
| parameters_normal_Sstate | F04 | F05 | 0.001311 | -0.000093 | 0.003127 | 0.001592 | 0.000789 |
| state_t6_Sparams | F03 | F06 | 0.001257 | -0.000102 | 0.002570 | 0.001317 | 0.001144 |
| state_normal_Sparams | F04 | F15 | 0.001607 | 0.000048 | 0.003238 | 0.001675 | 0.001481 |
| noise_Sparams_Sstate | F03 | F04 | -0.000545 | -0.001615 | 0.000507 | -0.000698 | -0.000260 |
| noise_Gparams_Sstate | F14 | F05 | -0.000431 | -0.001534 | 0.000636 | -0.000564 | -0.000185 |
| noise_Sparams_Gstate | F06 | F15 | -0.000194 | -0.001184 | 0.000731 | -0.000340 | 0.000077 |
| noise_Gparams_Gstate | F02 | F01 | -0.000064 | -0.001120 | 0.000929 | -0.000180 | 0.000151 |

These are descriptive exposed-history intervals, without cumulative V1–V27 selection adjustment. Several attribution intervals include zero. The evidence supports state and dynamics contributions within this simulator, not a causal economic proof or a new model promotion. F02's tiny aggregate CRPS edge accompanies worse QLIKE, expansion Brier and excessive interval coverage, so it is not a complete-metric winner.

[Supplementary stability](statistical_review/supplementary-stability.csv) includes all 5/21 disjoint-window phases, exclusion of each evaluation month, exclusion of the highest-decile realized-volatility outcomes, and 42-session block intervals for the new comparisons. Evaluation exclusions keep fitted states fixed; they are not training-episode deletion/refit experiments.

## Canonical persistence, now fully scored

[Complete level/distribution metric rows](statistical_review/complete-risk-level-distribution-metrics.csv) now expose **RMSE = sqrt(mean squared RV forecast error)** explicitly alongside MAE, CRPS, both QLIKE conventions, coverage, width and event Brier/log losses. [Event calibration bins](statistical_review/risk-event-calibration-bins.csv) retain counts; they are descriptive bins of overlapping exposed outcomes. The corrected component law has a full [metric casebook](statistical_review/component-corrected-complete-cases.csv.gz), beyond the compact table above.

The old V27 casebooks retained `persist_high_p` but their principal summary displayed mean probabilities, not proper persistence scores. This addendum verifies all 482 original event identities directly from the two future halves and scores all available path-simulating arms. Persistence means **both future halves above the original canonical cut, on all origins**. Entry into high risk remains eligible only when the starting anchor is below the cut; these are different events.

| model | n | event_rate | mean_probability | brier | log_loss |
|---|---|---|---|---|---|
| F14_Gparams_Sstate_t6_consistent | 217 | 0.350230 | 0.328530 | 0.099189 | 0.327917 |
| F15_Sparams_Gstate_normal_consistent | 217 | 0.350230 | 0.336707 | 0.105897 | 0.335519 |
| Gaussian_EGARCH | 217 | 0.350230 | 0.344565 | 0.088896 | 0.300392 |
| Student6_EGARCH | 217 | 0.350230 | 0.320947 | 0.118587 | 0.371133 |
| RealEGARCH_tqv5 | 217 | 0.350230 | 0.214628 | 0.120556 | 0.378401 |
| RealGARCH_tqv5 | 217 | 0.350230 | 0.193508 | 0.137668 | 0.418697 |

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
