# NIFTY V30 — CONDITIONAL MARKET DISTRIBUTIONS, FUTURE-RISK INTELLIGENCE & VOLATILITY TERM STRUCTURE

## 1. MISSION

Conduct deep, mechanism-driven research into NIFTY's conditional future probability distributions, volatility term structure, uncertainty evolution, extreme movements and genuine future-risk predictability.

V29 demonstrated that incorporating an observed intraday price prefix can improve estimates of a partially observed five-session risk window.

However, the future simulated daily increments remained unchanged.

Therefore, V29 did not establish an improved ability to predict future market innovations.

V30 must explicitly investigate this distinction.

The central research question is:

**Can we improve our forecasts of market movements that have NOT happened yet, rather than improve a forecast merely by observing part of its outcome?**

The objectives remain comprehensive probabilistic forecasts of NIFTY, particularly over five and 21 trading sessions.

Continue exploratory research. Do not prematurely abandon scientific experimentation simply because previous hypotheses failed.

---

## 2. STRICT RESEARCH BOUNDARIES

Use exclusively 2025–2026 market observations.

Primary frozen historical research:

- January 1, 2025 through November 17, 2026.
- Preserve the original 265 weekly and 217 monthly evaluation origins.
- Preserve earlier/later cohorts and all disjoint phases.

Post-freeze observations must remain separately classified.

Do not use pre-2025 data, fitted states, initialization periods, training labels or historical performance.

Do not forecast targets extending into 2027 without explicit authorization.

This is research only.

No trades, orders, capital deployment, production model promotion, scheduler modifications or operational forecast issuance.

---

## 3. READ AND RECONSTRUCT PREVIOUS RESEARCH

