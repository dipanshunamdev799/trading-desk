# NIFTY V32 — DISTRIBUTION CALIBRATION, SYSTEMATIC FORECAST ERRORS & VOLATILITY UNCERTAINTY

## 1. MISSION

Conduct rigorous research into the systematic calibration errors of the existing NIFTY future-risk forecasting models.

Do not begin another broad search for market indicators.

V31 established that:

- V30's asymmetric transformation changed expected arithmetic returns.
- Restoring the parent expected returns and directional probabilities retained and increased the apparent improvement.
- Mean restoration also changed expected total variance.
- Conditional asymmetry produced small monthly improvements when total variance was allowed to change.
- Holding the expected total-variance budget constant resulted in unfavorable joint-risk scores in all eight primary comparison cells.
- No candidate satisfied every qualification requirement.

These findings suggest a new hypothesis:

**The apparent improvements may originate from correcting systematic errors in the total-variance distribution rather than successfully predicting future upside/downside risk allocation.**

V32 must investigate whether simpler distribution calibration can outperform complex conditional corrections.

The objective is to distinguish:

1. Systematic volatility forecast bias.
2. Incorrect predictive dispersion.
3. Incorrect distribution shape.
4. Incorrect scenario dependence.
5. Genuine additional market information.

Do not assume which explanation is correct.

---

## 2. STRICT RESEARCH BOUNDARIES

Use exclusively 2025–2026 observations.

Primary historical scope:

- January 1, 2025 through November 17, 2026.
- Preserve the original 265 weekly and 217 monthly origins.
- Preserve earlier/later cohorts and applicable disjoint phases.
- Recompute exact eligible populations and non-overlapping counts for each new future-only target.

Do not use:

- Pre-2025 observations or warm-up data.
- Pre-2025 fitted states or parameters.
- Future observations.
- Unavailable forecast-time information.
- Targets extending into 2027 without explicit authorization.

Post-freeze observations already examined remain research-exposed.

This is research only.

No trades, orders, capital allocation, production promotions, operational forecast issuance or scheduler modifications.

---

## 3. AUDIT PREVIOUS RESEARCH

