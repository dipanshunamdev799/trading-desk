# V27 — conclusions after the November 30 review

The existing November 26 study completed the 17 requested reports. The November 30 review preserves that study, independently verifies its principal numerical results, repairs a component-model information leak, completes the Gaussian/Student fit × state × innovation comparison, and advances forecast operations. Read the [statistical addendum](V27_STATISTICAL_REVIEW_ADDENDUM.md) alongside the [original complete study](../../2026-11-26/run-001/README.md). Operational status and settlements have separate current reports.

**No high-frequency candidate has established a superior protected monthly volatility distribution or a new weekly/monthly directional signal.** Narrower same-session and overnight risk results merit further research. All 2025–2026 history remains exposed; no candidate is promoted on this evidence.

## What the data show

The archive retains 174,137 minute OHLC records over 466 observed sessions through November 17, 2026. There are 174,127 eligible records, ten excluded after-hours bars and three missing minutes. Every original weekly/monthly evaluation window has complete eligible minute coverage. The special sessions retain their own 60/70-minute schedules. The final minute close is kept distinct from the official close: the reconciliation difference has standard deviation 7.84 basis points and maximum absolute size 49.43 basis points. The explicit opening reconciliation is log(first-minute open / official open).

Relative to mean squared daily close-to-close return on regular sessions, overnight squared gaps contribute 0.5379, squared regular-session returns 0.5775 and their cross term −0.1160. The alternative intraday RV proxy contributes 0.5587; it is not interchangeable with squared regular-session returns. The five largest gaps account for about 39.5% of overnight variance. Log overnight squared-return lag-one autocorrelation is 0.162 versus 0.559 for intraday RV. These are descriptive differences, not proof of an economic causal mechanism.

Intraday variation is front-loaded: the first 15 minutes account for 19.37% of RV in 4% of session time, the first hour 36.09% in 16% of time, and midday 20.24% in 32% of time. At 10:15, adding the completed first-hour RV improves the forecast for the remainder of that same session: QLIKE 0.172173 → 0.152977, paired gain 0.019196 with block interval [0.006339, 0.032622], across 268 matched cases. It does not establish an improvement on the protected next-five-session target.

The pre-open GIFT expected-gap input improves the overnight-variance forecast at the same pre-open clock: QLIKE 2.076326 → 0.690103, gain 1.386223 with interval [0.446246, 2.844811], across 265 matched cases. This is a gap-specific exposed-history result; it does not establish additional regular-session information after the opening gap is known or a superior 21-session forecast.

## Protected volatility distributions

The original populations stay unchanged: weekly 173 earlier + 92 later = 265 origins; monthly 141 earlier + 76 later = 217. There are only 53 weekly and 11 monthly non-overlapping outcome windows in the original comparison.

| Monthly model | RV MAE | RV CRPS | Benchmark QLIKE | Expansion Brier |
|---|---:|---:|---:|---:|
| Gaussian EGARCH | 0.032533 | 0.021846 | 0.170057 | 0.151577 |
| Student EGARCH | 0.036720 | 0.024021 | 0.209993 | 0.166967 |
| Student GJR simulation | 0.037332 | 0.028213 | 0.289476 | 0.195035 |
| Daily-squared-return HAR | 0.042630 | 0.030879 | 0.336250 | 0.230458 |
| HF total-QV HAR | 0.039503 | 0.028684 | 0.308743 | 0.233834 |
| Realized EGARCH, HF total-QV measurement | 0.035726 | 0.028135 | 0.319511 | 0.199684 |
| Realized GARCH, HF total-QV measurement | 0.038440 | 0.030785 | 0.395782 | 0.219821 |
| Corrected two-equation component model | 0.040024 | 0.030586 | 0.404092 | 0.249054 |

RV is annualized decimal volatility. The preserved benchmark QLIKE uses squared expected RV as its point variance forecast; QLIKE using expected squared RV is reported separately in the original complete tables. The protected GJR point reference (MAE 0.033179, QLIKE 0.199677), Student-EGARCH point expansion reference (Brier 0.172872), weekly offshore/domestic MAE 0.036469 and weekly IV/RV Brier 0.152707 remain distinct constructions.

HF improves HAR relative to its daily-squared-return control by monthly CRPS 0.002195, but the dependence-aware interval [−0.00160, +0.00604] crosses zero. Its monthly gain is 0.003766 earlier and −0.000720 later. The simple shuffled-HF rank is 0.025; refitting and selecting the best of eight monthly HF candidates increases it to 0.125. Neither corrects cumulative V1–V27 selection. Against Gaussian EGARCH, HF HAR loses monthly CRPS by 0.006838 and loses in all 21 disjoint-window phases.

