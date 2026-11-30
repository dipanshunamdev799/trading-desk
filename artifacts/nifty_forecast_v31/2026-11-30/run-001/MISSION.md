# NIFTY V31 — PURE RISK ASYMMETRY, CONDITIONAL SEMIVARIANCE & DIRECTION-INDEPENDENT DISTRIBUTIONS

## 1. MISSION

Conduct a rigorous, mechanism-driven investigation into the asymmetry of NIFTY's future risk distribution.

The objective is to determine whether upside risk and downside risk can be forecast more accurately without changing the forecast's directional probabilities or expected returns.

V30 discovered a small but interesting monthly asymmetry result:

- Total realized-volatility CRPS improved from 0.022500 to 0.022321.
- Upside-semivariance forecasting improved.
- Downside-semivariance forecasting deteriorated.
- Total-RV improvement was positive across all 21 monthly phases.
- Both block uncertainty intervals were positive for total-RV improvement.
- The improvement remained below the practical-effect threshold.
- The asymmetry adjustment did not necessarily preserve expected arithmetic returns.
- Ordinary Gaussian filter continuation produced a stronger monthly benchmark.

Therefore, V30 did not establish a qualified asymmetry model.

V31 must determine whether the apparent improvement represents genuine asymmetric risk information or an indirect change in expected return, scale, model state or scenario composition.

**The central question is whether we can predict how NIFTY will move asymmetrically without predicting which direction it will move.**

---

## 2. RESEARCH BOUNDARIES

Use exclusively 2025–2026 market observations.

Primary frozen historical scope:

- January 1, 2025 through November 17, 2026.
- Original 265 weekly origins.
- Original 217 monthly origins.
- Original earlier/later cohort definitions.
- All applicable non-overlapping phases.

Preserve separately classified post-freeze observations.

Do not use:

- Pre-2025 observations.
- Pre-2025 warm-up data.
- Pre-2025 fitted parameters or states.
- Pre-2025 training labels.
- Future observations.
- Unavailable forecast-time data.
- Targets extending into 2027 without explicit authorization.

All historical experiments remain research-exposed.

This is research only.

No trades, orders, capital allocation, scheduler changes, production promotion or new operational forecasts.

---

## 3. FIRST: AUDIT THE EXISTING RESEARCH