Read the complete V31 archive:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v31/2026-11-30/run-001/README.md`

Review relevant V12–V31 research concerning:

- Volatility calibration.
- Distribution calibration.
- Gaussian EGARCH.
- Student EGARCH.
- GJR.
- Raw-IV forecasts.
- Conditional distribution shape.
- Risk-neutral to physical mappings.
- Scenario reweighting.
- Mean restoration.
- Asymmetry.
- Total-variance preservation.
- Forecast uncertainty.

Create a novelty matrix.

Identify previous static scale, bias, dispersion, PIT, quantile and distribution calibration experiments.

Do not announce previously tested calibration methods as new discoveries.

Preserve all predecessor artifacts.

---

## 4. PRIMARY FORECASTING TARGET

Use V30's Problem C:

**Predict completely future trading sessions, excluding the current session.**

Primary horizons:

- Next five full trading sessions.
- Next 21 full trading sessions.

Primary forecast clocks:

- 15:00 IST, respecting the 14:59 information cutoff.
- 18:15 IST, respecting source-specific completed-session availability.

Keep partially observed fixed-window and remaining-window forecasts separate.

Do not improve a future-risk forecast by incorporating already realized components of its target.

Use matched origins for every comparison.

---

## 5. PROTECTED BENCHMARKS

Exactly reconstruct the strongest eligible future-only parents.

### Gaussian at 15:00

Monthly RV CRPS: approximately 0.022500.

### Ordinarily refreshed Gaussian at 18:15

Monthly RV CRPS: 0.021963123.

Monthly joint semivariance score: approximately 0.762639.

### Weekly raw IV

- 15:00 RV CRPS: approximately 0.026553.
- 18:15 RV CRPS: approximately 0.026510.

### V31 mean-restored secondary control

Monthly Gaussian at 15:00:

- Joint semivariance score: 0.767485.
- RV CRPS: approximately 0.022260.
- Upside-semivariance CRPS: approximately 0.003324.
- Downside-semivariance CRPS: approximately 0.005322.

### V31 primary mean/sign-constrained H1

Monthly Gaussian at 15:00:

- Joint score: 0.770558151.

Refreshed monthly Gaussian at 18:15:

- Joint score: approximately 0.759878.
- RV CRPS: 0.021933143.

Reproduce exact populations, scoring units, scenario laws and timestamps.

These are reference values, not substitutes for exact underlying forecasts.

If exact reconstruction fails, record the blocker.

---

## 6. RESEARCH TRACK A — FORECAST ERROR AUTOPSY

Before fitting any new model, identify the systematic weaknesses of the existing risk forecasts.

For every protected parent, examine:

### Location errors

- Forecast expected variance versus realized variance.
- Forecast median variance versus realized variance.
- Persistent overestimation or underestimation.
- Errors across chronological cohorts.
- Errors in low-, medium- and high-volatility conditions.

### Dispersion errors

- Predictive intervals that are too wide.
- Predictive intervals that are too narrow.
- Underestimation of forecast uncertainty.
- Excessive concentration of scenario probabilities.

### Distribution-shape errors

- Incorrect skewness.
- Incorrect tail mass.
- Underestimation of extreme volatility.
- Overestimation of normal volatility.
- Errors near zero semivariance.

### Joint distribution errors

- Dependence between upside and downside semivariance.
- Dependence between endpoint returns and realized variance.
- Dependence between weekly and monthly risk.

Use probability integral transforms appropriate for discrete predictive laws.

Use randomized PIT or equivalent discrete-law diagnostics where justified, with reproducible randomness.

Do not apply naive continuous-distribution uniformity tests to distributions with probability atoms.

Identify whether calibration errors are stable or change between the earlier and later cohorts.

Diagnostic results may explain previous failures, but must not silently determine new primary model selection.

---

## 7. RESEARCH TRACK B — STATIC VOLATILITY CALIBRATION

Test whether systematic calibration alone improves the protected models.

Use a small predetermined set of calibration models.

### Model B0 — Unchanged parent

Exact original distribution.

### Model B1 — Level calibration

Apply a positive, bounded correction to the predicted variance level.

Fit using matured historical outcomes only.

### Model B2 — Dispersion calibration

Modify the uncertainty around the variance forecast while preserving its expected variance.

This isolates uncertainty calibration from location correction.

### Model B3 — Combined level and dispersion

Correct both systematic variance bias and predictive uncertainty.

### Model B4 — Regularized shape calibration

Permit a small, predetermined correction to distribution shape or quantile calibration.

Use a monotone and valid probability-law transformation.

Do not construct a large family of flexible calibrators.

Use economically sensible parameter bounds defined before scoring.

Distinguish:

- A calibration rule frozen using an initial training period.
- The same rule periodically refitted using matured observations.

Neither version may use current market-state features.

This is necessary to determine how much improvement is possible without new predictive information.

---

## 8. RESEARCH TRACK C — ISOLATE THE V31 IMPROVEMENT

Reproduce the V31 mean-restored transformation exactly.

Compare the transformed and original laws in terms of:

- Expected variance.
- Median variance.
- Variance-distribution dispersion.
- Upper and lower variance quantiles.
- Upside and downside semivariance.
- Endpoint return distribution.
- Scenario weights.
- Effective scenario count.
- Dependence between risk components.

Construct attribution controls that reproduce selected properties of the mean-restored law without using its conditional asymmetry signal.

Potential controls:

1. Match the transformed law's expected variance.
2. Match its variance dispersion.
3. Match both expected variance and dispersion.
4. Match the overall variance distribution using bounded scenario weights.
5. Match its upside/downside allocation independently of total variance.

These are explanatory, exposed attribution controls.

They must not be confused with prospective forecasting candidates.

Determine whether the favorable V31 result can be reproduced through an unconditional correction to total risk.

Do not claim a unique causal contribution from an order-dependent decomposition.

Where feasible, examine alternative decomposition orders and report their sensitivity.

---

## 9. RESEARCH TRACK D — VOLATILITY LEVEL VERSUS UNCERTAINTY

Investigate whether our existing models predict the average amount of future volatility reasonably well but fail to estimate uncertainty around that volatility.

Evaluate:

- Mean realized variance.
- Median realized variance.
- Predictive variance of realized variance.
- Volatility of volatility.
- Quantile forecasts.
- Tail probabilities.

Compare calibrated versus original predictive intervals at nominal levels:

- 50%.
- 60%.
- 80%.
- 90%.
- 95%.

Evaluate both interval coverage and width.

Wider intervals must not automatically be considered superior.

Use proper scores, including interval scores and quantile losses.

Determine whether improved coverage comes from genuinely better calibration or simply widening every forecast.

Do not interpret nominal coverage from overlapping windows as independent binomial evidence.

---

## 10. RESEARCH TRACK E — PARAMETER AND STATE UNCERTAINTY

Previous simulations have largely generated future paths conditional on estimated model parameters and fitted states.

Investigate whether insufficient representation of estimation uncertainty explains systematic distribution errors.

Separate:

1. Future innovation uncertainty.
2. Current latent-state uncertainty.
3. Parameter estimation uncertainty.
4. Scenario-donor uncertainty.

Construct a bounded, computationally feasible uncertainty diagnostic for the Gaussian parent.

Use chronological training and dependence-preserving refits or another justified past-only uncertainty approximation.

Do not use future labels when estimating parameter uncertainty.

Compare:

- Fixed parameters and fixed state.
- State uncertainty only.
- Parameter uncertainty only.
- Combined uncertainty.

Hold the innovation construction comparable where possible.

Treat these initially as explanatory diagnostics, not additional primary candidates.

Determine whether estimation uncertainty helps explain undercoverage.

Do not assume that adding uncertainty improves forecasting.

---

## 11. RESEARCH TRACK F — STATIC VERSUS CONDITIONAL CALIBRATION

Only after establishing static calibration baselines, investigate whether current market information adds incremental value.

Use one strongly regularized conditional calibration model.

Restrict inputs to at most three pre-registered feature groups, selected from:

- Existing persistent volatility state.
- Recent realized variance.
- Eligible implied-versus-realized volatility disagreement.

Compare:

1. Original protected parent.
2. Static calibration.
3. Chronologically refitted unconditional calibration.
4. Conditional calibration.
5. Delayed conditional inputs.
6. Randomized conditional inputs.

The conditional model must beat the strongest eligible static calibration model, not merely the original uncalibrated parent.

If static calibration performs equally well, there is no demonstrated incremental benefit from conditional market intelligence.

Do not reopen broad cross-asset or technical-indicator searches.

---

## 12. PRESERVE COHERENT MARKET DISTRIBUTIONS

The calibrated forecasts must remain mathematically coherent.

Where producing joint scenario forecasts, preserve:

- Valid OHLC geometry.
- Nonnegative variance.
- Upside variance plus downside variance equals total variance.
- Consistent variance aggregation across horizons.
- Scenario-level dependence.
- Valid cumulative return construction.
- Properly normalized scenario probabilities.

For the primary risk-only joint calibration construction, preserve the protected parent's:

- Five-session directional probability.
- Twenty-one-session directional probability.
- Joint five/21-session sign-cell probabilities.
- Expected five-session arithmetic return.
- Expected 21-session arithmetic return.

Do not accidentally improve risk scores by changing expected return.

If calibration is performed only on the marginal RV distribution, explicitly identify it as a marginal risk forecast.

Do not present separately calibrated marginal distributions as a coherent joint market-path law.

Where joint calibration cannot satisfy the registered constraints, fall back to the exact parent.

Record every fallback.

---

## 13. SCENARIO CONVERGENCE — IMPORTANT

V31 observed individual joint-score gain differences of up to approximately 0.004190 when moving from 1,024 to 2,048 scenarios.

This is material relative to several reported improvements.

V32 must explicitly investigate numerical uncertainty.

Use nested common-random scenario panels, where feasible:

- 512 scenarios.
- 1,024 scenarios.
- 2,048 scenarios.
- 4,096 scenarios.
- 8,192 scenarios.

Use higher-resolution confirmation for the primary comparisons where computationally feasible.

Keep fitted calibration parameters fixed during the initial numerical convergence analysis.

Separately quantify any sensitivity arising from refitting the parameters.

Evaluate:

- Score convergence.
- Paired score-gain convergence.
- Aggregate gain sensitivity.
- Earlier/later cohort sensitivity.
- Model ordering stability.
- Effective scenario counts.
- Constraint precision.

Use several predetermined independent random streams where appropriate.

Scenario count is not an independent market sample size.

Do not declare improvements meaningful when numerical uncertainty is comparable to their measured gain.

---

## 14. REGISTER THREE PRIMARY HYPOTHESES

### H1 — Static calibration

A static, matured-label calibration of the total-variance distribution produces a practical improvement over the strongest eligible parent.

### H2 — Uncertainty calibration

Correcting predictive dispersion, independently of expected variance, improves proper scores and calibration without excessive interval widening.

### H3 — Incremental conditional information

A bounded conditional calibration model improves over the strongest static or unconditional calibration reference.

Before scoring, register:

- Exact parent.
- Model construction.
- Parameter bounds.
- Training method.
- Forecast clock.
- Horizon.
- Evaluation population.
- Primary metric.
- Practical-effect threshold.
- Secondary guardrails.
- Falsification controls.
- Reselection procedure.
- Pass/fail conditions.

All other investigations remain explanatory or secondary diagnostics.

Do not modify primary hypotheses after observing results.

---

## 15. VALIDATION AND ACCEPTANCE

Require:

- Chronological fitting.
- Matured labels.
- Exact source availability.
- Matched-origin comparisons.
- Earlier/later cohorts.
- Disjoint phases.
- 21-session block uncertainty.
- 42-session block uncertainty.
- Common-random comparisons.
- Future-information poisoning tests.
- Duplicate-feature invariance.
- Exact mathematical constraints.
- Independent score reconstruction.

Retain existing practical thresholds where applicable:

- RV CRPS improvement: 0.0005.
- Endpoint CRPS guardrail: 0.0001.
- Joint normalized semivariance score improvement: 0.01.

Preserve V31's training-derived side-specific semivariance scales and thresholds when using the same scoring functional.

Pre-register thresholds for any genuinely new scoring functional.

Use appropriate dependence-preserving null worlds for conditional model selection.

For static calibration, use paired uncertainty estimates and suitably constructed calibration-null or outcome-resampling controls that repeat the actual fitting and selection procedure.

Do not apply meaningless feature-timing permutation tests to feature-free models.

Use at least 99 null worlds where computationally feasible.

Require meaningful improvement against the strongest eligible parent, later-cohort improvement, positive lower bounds under both block lengths, phase consistency, calibration preservation and applicable reselection robustness.

No model qualifies solely because its average score improves.

All retrospective candidates remain research-exposed.

---

## 16. REQUIRED ARTIFACTS

Create a complete V32 archive containing:

1. Executive research report.
2. Prior-research novelty matrix.
3. Exact protected-parent replay.
4. Forecast calibration diagnostic report.
5. Static calibration comparison.
6. V31 improvement attribution report.
7. Variance-level versus dispersion report.
8. Parameter/state uncertainty report.
9. Static-versus-conditional comparison.
10. Joint distribution coherence report.
11. Scenario convergence report.
12. Complete leaderboard.
13. Null-world and falsification report.
14. Reproducibility manifest.

Save exact forecasts, scenario laws, model states, calibration parameters, scores, code, hashes, source receipts and failed experiments.

Keep marginal calibration results separate from coherent joint-distribution results.

Do not modify previous research artifacts.

---

## 17. PROSPECTIVE LIMITATIONS AND STOPPING RULE

Prepare a future verification protocol only if a candidate qualifies.

Do not issue operational forecasts.

The remaining 2026 calendar cannot provide sufficient independent monthly windows to establish convincing prospective evidence.

Do not extend the authorized historical scope into 2027.

If static, dispersion and conditional calibration all fail, do not automatically expand the number of models.

Document whether further retrospective work is limited primarily by:

- Missing authentic information.
- Insufficient independent observations.
- Model misspecification.
- Numerical uncertainty.
- Repeated historical selection.
- Lack of a defensible predictive mechanism.

Recommend another research version only if it addresses a genuinely unresolved and testable question.

---

## 18. FINAL QUESTIONS

Answer explicitly:

1. Are the protected volatility models systematically miscalibrated?
2. Is the problem mainly variance level, dispersion or distribution shape?
3. Can static calibration outperform the existing parents?
4. Can it reproduce the favorable V31 mean-restoration result?
5. Does additional conditional market information improve upon static calibration?
6. Does parameter or state uncertainty explain undercoverage?
7. Can calibration improve upside and downside risk simultaneously?
8. Can it preserve expected returns and directional probabilities?
9. Are the improvements numerically stable?
10. Does any model pass every acceptance requirement?
11. Which mechanisms have been disproven?
12. Is further retrospective experimentation justified, and if so, what exactly remains untested?

**The objective is not to create an increasingly complicated model. It is to determine whether the probability distributions we already possess can be made more accurate, reliable and honest.**

END OF V32 MASTER PROMPT