Gaussian monthly nominal 80% coverage is 80.6452%, versus HF HAR 62.2120% and HF Realized EGARCH 64.0553%. The HF models' point-level improvements do not repair their under-dispersed complete laws. A 50/50 Gaussian/Realized-EGARCH pool improves monthly MAE to 0.031261 but worsens CRPS to 0.022936 and QLIKE to 0.197319; that is a tradeoff, not a fictitious all-metric winner. Weekly raw-IV simulation remains a strong reference at CRPS 0.025825 versus Gaussian EGARCH 0.026916.

## What changed in the November 30 experiments

The original two-equation component model used the full-sample mean closing-adjustment variance in its training labels. Source-level future poisoning demonstrates the leak. The corrected model uses each fully matured label's own regular-session and closing-adjustment variance. Across 11 sampled origins, the old model's log-mean changed by up to 0.058191 when future source values changed; the corrected model's log-mean and log-SD changes are zero. The monthly CRPS changes from 0.030617 to 0.030586, leaving the unfavorable comparison intact.

The Gaussian/Student mechanism table now includes all eight parameter × filtered-state × innovation-law cells. At fixed Student state and Student noise, changing only the parameters lowers monthly CRPS 0.024021 → 0.022824. At fixed Student parameters and Student noise, changing only the state gives 0.022765. Both substitutions give 0.021782. Merely changing the original Student model's noise to Gaussian gives 0.024566. The effects interact, and several paired uncertainty intervals include zero. Attribution is specific to these frozen simulations and exposed outcomes.

The centering-consistent Gaussian-fit/Student-noise arm has CRPS 0.021782, MAE 0.032271, QLIKE 0.172182, expansion Brier 0.153352 and coverage 85.7143%. Its tiny CRPS gain comes with less favorable QLIKE/Brier and conservative coverage. It is not promoted. Canonical monthly high-volatility persistence is also properly scored in the addendum: Gaussian Brier 0.088896, Student EGARCH 0.118587, HF Realized EGARCH 0.120556 and HF Realized GARCH 0.137668. Persistence requires both future halves above the original cut on every origin; it is separate from eligible-only entry.

## Direction and coherent paths

No asymmetric semivariance, overnight/intraday imbalance, realized-versus-IV surprise, concentration or finance-interaction arm establishes new direction. The best weekly recalibration is bias-only Brier 0.220624 versus the V23 direction parent 0.218097. The best monthly arm is a delayed asymmetry feature at 0.216450 versus the parent 0.210496. Reselection-null ranks are 0.600 weekly and 0.800 monthly. Both the original and amended magnitude corrections worsen parent CRPS.

The V26 risk-only weekly stack remains 0.217366 Brier and the V25 direct/VAR mixture remains 0.010063532 CRPS; they are different references. Monthly V23 stays 0.210496 Brier / 0.022751 CRPS. The schedule-position interaction stays 0.210420398 / 0.022663472, with its unfavorable later cohort preserved.

Replacing only the Gaussian-EGARCH starting variance with HF HAR or HF HAR plus GIFT worsens monthly joint-path RV CRPS to 0.027337 / 0.032458, range CRPS to 0.015840 / 0.018122 and endpoint CRPS to 0.025140 / 0.025371. Original Gaussian values are 0.021846 / 0.013913 / 0.024754. The comparisons hold the 1,024-path simulation budget, innovation panel and excursion library fixed. Small mixed gains from blending states or removing leverage are not general evidence of superior endpoint or path prediction. Intrabar first-passage order remains unidentified.

## Verification, limits and next work

The review checked all 1,151 V26/V27 manifest entries and 20 original V27 source snapshots. The final expanded check confirms all 2,575 artifact/code/index entries across V24–V27, with no tracked repository modifications. Independent CDF-integral arithmetic matches 22,654 archived or reconstructed law-score rows to maximum CRPS error 2.22×10⁻¹⁶. All 466 minute sessions were independently reconstructed for five selected measures, with maximum error 1.17×10⁻¹⁶. The new factorial retains 964 additional risk laws and reconstructible full-path hashes. These are verification counts, not independent forecast samples.

The exact V24 rolling-median/interdecile adapter now replays all 217 archived laws, at CRPS 0.022704702 and Brier 0.212336855, with 217 passing future-donor poison checks. It remains staged pending verified current parent and donor continuation. Gaussian EGARCH also remains staged; the existing GJR/Student references and prospective panel are preserved.

Further work should separate transient gap risk from persistent regular-session risk, use genuinely prequential residual laws, and prospectively examine the narrower GIFT/opening and 10:15 remaining-session products. Such work needs its own completed, genuinely issued forecasts before scoring. No pre-2025 state, post-December-2026 target, trade or capital deployment is authorized or used.
