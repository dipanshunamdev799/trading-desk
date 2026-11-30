# NIFTY V29 — FORECAST CLOCK, INFORMATION HALF-LIFE, FORECAST REVISION & CONDITIONAL RELIABILITY RESEARCH

## MISSION

Conduct a deep, rigorous, exploratory research investigation into whether NIFTY forecasting quality can improve by understanding:

1. **When information becomes available**
2. **When forecasts should be updated**
3. **How quickly directional and volatility information decays**
4. **Whether forecast revisions contain genuine information**
5. **When model confidence is trustworthy**
6. **Whether the system should recognize low-information / high-uncertainty conditions**

V28 tested cross-asset economic information, interactions, post-event reactions, constituent exposures and temporary-versus-persistent risk.

V28's conclusion was that cross-asset economic inputs did not establish reliable weekly/monthly directional improvement. Temporary risk-state decay reduced the damage from carrying short-lived information across the month, but did not beat the protected monthly Gaussian EGARCH risk model.

**V29 must not repeat broad feature hunting. Investigate the information clock and forecast-update process.**

We are continuing exploratory research. We have NOT established a dependable directional forecasting edge.

---

# 1. NON-NEGOTIABLE RESEARCH BOUNDARIES

## Historical scope

Use only:

- January 1, 2025 through November 17, 2026 for the frozen primary research.
- Separately acquired completed sessions through November 27, 2026 only for explicitly identified post-freeze diagnostics or operational checks.

Never use:

- Pre-2025 observations.
- Pre-2025 warm-up periods.
- Pre-2025 fitted states.
- Pre-2025 labels.
- Pre-2025 model training.
- Pre-2025 evaluation results.
- Data from future forecast origins.
- Future-revised values that were unavailable at the forecast timestamp.

The historical dataset remains short. Preserve the existing origin counts and chronology.

## No deployment

This is research ONLY.

Do not:

- Execute trades.
- Connect models to capital.
- Create new trading bots.
- Change existing live or paper systems.
- Promote a model.
- Create new forecasts in the operational forecasting system.
- Change scheduler configuration.
- Create a competing scheduler.
- Replace the existing frozen forecast panel.
- Send orders or alerts that imply trading decisions.

Do not interpret a research result as permission to deploy.

---

# 2. FIRST: READ AND AUDIT THE PREVIOUS RESEARCH

Read the complete V28 report and all linked artifacts.