Start with the complete V29 research record:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v29/2026-11-30/run-001/README.md`

Review relevant experiments from V12–V29.

Pay particular attention to:

- Options-implied distributions.
- Realized-volatility forecasting.
- Joint OHLC simulations.
- EGARCH and GJR models.
- Intraday high-frequency volatility.
- Overnight and regular-session variance.
- Temporary and persistent volatility states.
- GIFT information lifetime.
- Forecast updates.
- Conditional reliability.
- Distribution calibration.
- Horizon coherence.

Create a novelty matrix before constructing new experiments.

Do not present previously tested methods as new discoveries.

Preserve all negative findings.

---

## 4. THREE DISTINCT FORECASTING PROBLEMS

This separation is mandatory.

### Problem A: Partially observed fixed-window forecasting

Estimate the final outcome of a forecast window that has already started.

The observed portion of the outcome is known.

This is a legitimate nowcasting problem, but not necessarily future prediction.

### Problem B: Remaining-window forecasting

Predict only the unobserved portion of an existing forecast window.

Remove already realized returns, variance and excursions from the relevant target.

For example, after observing most of Monday, forecast the remaining Monday interval and Tuesday through Friday.

### Problem C: Completely future-window forecasting

Predict the next:

- One full session.
- Two full sessions.
- Three full sessions.
- Five full sessions.
- Ten full sessions.
- Fifteen full sessions.
- Twenty-one full sessions.

Exclude the current partially observed session entirely.

These are the primary targets for establishing genuine future-risk predictability.

Use exact trading-session definitions.

Do not combine these three problems into a single leaderboard.

---

## 5. RESEARCH TRACK A — DECOMPOSE THE V29 IMPROVEMENT

Determine exactly why V29's 15:00 weekly risk bridge improved.

Reconstruct the original paths using common random scenarios.

Decompose forecast improvements into:

1. Already observed return information.
2. Already observed realized variance.
3. Already observed high/low excursions.
4. Deterministic changes in the remaining time.
5. Changes in the predicted remaining intraday distribution.
6. Changes in future-session predicted distributions.

Compare:

- Unchanged original forecast.
- Exact observed-prefix replacement.
- Time-adjusted forecast.
- Past-estimated remaining-session variance.
- Conditional remaining-session update.
- Conditional future-session update.
- Combined update.

Quantify how much of the improvement comes from measuring known outcomes versus predicting unknown outcomes.

Do not attribute observed barrier touches or realized excursions to improved future-path prediction.

Use appropriate survival-conditioned barrier comparisons.

---

## 6. RESEARCH TRACK B — UPDATE THE STRONGEST PARENTS DIRECTLY

Previous clock updates often improved weaker models without outperforming stronger protected references.

V30 must avoid this weakness.

Preserve exact protected parents, including:

### Weekly endpoint direction

- V23 Brier: 0.218097.
- V26 risk-stack Brier: 0.217366.

### Weekly endpoint distribution

- V25 direct/VAR-mixture CRPS: 0.010063532.

### Monthly endpoint direction and distribution

- V23 Brier: 0.210496.
- V26 Brier: 0.210420398.
- V26 CRPS: 0.022663472.

### Monthly risk

Gaussian EGARCH:

- RV MAE: 0.032533.
- RV CRPS: 0.021846.
- QLIKE: 0.170057.

### Weekly risk

Reconstruct the exact protected raw-IV reference on matched origins.

Respect native forecast clocks.

The V23 native 09:10 forecast must never be treated as available at 08:55.

Construct one pre-registered, bounded risk-distribution update for each eligible protected risk parent.

Do not build a large collection of correction models.

If a parent cannot be reconstructed exactly, report the blocker. Do not substitute an approximation and claim a protected-parent improvement.

---

## 7. RESEARCH TRACK C — VOLATILITY TERM STRUCTURE

Investigate the distribution of expected future risk across time.

Instead of predicting only total five-session or 21-session volatility, estimate risk in individual future time bands:

- Session 1.
- Session 2.
- Session 3.
- Sessions 4–5.
- Sessions 6–10.
- Sessions 11–15.
- Sessions 16–21.

For each band, investigate:

- Expected realized variance.
- Median realized variance.
- Predictive uncertainty.
- Volatility expansion probability.
- Volatility contraction probability.
- Probability of extreme variance.
- Contribution to cumulative horizon risk.

Research whether the market's expected volatility term structure has distinct states:

- Front-loaded risk.
- Persistent elevated risk.
- Delayed risk.
- Uniform risk.
- Rapid normalization.

Define these states mathematically and using chronological training only.

Compare simple constant-variance, historical term-structure and protected model controls.

The joint scenario distribution must preserve variance aggregation across horizons.

---

## 8. RESEARCH TRACK D — MARKET RISK TRANSMISSION

V28 demonstrated that carrying a temporary volatility shock unchanged across a month was harmful.

Investigate whether the propagation of a newly observed shock can be estimated more accurately using a bounded, low-dimensional model.

Separate:

- Immediate shock.
- Temporary volatility.
- Persistent volatility.
- Overnight volatility.
- Regular-session volatility.

Potential mechanisms:

- Volatility shock size.
- Shock duration.
- Overnight versus intraday shock origin.
- Positive versus negative return shock.
- Broad-market versus concentrated shock.
- Scheduled-event versus non-event conditions.

Test only mechanisms supported by authentic available data.

Compare against:

- No future-state update.
- First-future-session-only update.
- Fixed geometric decay.
- Past-only estimated decay.
- Protected persistent-state forecasts.

Where previously tested, require a genuinely different future-only target or mechanism.

Do not manufacture a precise shock half-life if the data cannot identify it.

---

## 9. RESEARCH TRACK E — IMPLIED VS REALIZED RISK

Use authentic options-implied volatility and realized market volatility where available.

Investigate whether their disagreement provides incremental information about future risk.

Potential quantities:

- Implied volatility minus forecast realized volatility.
- Implied variance relative to realized variance.
- Short-versus-long maturity implied-volatility differences.
- Changes in implied volatility.
- Changes in the implied-realized risk relationship.
- Downside-versus-upside implied risk asymmetry.

Retain exact contract, expiry, liquidity, timestamp and quote-quality controls.

Never treat risk-neutral probabilities as physical probabilities without a justified mapping.

Distinguish:

- Risk expectations.
- Risk premia.
- Market pricing.
- Realized future outcomes.

Do not fabricate historical bid/ask data, continuous futures contracts, intraday IV snapshots or option surfaces.

If only end-of-day information is authentic, restrict that feature to its eligible forecast clock.

Determine whether implied-realized disagreement improves future-only risk forecasts against the strongest raw-IV and Gaussian EGARCH references.

---

## 10. RESEARCH TRACK F — DOWNSIDE AND UPSIDE RISK ASYMMETRY

Investigate whether different sides of the future return distribution possess different degrees of predictability.

Forecast:

- Downside realized variation.
- Upside realized variation.
- Maximum future drawdown.
- Maximum future upward excursion.
- Lower-tail return quantiles.
- Upper-tail return quantiles.
- Probability of extreme negative returns.
- Probability of extreme positive returns.
- Future barrier-touch probabilities.

Use pre-registered thresholds.

Compare symmetric and asymmetric models.

Preserve the known Gaussian no-leverage ablation as an already exposed comparison.

Do not interpret a selected tail result from very few market episodes as reliable evidence.

Report independent event counts and episode concentration.

For barrier events already observed inside a fixed window, distinguish:

- Deterministically resolved events.
- Remaining-window survival-conditioned events.
- Completely future-window events.

Only the latter two can establish incremental unknown-outcome forecasting ability.

---

## 11. RESEARCH TRACK G — CONDITIONAL DISTRIBUTION SHAPE

Investigate whether market conditions alter the shape of the future return distribution independently of direction.

Separate:

- Location.
- Scale.
- Skewness.
- Tail thickness.
- Tail dependence.
- Path dependence.

Determine whether useful conditional changes can be estimated without shifting the expected return.

Investigate small, constrained adjustments rather than unrestricted distribution fitting.

Compare:

- Symmetric Gaussian.
- Existing Student models.
- Protected empirical distribution references.
- Fixed distribution shape.
- Chronologically estimated conditional shape.
- Randomized shape controls.

A more complicated model must outperform a simple model on proper distribution scores.

Do not repeat V24–V26 distribution-shape and geometry searches without demonstrating novelty.

Use coherent probability laws.

---

## 12. RESEARCH TRACK H — CAN WE PREDICT RISK WITHOUT PREDICTING DIRECTION?

This is an important research question.

Construct direction-neutral risk forecasts.

Do not allow the risk model to obtain artificial improvement by changing directional probabilities.

Investigate whether the system can improve predictions of:

- Absolute movement.
- Realized volatility.
- Future trading range.
- Maximum drawdown.
- Extreme-movement probability.
- Time distribution of volatility.
- Expected future uncertainty.

Compare sign-neutral and sign-conditioned forecasts.

Determine whether directional information adds meaningful risk-forecasting value, or merely increases model instability.

Preserve existing directional models separately.

Do not convert risk forecasts into trading strategies.

---

## 13. INFORMATION CLOCKS AND DATA AVAILABILITY

Use eligible snapshots at:

- Previous session 17:00.
- 08:55.
- Native 09:10 where appropriate.
- 09:25.
- 10:20.
- 12:30.
- 15:00.
- Completed session, after the source-specific publication delay.

Use only genuinely available inputs.

Maintain source-specific completion buffers.

Do not fabricate:

- Intraday volume.
- VWAP.
- Order flow.
- Fresh breadth.
- Historical market depth.
- Historical consensus expectations.
- Unavailable derivative snapshots.

Explicitly distinguish reconstructed retrospective snapshots from genuinely archived forecast-time data.

---

## 14. HYPOTHESIS REGISTRY

Register at most six primary hypotheses before new fitting and scoring.

Suggested hypotheses:

- H1: Future-only risk updates outperform unchanged protected parents.
- H2: Conditional volatility term structure improves incremental-band forecasting.
- H3: Temporary shock propagation improves completely future-window risk forecasts.
- H4: Implied-realized disagreement provides incremental future-risk information.
- H5: Conditional downside/upside variation improves asymmetric risk forecasts.
- H6: Conditional distribution shape improves risk forecasting without changing directional probabilities.

Each hypothesis requires:

- Exact target.
- Feature definitions.
- Forecast clock.
- Parent.
- Model.
- Sample.
- Practical-effect threshold.
- Falsification control.
- Null construction.
- Reselection procedure.
- Pass/fail rules.
- Prior-research novelty assessment.

All additional experiments must be explicitly exploratory.

---

## 15. VALIDATION REQUIREMENTS

Preserve the original chronology.

Use matured-label fitting only.

Require:

- Matched-date comparisons.
- Earlier/later cohorts.
- Disjoint phases.
- 21-session and 42-session block uncertainty.
- Calibration.
- Coverage and interval width.
- Proper scoring rules.
- Practical improvement.
- Chronological feature normalization.
- Future-information poisoning tests.
- Duplicate-feature invariance.
- Common random scenarios.
- Scenario convergence checks.
- Exact score reconstruction.

Use at least 99 dependence-preserving conditional null worlds for primary selected experiments where feasible.

Repeat the actual model, horizon and clock selection procedures within null worlds.

Document which upstream states are held fixed and which are refitted.

A conditional null rank is not the probability that a model is valid.

All historical results remain research-exposed.

---

## 16. SEPARATE RESEARCH FROM NEW-ORIGIN VERIFICATION

Continue retrospective experimentation within the frozen dataset.

Additionally, select at most one exploratory future-risk candidate using a pre-registered rule and freeze its complete specification.

Record:

- Code hashes.
- Model configuration.
- Feature definitions.
- Training cutoff.
- Parent reference.
- Forecast clock.
- Target definitions.
- Evaluation requirements.

Prepare a separate prospective verification protocol.

Do not issue new operational forecasts or modify the existing scheduler.

Post-freeze observations already examined during research are not pristine holdout data.

Any genuinely new-origin verification must use forecasts recorded before their outcomes occur.

Only matured outcomes may be scored.

If there are insufficient remaining 2026 origins to establish meaningful evidence, explicitly report that limitation.

Do not manufacture independent validation by repeatedly resampling the same history.

---

## 17. REQUIRED ARTIFACTS

Create a complete reproducible V30 research archive containing:

1. Executive research report.
2. Prior-research novelty matrix.
3. V29 improvement decomposition report.
4. Fixed-window versus future-only comparisons.
5. Protected-parent update report.
6. Volatility term-structure report.
7. Risk transmission and shock propagation report.
8. Implied-realized risk report.
9. Downside/upside asymmetry report.
10. Conditional distribution-shape report.
11. Direction-neutral risk report.
12. Complete model comparison.
13. Null-world and falsification report.
14. Frozen candidate specification, if appropriate.
15. New-origin verification protocol.
16. Reproducibility manifest.

Preserve every tested result, including unfavorable results.

Save code, data lineage, timestamps, fitted states, probability laws, scenario paths, scores, uncertainty estimates and source hashes.

---

## 18. FINAL QUESTIONS

Answer explicitly:

1. How much of V29's improvement came from observing already realized outcomes?
2. Can we improve forecasts of completely future market risk?
3. Can we outperform the strongest protected raw-IV and Gaussian EGARCH references?
4. Can we predict which future sessions will contain the most risk?
5. Can we distinguish temporary from persistent volatility more effectively?
6. Does implied-realized volatility disagreement contain useful information?
7. Is downside risk more predictable than upside risk?
8. Can conditional distribution shape improve risk forecasts?
9. Can we forecast movement magnitude without forecasting direction?
10. Which hypotheses failed?
11. Which results are merely retrospective?
12. What genuinely new research opportunity should V31 investigate?

**Do not force a discovery. Continue exploring, falsifying and improving our understanding of NIFTY's future probability distribution.**

END OF V30 MASTER PROMPT