Read the complete V30 research record:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v30/2026-11-30/run-001/README.md`

Read relevant V12–V30 artifacts concerning:

- Gaussian and Student EGARCH.
- GJR and asymmetric volatility models.
- No-leverage volatility models.
- Upside/downside realized variation.
- Conditional distribution shape.
- Sign-preserving transformations.
- Conditional path generation.
- Risk-neutral versus physical distributions.
- Extreme-tail forecasting.
- Forecast-clock updating.
- Ordinary model-state continuation.

Create a novelty matrix.

Identify exactly what was previously tested and what remains unanswered.

Do not repeat an exposed ablation and announce it as a new discovery.

Preserve all previous results.

---

## 4. REPRODUCE THE V30 ASYMMETRY RESULT

Before constructing a new model, independently reproduce the original V30 asymmetric transformation.

Verify:

- Original scenario probabilities.
- Original expected arithmetic returns.
- Original upside-semivariance forecasts.
- Original downside-semivariance forecasts.
- Original total realized variance.
- Original return quantiles.
- Original endpoint distributions.
- Original scenario weights.
- Original forecast clocks.

Determine precisely which mathematical properties changed under the V30 adjustment.

Measure changes in:

1. Five-session expected arithmetic return.
2. Twenty-one-session expected arithmetic return.
3. Five-session directional probability.
4. Twenty-one-session directional probability.
5. Joint five/21-session sign-cell probabilities.
6. Expected total realized variance.
7. Upside-semivariance expectation.
8. Downside-semivariance expectation.
9. Endpoint skewness.
10. Tail probabilities.

Determine whether the upside improvement was accompanied by an implicit change in return location.

Do not assume that it was. Test it.

---

## 5. USE THE CORRECT FORECASTING PROBLEM

Retain the distinction established in V30:

### A — Partially observed fixed window

Includes outcomes that have already partly occurred.

### B — Remaining unobserved window

Excludes the observed portion but retains the unfinished current session where appropriate.

### C — Completely future window

Excludes the current session entirely.

V31's primary research target is Problem C.

Forecast:

- Next five full trading sessions.
- Next 21 full trading sessions.

One-, two-, three- and ten-session horizons may be used for secondary mechanism diagnostics.

Do not interpret improvements caused by observing current-session returns as improvements in genuine future-risk prediction.

---

## 6. PROTECTED BENCHMARKS

Use the strongest eligible benchmark at each forecast clock.

### At 15:00

Reconstruct the exact eligible Gaussian and raw-IV future-window parents.

Use only information available at 15:00 with the original latency restrictions.

Do not compare against a filter updated using the subsequently completed daily return.

### At 18:15

Reconstruct the ordinarily refreshed Gaussian filter.

Retain its original:

- Parameters.
- State recursion.
- Innovation distribution.
- Donor library.
- Scenario construction.
- Source eligibility.
- Forecast timing.

V30 reported monthly future-only RV CRPS:

- Unchanged Gaussian: 0.022500.
- Ordinarily refreshed Gaussian: 0.0219631229.
- Asymmetric Gaussian: approximately 0.022358.

The refreshed Gaussian is the critical monthly comparator.

Also preserve the unchanged Gaussian, raw-IV and previously exposed asymmetric references.

Never compare incompatible target definitions, clocks or populations.

Where exact replay is impossible, document the blocker rather than inventing a substitute.

---

## 7. DEFINE UPSIDE AND DOWNSIDE RISK PRECISELY

For a future sequence of daily returns r₁, r₂, ..., rₕ, define:

- Upside semivariance: sum of squared positive daily returns.
- Downside semivariance: sum of squared negative daily returns.
- Total realized variance: sum of both components.

Use an explicit and consistent return convention.

If log returns define daily semivariance, distinguish them from arithmetic endpoint returns.

Investigate:

- Upside-semivariance distribution.
- Downside-semivariance distribution.
- Joint upside/downside variation.
- Total realized variance.
- Downside share of total variance.
- Upside share of total variance.
- Downside and upside tail probabilities.
- Maximum future drawdown.
- Maximum future upward excursion.

Always preserve the mathematical relationship between upside variance, downside variance and total variance.

Do not confuse daily downside semivariance with maximum drawdown, negative endpoint return or downside-tail probability.

These are different risk quantities.

---

## 8. RESEARCH TRACK A — PURE ASYMMETRY

Construct a bounded adjustment that changes the asymmetric structure of future returns while preserving:

1. Five-session directional probabilities.
2. Twenty-one-session directional probabilities.
3. Joint five/21-session sign-cell probabilities.
4. Five-session expected arithmetic return.
5. Twenty-one-session expected arithmetic return.

The adjustment must operate on a coherent joint scenario distribution.

Possible methods include:

- Constrained scenario reweighting.
- Minimum-relative-entropy projection.
- Bounded scenario transformations followed by exact moment constraints.

Select one primary construction before fitting.

Other constructions may be retained as explicitly secondary engineering controls.

Verify the feasibility of all constraints.

Do not silently relax constraints to obtain favorable results.

If an adjustment cannot satisfy the constraints, use the exact parent fallback and record the failure.

This experiment must isolate asymmetric risk information from directional and expected-return changes.

---

## 9. RESEARCH TRACK B — FIXED TOTAL-RISK BUDGET

Construct a stricter asymmetry control.

In addition to preserving direction and expected arithmetic returns, preserve expected total realized variance at the five- and 21-session horizons.

This isolates the allocation of risk between upside and downside components.

Compare:

- Original parent.
- Unconstrained V30 asymmetry.
- Sign-preserving asymmetry.
- Mean-and-sign-preserving asymmetry.
- Mean-sign-and-variance-preserving asymmetry.

Determine whether any improvement survives the stricter constraints.

Do not require every scenario to have identical variance unless that is part of a separately defined control.

Distinguish preservation of expected variance from preservation of its entire predictive distribution.

The main question is whether we can forecast the composition of market risk rather than merely change its total magnitude.

---

## 10. RESEARCH TRACK C — ASYMMETRY INFORMATION SOURCES

Use a small, pre-registered information set.

Potential mechanisms include:

- Recent positive versus negative realized variation.
- Lagged upside/downside volatility balance.
- Return-shock sign and magnitude.
- Overnight versus regular-session shock composition.
- Existing eligible options-skew information.

Choose no more than three primary feature groups.

Use genuine historical availability.

Do not create new intraday IV surfaces or fabricated order flow.

Determine whether asymmetry information persists into:

- The first future session.
- Sessions 2–3.
- Sessions 4–5.
- Sessions 6–10.
- Sessions 11–21.

Do not search unrestricted feature combinations, arbitrary lookbacks or hundreds of model architectures.

Use low-dimensional, strongly regularized correction heads.

Retain exact-parent fallback when fewer than 40 matured observations are available.

---

## 11. RESEARCH TRACK D — JOINT UPSIDE/DOWNSIDE FORECAST QUALITY

Do not declare success because one side improves while the other side becomes worse.

Evaluate the two risk components together.

Required metrics:

### Upside

- Semivariance CRPS.
- Mean forecast error.
- Quantile scores.
- Predictive interval coverage.
- Predictive interval width.

### Downside

- The corresponding same metrics.

### Joint distribution

- Energy score.
- Fixed equal-weight sum of appropriately normalized marginal CRPS scores.
- Joint dependence diagnostics.
- Total variance CRPS.
- Endpoint return CRPS.
- Expected-return preservation.
- Directional-probability preservation.

Normalization scales must be determined from chronological training data and frozen before evaluation.

Do not select scoring weights after seeing results.

The primary objective is a better joint risk forecast, not the best isolated upside or downside score.

---

## 12. RESEARCH TRACK E — IDENTIFY WHETHER ASYMMETRY IS ACTUALLY PREDICTABLE

Test the predictability of:

- Downside variance share.
- Upside variance share.
- Imbalance between positive and negative realized variation.
- Persistence of asymmetric risk.
- Reversal of asymmetric risk.

Compare against:

- Symmetric allocation.
- Historical unconditional allocation.
- Past-only historical rolling allocation.
- Unchanged parent allocation.
- Fixed asymmetric allocation.
- Randomized timing.
- Sign-reflection controls.

Preserve the known limitations of sign reflection.

Mirrored scenarios are mathematical controls, not additional market observations.

Test whether conditional models outperform a fixed asymmetric model.

If a fixed adjustment performs equally well, there is no evidence that dynamic asymmetry features add predictive intelligence.

---

## 13. RESEARCH TRACK F — TAILS AND FUTURE EXCURSIONS

Evaluate whether any qualified asymmetry improvement transfers to economically meaningful future distribution characteristics.

Investigate:

- Lower endpoint quantiles.
- Upper endpoint quantiles.
- Future maximum drawdown.
- Future upward excursion.
- Future range.
- Future downside-touch probabilities.
- Future upside-touch probabilities.

Use predetermined thresholds.

Preserve the V30 rare-event counts and episode-concentration limitations.

Avoid claims based on a handful of overlapping extreme market episodes.

For OHLC paths:

- Preserve valid candle geometry.
- Distinguish close-grid drawdown from OHLC drawdown envelopes.
- Do not invent intrabar high/low ordering.
- Preserve scenario-level dependence.

Tail and barrier results are secondary transfer tests, not additional opportunities to select a winning primary model.

---

## 14. REGISTER ONLY THREE PRIMARY HYPOTHESES

### H1 — Genuine conditional asymmetry

A mean-and-sign-preserving asymmetry model improves the joint upside/downside distribution relative to the strongest eligible protected parent.

### H2 — Risk allocation intelligence

A conditional asymmetry model that also preserves the total expected variance budget improves joint semivariance forecasts relative to the unchanged allocation and fixed asymmetry controls.

### H3 — Future-risk transfer

An asymmetry adjustment that passes H1 or H2 also improves future total-risk forecasts without damaging endpoint-distribution quality, downside risk or calibration.

Register every hypothesis before new scoring.

Define:

- Exact model.
- Target.
- Parent.
- Feature set.
- Forecast clock.
- Evaluation population.
- Primary score.
- Practical threshold.
- Secondary guardrails.
- Null-world construction.
- Reselection procedure.
- Acceptance rule.

Do not add primary hypotheses after examining results.

---

## 15. VALIDATION REQUIREMENTS

The historical sample remains small and repeatedly examined.

Required:

- Chronological training.
- Matured-label fitting.
- Source-availability auditing.
- Matched-origin comparisons.
- Earlier/later cohorts.
- Non-overlapping phases.
- 21-session circular-block uncertainty.
- 42-session circular-block uncertainty.
- Future-information poisoning.
- Duplicate-feature invariance.
- Common-random scenario comparisons.
- Scenario convergence.
- Numerical score reconstruction.
- Exact constraint verification.

Use 99 dependence-preserving null worlds where feasible.

Repeat the actual model, horizon, clock and feature-selection procedure within the null worlds.

Document:

- Which model components are frozen.
- Which components are refitted.
- How dependence is preserved.
- Which comparisons remain conditional on upstream model selection.

Do not treat a conditional null rank as the probability that a discovered edge is real.

---

## 16. ACCEPTANCE RULES

A candidate must not qualify merely because its point estimate is favorable.

Require:

1. Practical improvement on the preregistered joint risk score.
2. Positive aggregate performance.
3. Positive later-cohort performance.
4. Positive lower uncertainty bounds under both block lengths.
5. At least 60% positive applicable phases.
6. Success against the strongest eligible refreshed parent.
7. Success against simple fixed-asymmetry controls.
8. Directional-probability preservation.
9. Expected arithmetic-return preservation.
10. Variance-budget preservation where applicable.
11. No material deterioration in downside risk.
12. No material deterioration in endpoint-distribution quality.
13. Calibration preservation.
14. Applicable reselection-null robustness.

Pre-register practical thresholds for semivariance and joint scores using training-period scale information.

Retain the established 0.0005 RV-CRPS and 0.0001 endpoint-CRPS thresholds where the original scoring functionals apply.

Do not lower a threshold after examining results.

If a candidate fails these requirements:

**NO CANDIDATE QUALIFIES.**

A failed hypothesis can still produce useful scientific knowledge.

---

## 17. PROSPECTIVE VERIFICATION DESIGN

If a candidate qualifies retrospectively, freeze at most one complete candidate specification.

Save:

- Model code.
- Configuration.
- Feature definitions.
- Training rules.
- Parent.
- Forecast clock.
- Target.
- Constraint tolerances.
- Acceptance criteria.
- Code and data hashes.

Prepare a separate prospective verification protocol.

Do not issue new operational forecasts or modify the existing scheduler.

Previously examined post-freeze observations are not independent validation data.

The remaining December 2026 period cannot provide sufficient independent monthly observations for a convincing verification.

Do not extend forecasts into 2027 without explicit authorization.

Do not claim that the proposed verification has happened merely because its protocol exists.

---

## 18. REQUIRED OUTPUTS

Create a complete reproducible V31 research archive.

Deliver:

1. Executive research report.
2. Previous-research novelty matrix.
3. Exact V30 asymmetry replay.
4. Expected-return attribution report.
5. Mathematical constraint-verification report.
6. Fixed-total-risk-budget comparison.
7. Upside-semivariance forecast report.
8. Downside-semivariance forecast report.
9. Joint-risk distribution report.
10. Refreshed-parent comparison.
11. Information-lifetime diagnostics.
12. Tail and excursion transfer report.
13. Complete model leaderboard.
14. Null-world and robustness report.
15. Frozen candidate specification, if one qualifies.
16. Prospective verification protocol.
17. Reproducibility manifest.

Save all failed experiments, fitted states, source receipts, scenario laws, scoring rows, uncertainty intervals and numerical checks.

Do not modify previous research artifacts.

---

## 19. FINAL QUESTIONS

Answer explicitly:

1. Did V30's asymmetry adjustment change expected returns?
2. Did that change explain its apparent improvement?
3. Can asymmetric risk be improved while preserving direction and expected return?
4. Can we forecast the allocation of risk without changing the total variance budget?
5. Is upside variation more predictable than downside variation?
6. Does the conditional model outperform fixed historical asymmetry?
7. Does it outperform ordinary Gaussian filter continuation?
8. Does any improvement transfer to future drawdown and tail forecasts?
9. Are the results robust across time?
10. Does any candidate meet every acceptance requirement?
11. What has been disproven?
12. What genuinely new question should V32 investigate?

**Do not force a discovery. Do not expand the search merely because the original hypothesis failed. Investigate whether asymmetric future risk contains genuine predictable structure.**

END OF V31 MASTER PROMPT