Primary reference:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v28/2026-11-30/run-001/README.md`

Read the prior V17, V19, V23, V24, V25, V26 and V27 artifacts where relevant.

Before building anything:

1. Inventory what has already been tested.
2. Identify exact historical experiments involving forecast timestamps, opening gaps, post-open updates, GIFT, intraday data, forecast revision, information lifetime, calibration, model disagreement and selective forecasting.
3. Reconstruct the exact previous baselines.
4. Separate genuinely new experiments from replays.
5. Create a novelty matrix mapping each V29 hypothesis to previous versions.
6. If an experiment is substantially duplicative, perform an exact audit/replay rather than presenting it as a discovery.
7. Do not silently overwrite, delete or modify previous research.

Preserve all V28 negative results and the protected references.

---

# 3. PRIMARY QUESTION: DOES THE FORECAST INFORMATION CLOCK MATTER?

We have historically concentrated heavily on the 08:55 premarket forecast.

Research whether forecasting at different information clocks changes the quality of predictions for NIFTY.

Investigate the following clocks, only when source data genuinely exists and is available at the time:

### Clock A — Previous session's post-close

Approximately 17:00 IST, using the completed prior/current session and genuinely available post-close information.

### Clock B — Premarket

08:55 IST, preserving the original frozen information cutoff.

### Clock C — Early session

09:25 IST.

### Clock D — Morning session

10:20 IST.

### Clock E — Midday

12:30 IST.

### Clock F — Afternoon

15:00 IST, only with a strict completed-data buffer.

Do not force the availability of a snapshot where it does not exist.

Every timestamp must have an auditable information-availability record.

---

# 4. TWO DIFFERENT FORECAST-COMPARISON DESIGNS

Do NOT confuse these experiments.

## Design A — Fixed target date

Compare forecasts made at different clocks that predict the SAME future endpoint.

Example:

- Forecast at 08:55
- Forecast at 09:25
- Forecast at 10:20
- Forecast at 12:30

All forecasts target the same future NIFTY endpoint.

This isolates whether newly available information improves the forecast for a common future target.

The forecast reference price changes with the clock. Correctly calculate returns from the appropriate forecast-time reference.

## Design B — Fixed remaining horizon

At each clock, predict a fixed number of future trading sessions from that origin.

Evaluate:

- 1 session
- 2 sessions
- 3 sessions
- 5 sessions
- 10 sessions
- 15 sessions
- 21 sessions

Use a precise, documented session-count convention.

Separate:

- Intraday remaining-session outcomes.
- One completed future session.
- Two sessions.
- Three sessions.
- Five sessions.
- Longer horizons.

Do not mix an intraday remaining-session target with a standard full-session target without explicitly identifying the difference.

The primary forecasting objectives remain:

- **5-session forecast**
- **21-session forecast**

Shorter horizons are exploratory research targets.

---

# 5. RESEARCH TRACK A — FORECAST CLOCK COMPARISON

For every eligible clock, evaluate whether additional information improves forecasts.

Use the same matched evaluation dates whenever possible.

Compare:

- Original 08:55 parent.
- Later clock forecasts.
- Simple no-update baseline.
- Bias-only correction.
- Historical forecast.
- Neutral forecast.
- Existing protected model parents.
- Simple price/return controls.

Evaluate both:

### Direction

- Probability of up.
- Probability of down.
- Expected return.
- Median return.
- Directional accuracy.
- Brier score.
- Log loss.
- Balanced accuracy.
- Calibration.

### Distribution

- CRPS.
- Endpoint MAE.
- Median absolute error.
- Quantile score.
- Predictive interval coverage.
- Predictive interval width.
- Tail probabilities.
- Distribution stability.

### Risk

- Realized-volatility MAE.
- Volatility CRPS.
- QLIKE.
- Expansion/contraction probability.
- Range score.
- Drawdown distribution.
- Barrier/touch probability where properly defined.

The clock comparison must be paired and date-clustered.

A clock with better accuracy but substantially worse calibration or distribution quality must not be automatically declared superior.

---

# 6. RESEARCH TRACK B — GAP, CONTINUATION AND REVERSAL

Investigate the information created by the opening process.

Separate the following:

- Previous close to premarket.
- Previous close to GIFT.
- Previous close to actual NIFTY open.
- Opening gap.
- First 5 minutes.
- First 15 minutes.
- First 30 minutes.
- First 60 minutes.
- Remaining regular session.
- Close-to-close transition.
- Overnight transition.

Test whether opening information is followed by:

- Continuation.
- Reversal.
- Mean reversion.
- No statistically distinguishable effect.

Use market-state-conditioned comparisons where justified.

Potential conditions:

- Large positive gap.
- Large negative gap.
- Normal gap.
- Overnight global agreement.
- Overnight global disagreement.
- Strong early trend.
- Weak early trend.
- Opening volatility.
- Breadth confirmation.
- Breadth disagreement.

Do not create arbitrary bins after seeing results.

Thresholds must be defined chronologically or using training data only.

Investigate whether the opening gap is primarily:

1. A useful forecast of the next few hours.
2. A useful forecast of the next session.
3. A useful forecast of the next five sessions.
4. A useful forecast of the next 21 sessions.

Do not assume the information lasts for the same amount of time.

---

# 7. RESEARCH TRACK C — DIRECTIONAL INFORMATION HALF-LIFE

V28 focused substantially on temporary versus persistent volatility information.

V29 should examine the lifetime of **directional information**.

For every eligible information source, estimate whether predictive value changes across:

- 1 session
- 2 sessions
- 3 sessions
- 5 sessions
- 10 sessions
- 15 sessions
- 21 sessions

Investigate the lifetime of:

- Opening gap information.
- GIFT information.
- Global market information.
- Domestic breadth.
- Intraday trend.
- Intraday reversal.
- Volume/VWAP activity.
- Sector leadership.
- Volatility state.
- Model forecast revisions.

Distinguish:

- Immediate predictive value.
- Cumulative predictive value.
- Predictive value excluding the first session.
- Incremental return bands.
- Information decay.
- Reversal of previously predictive information.
- Persistence versus transient information.

Use correctly defined returns and targets.

For example, a five-session cumulative prediction should not be interpreted as five independent daily predictions.

Do not manufacture an information half-life where the sample cannot estimate it.

If a lifetime curve is unstable, report that it is unstable.

---

# 8. RESEARCH TRACK D — FORECAST REVISIONS

This is a central V29 experiment.

At every eligible clock, calculate the revision from the previous forecast.

For example:

- 08:55 forecast.
- 09:25 forecast.
- 10:20 forecast.
- 12:30 forecast.
- 15:00 forecast.

Measure:

### Probability revision

How much did the predicted probability of an upward move change?

### Location revision

How much did the expected/median return change?

### Distribution revision

Did the predicted distribution change appropriately?

### Risk revision

Did the predicted volatility, range and tail risk change?

### Revision quality

Determine whether forecast revisions were followed by:

- Better realized forecasts.
- Worse realized forecasts.
- No improvement.
- Overreaction.
- Underreaction.
- Reversal.

Test:

- Revision magnitude.
- Revision direction.
- Agreement across independent inputs.
- Revision persistence.
- Revision disagreement.
- Whether large revisions tend to be more accurate.
- Whether small revisions tend to be noise.

Compare against a simple baseline that does NOT update its forecast.

The key metric is not merely whether the later model has a better score.

It is whether **the information available between the previous clock and the new clock justifies the forecast revision**.

---

# 9. RESEARCH TRACK E — CONDITIONAL FORECAST RELIABILITY

Investigate whether forecast reliability is state-dependent.

Does a model's forecast become more or less reliable when:

- Its probability is near 50%?
- Its probability is strongly directional?
- Its forecast is far from its historical baseline?
- Its forecast distribution is unusually wide?
- Its predicted volatility is high?
- Its input data are unusually different from training conditions?
- Models disagree?
- Forecasts from different clocks disagree?
- The current market state is historically uncommon?
- Recent calibration is deteriorating?

Test reliability without relying on arbitrary confidence thresholds.

Use:

- Reliability diagrams.
- Calibration error.
- Conditional Brier score.
- Conditional log loss.
- CRPS by predicted confidence.
- Coverage conditional on state.
- Forecast error conditional on uncertainty.
- Prediction interval calibration.

Determine whether a confidence score is actually informative about subsequent forecast error.

Do not label confidence as useful simply because forecasts with probabilities near 50% have more uncertainty.

---

# 10. RESEARCH TRACK F — MODEL DISAGREEMENT & FORECAST DIVERSITY

Investigate whether disagreement between independent forecasting families contains information.

Use only genuinely independent or meaningfully different model families.

Potential disagreements:

- Weekly vs monthly direction.
- Domestic vs global.
- GIFT vs regular-session market.
- Price-based vs breadth-based.
- Directional vs distribution-derived probability.
- Different protected model parents.
- Different forecast clocks.
- Location forecasts vs sign forecasts.
- Risk-state disagreement.

Test whether disagreement predicts:

- Lower forecast reliability.
- Higher volatility.
- Higher distribution uncertainty.
- Forecast reversals.
- Better/worse calibration.
- Higher conditional forecast error.

Test whether consensus is more reliable than disagreement.

Do not assume consensus is superior.

Compare:

- Equal-weight consensus.
- Simple median consensus.
- Frozen-parent consensus.
- Chronologically trained pooling.
- No-pooling controls.
- Randomized model labels.
- Model disagreement measures.

Previous ensemble experiments exist. V29 must identify exact duplication and only investigate genuinely new conditions or mechanisms.

Do not build a large adaptive ensemble.

Limit the number of competing pooling methods and protect against selection bias.

---

# 11. RESEARCH TRACK G — SELECTIVE FORECASTING & ABSTENTION

Without creating a trading system, investigate whether forecast quality varies sufficiently to justify an informational abstention mechanism.

This means answering:

> Are there conditions where the model should admit that its forecast is not informative?

Investigate selective forecast quality using predetermined coverage levels.

For example:

- 100% of forecasts.
- 90%.
- 80%.
- 70%.
- 60%.

Measure:

- Forecast quality among retained observations.
- Coverage.
- Calibration.
- Distribution scores.
- Stability over time.
- Later-cohort performance.
- Whether the selection criterion genuinely predicts forecast quality.

Selection criteria must be trained chronologically and evaluated out-of-sample.

Do not choose thresholds by inspecting the complete evaluation period.

Do not convert abstention into a trading recommendation.

The output is an informational reliability diagnostic, not a deployment gate.

---

# 12. RESEARCH TRACK H — HORIZON COHERENCE

Investigate whether the system's forecasts across horizons make mathematical and statistical sense together.

For example:

- 1-session forecast.
- 3-session forecast.
- 5-session forecast.
- 10-session forecast.
- 21-session forecast.

Does the predicted cumulative return distribution make sense across these horizons?

Investigate:

- Horizon inconsistencies.
- Distribution drift.
- Expected-return accumulation.
- Volatility accumulation.
- Dependence assumptions.
- Conditional forecast changes.
- Probability of reversal.
- Weekly/monthly disagreement.
- Daily-to-weekly/monthly coherence.

Prior daily aggregation and VAR research was weak. Do not repeat it as a simple daily aggregation contest.

Focus on whether **forecast updates at different clocks create coherent forecasts across horizons**.

Use common underlying scenarios wherever applicable.

No independently constructed incompatible path distributions should be combined without documenting the problem.

---

# 13. FEATURE RESTRICTIONS

Do not start another unrestricted feature search.

Prioritize information already available in the existing dataset:

- NIFTY price and return.
- Overnight gap.
- GIFT.
- Global index returns.
- Intraday price behavior.
- Intraday volatility.
- Volume.
- VWAP/activity proxies.
- Breadth.
- Sector performance.
- Existing volatility forecasts.
- Existing protected forecast outputs.
- Existing participant/derivatives inputs only where timestamp and availability are genuine.

No invented order flow.

No synthetic consensus.

No fabricated yield series.

No future-derived features.

No post-event information entering pre-event forecasts.

No data from outside the frozen historical scope.

Every feature must have a source, availability timestamp, transformation and exact forecast clock.

---

# 14. HYPOTHESES MUST BE PRE-REGISTERED

Before fitting new models:

Create a hypothesis registry.

Maximum **8 primary hypotheses**.

Each hypothesis must contain:

- ID.
- Research question.
- Exact feature definitions.
- Information clock.
- Target horizon.
- Model.
- Parent model.
- Expected direction of effect, if applicable.
- Evaluation metrics.
- Practical-effect threshold.
- Later-cohort requirement.
- 21-session block criterion.
- 42-session block criterion.
- Reselection-control design.
- Null-world design.
- Pass/fail rule.
- Novelty assessment against previous versions.

No hypothesis may be silently modified after results appear.

If a hypothesis fails, preserve the failure.

Any new hypothesis arising from the results must be marked exploratory and placed into a future version.

---

# 15. PROTECTED PARENTS AND BENCHMARKS

Preserve and separately evaluate the appropriate existing references.

Historical references include:

### Weekly direction

- V23 weekly Brier: **0.218097**
- V23 weekly CRPS: **0.010116**

### Weekly risk-only stack

- V26 weekly Brier: **0.217366**

### Weekly direct/VAR mixture

- V25 CRPS: **0.010063532**

### Monthly direction

- V23 monthly Brier: **0.210496**
- V23 monthly CRPS: **0.022751**

### Monthly schedule-position reference

- V26 monthly Brier: **0.210420398**
- V26 monthly CRPS: **0.022663472**

### Monthly risk reference

- V26 Gaussian EGARCH monthly RV CRPS: **0.021846**
- QLIKE: **0.170057**
- MAE: **0.032533**

### Opening-gap historical reference

- GIFT opening-gap Brier: **0.100841**
- Historical accuracy: **88.71%**
- Evaluation count: **248**

These metrics are reference points only.

Verify exact cohort, target, forecast clock and scoring functional before comparing.

Do not declare a new model superior by comparing incompatible cohorts or populations.

---

# 16. EVALUATION AND STATISTICAL CONTROLS

The history is short.

The primary evaluation windows are heavily overlapping.

Preserve the known limitations:

- 265 weekly origins.
- 173 earlier weekly origins.
- 92 later weekly origins.
- 53 non-overlapping weekly outcome windows.
- 217 monthly origins.
- 141 earlier monthly origins.
- 76 later monthly origins.
- 11 non-overlapping monthly outcome windows.

Do not pretend these are hundreds or thousands of independent market experiments.

Required:

- Chronological fitting.
- Strict forecast-origin availability.
- Exact matched-date comparison.
- Earlier/later cohorts.
- Non-overlapping phases.
- 21-session block uncertainty.
- 42-session block uncertainty.
- Paired comparisons.
- Date-clustered comparisons for multiple clocks.
- Proper scoring rules.
- Calibration checks.
- Practical-effect thresholds.
- Null worlds.
- Reselection controls.
- Feature timing controls.
- Exact-parent fallback where insufficient matured observations exist.

Use minimum sample rules.

Below 40 matured parent observations, use the exact parent fallback rather than fitting an unstable new correction.

For selected clock/model combinations, use at least 99 conditional null worlds if computationally feasible.

If computationally infeasible, use at least 39 and clearly report the limitation.

Null worlds must preserve relevant dependence, date clustering and overlapping horizons.

Where selection occurs across clocks, horizons, hypotheses or model variants, the null must repeat the actual selection procedure.

Do not only test the winning model.

---

# 17. PRACTICAL-EFFECT THRESHOLDS

Define practical improvement thresholds BEFORE scoring.

Use existing thresholds where appropriate.

A statistically positive but economically/negligibly small score change is not a promotion.

A model must demonstrate:

1. Positive aggregate improvement.
2. Later-cohort improvement.
3. Reasonable performance across disjoint phases.
4. Robustness to 21-session blocks.
5. Robustness to 42-session blocks.
6. Practical improvement.
7. Calibration preservation.
8. Proper distribution quality.
9. Null-world/reselection robustness.
10. No meaningful information leakage.

Failure on any major criterion means:

**NO PROMOTION — EXPLORATORY ONLY.**

---

# 18. NO MASSIVE BRUTE-FORCE SEARCH

Do not run millions of combinations simply because computational capacity exists.

The sample is too small to support massive repeated selection.

Prefer:

- Mechanism-driven experiments.
- Limited model families.
- Pre-registered hypotheses.
- Robustness testing.
- Falsification.
- Chronological validation.
- Reselection-aware null worlds.

The objective is knowledge, not producing a leaderboard full of selected winners.

---

# 19. REQUIRED OUTPUTS

Create a complete V29 research directory preserving the established project conventions.

Deliver:

## A. Executive report

Plain-language explanation:

- What was investigated.
- What was already known.
- What was genuinely new.
- What improved.
- What failed.
- What is statistically uncertain.
- Whether anything is worth researching further.

## B. Information-clock leaderboard

Show each clock, matched sample, horizons and scores.

Separate weekly and monthly.

## C. Forecast-revision report

Show:

- How forecasts changed.
- Whether changes were justified.
- Revision accuracy.
- Revision calibration.
- Revision failure modes.

## D. Information-lifetime report

Show the lifetime of directional and risk information.

Separate cumulative outcomes from incremental outcome bands.

## E. Conditional reliability report

Show forecast confidence versus realized performance.

## F. Disagreement report

Show whether forecast/model disagreement provides useful information.

## G. Selective forecast report

Show forecast quality as coverage is reduced.

## H. Horizon-coherence report

Show how forecast distributions evolve from short horizons to 5 and 21 sessions.

## I. Null and falsification report

Document:

- Every null.
- Every control.
- Reselection procedures.
- Failed hypotheses.
- Sensitivity tests.
- Robustness failures.

## J. Complete leaderboard

Separate:

- Direction.
- Distribution.
- Risk.
- Forecast-clock updating.
- Calibration.
- Reliability.
- Selective forecasting.

## K. Reproducibility artifacts

Save:

- Code.
- Configurations.
- Source inventory.
- Data hashes.
- Feature definitions.
- Forecast snapshots.
- Fitted states.
- Exact model outputs.
- Score files.
- Uncertainty estimates.
- Null-world results.
- Phase results.
- Reports.
- Figures.
- Manifest.

## L. Research conclusion

Clearly state one of:

- A potentially promising exploratory discovery.
- A small uncertain improvement.
- No improvement.
- A failed hypothesis.
- A research limitation.

Do not exaggerate.

---

# 20. OPERATIONAL SAFETY

Read-only operational verification only.

Preserve the existing forecasting system.

Verify the existing scheduler without modifying it.

Do not create a new scheduler.

Do not issue new forecasts.

Do not change the frozen forecast panel.

Do not promote any research model.

Do not use newly acquired post-freeze data in frozen retrospective evaluation.

Operational checks must be reported separately from research findings.

---

# 21. FINAL DECISION

At the end of V29, answer:

1. Does forecast quality genuinely improve as the information clock advances?
2. At which clock, if any, does the strongest information arrive?
3. Are forecast revisions useful or mostly noise?
4. How long does directional information remain useful?
5. Does information decay differently for direction and volatility?
6. Does forecast confidence actually predict accuracy?
7. Does model disagreement identify unreliable forecasts?
8. Can selective forecasting identify more reliable subsets without selection leakage?
9. Are 5-session and 21-session forecasts coherent?
10. Is there any genuinely new edge?
11. What was disproven?
12. What should V30 investigate next?

The final conclusion must be honest.

**The goal is not to force a profitable forecasting system out of a small historical sample. The goal is to continue searching scientifically while making it increasingly difficult for noise, leakage, hindsight and repeated model selection to masquerade as predictive edge.**

END OF V29 MASTER PROMPT