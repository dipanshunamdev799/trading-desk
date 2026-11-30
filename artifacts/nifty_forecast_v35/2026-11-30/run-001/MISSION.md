# NIFTY V35 — MOVEMENT MAGNITUDE, RANGE EXPANSION, MARKET BEHAVIOR & CONDITIONAL VOLATILITY INTELLIGENCE

## 1. MISSION

Continue our comprehensive NIFTY forecasting research using the entire authentic available dataset.

V34 established that most of V33's full-day directional accuracy can be reproduced by a simple predicted-opening-gap model combined with historical regular-session returns.

V34 did not establish a dependable new directional advantage after the market opens.

However, several secondary findings were promising:

- HAR-scaled future-range CRPS improved from 0.00112002 to 0.00092320.
- Future path-risk QLIKE improved from 0.431349 to 0.219560.
- Future drawdown and upward-excursion distributions improved.
- Range-expansion Brier improved from 0.172599 to 0.158886 with the base market-state model.
- Richer inputs improved expansion Brier further to 0.156405.
- Narrow-range Brier improved from 0.176180 to 0.161220.
- Participant/event information produced a small intraday QLIKE improvement relative to HAR.
- Directional forecasting remained unqualified.

V35 must investigate these findings rigorously.

The central research question is:

**Can we predict the magnitude, timing, range and behavioral characteristics of future NIFTY movements, even when their direction is uncertain?**

Continue investigating directional information where genuinely new mechanisms exist, but make movement magnitude and future-risk intelligence the main research objectives.

---

## 2. HISTORICAL SCOPE AND SAFETY

Use exclusively 2025–2026 market observations.

Primary frozen historical scope:

- January 1, 2025 through November 17, 2026.
- Preserve the original 466 available sessions.
- Preserve V33/V34 development and confirmation chronology.
- Preserve existing weekly and monthly references.

Do not use pre-2025 warm-up data, fitted states, observations or labels.

Keep post-freeze observations separately classified.

Do not represent previously examined observations as pristine validation data.

Do not extend forecast targets into 2027 without explicit authorization.

This is research only.

No trades, orders, capital allocation, production promotions, scheduler modifications or new operational forecasts.

---

## 3. REVIEW PREVIOUS RESEARCH

Read the complete V34 research archive:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v34/2026-11-30/run-001/README.md`

Review relevant V12–V33 artifacts concerning:

- Implied volatility.
- HAR.
- Realized volatility.
- Intraday high-frequency data.
- Opening-gap intelligence.
- Range and barrier forecasts.
- Conditional path generation.
- Forecast information clocks.
- Temporary and persistent volatility.
- Asymmetric risk.
- Distribution calibration.
- Daily and intraday forecasting.

Create a novelty matrix.

Reconstruct previously reported findings before testing extensions.

Do not repeat identical historical experiments and announce them as discoveries.

---

## 4. EXACTLY REPRODUCE THE V34 RISK FINDINGS

Reconstruct the original V34:

- HAR forecast.
- HAR-scaled scenario laws.
- Future-range distributions.
- Drawdown distributions.
- Upward-excursion distributions.
- Range-expansion classifier.
- Narrow-range classifier.
- Historical-frequency controls.
- Participant/event risk model.

Verify exact:

- Forecast clocks.
- Target intervals.
- Eligible populations.
- Scenario construction.
- Feature definitions.
- Source eligibility.
- Fitted states.
- Evaluation scores.

Identify which improvements resulted from better volatility forecasts and which, if any, resulted from additional predictive information beyond volatility.

Preserve all original results.

---

## 5. DEFINE DISTINCT FORECASTING TARGETS

Do not combine incompatible risk quantities.

### T1 — Future absolute return

Absolute return from the issue-time reference to a future endpoint.

### T2 — Future realized variance

Use authentic future minute returns over the specified target interval.

Keep one-minute and subsampled five-minute definitions separate.

### T3 — Future trading range

Highest future price divided by lowest future price, minus one.

Also retain log-range where appropriate.

### T4 — Future maximum drawdown

Distinguish close-grid drawdown from OHLC-based drawdown envelopes.

### T5 — Future upward excursion

Define the maximum future high relative to the initial reference price.

Do not confuse this with trough-to-peak run-up.

### T6 — Range expansion

Retain V34's primary definition:

Future range exceeds 1.5 times the preceding 21-observation same-clock/horizon median.

### T7 — Range contraction

Retain V34's definition:

Future range is below 0.75 times the preceding 21-observation same-clock/horizon median.

### T8 — Extreme movement

Predict predefined absolute-return and future-range threshold events.

### T9 — Direction

Preserve up/down forecasts as a separate objective.

A better range forecast must not be presented as better direction prediction.

---

## 6. FORECAST CLOCKS AND HORIZONS

Investigate premarket and intraday forecasts at genuinely supported clocks.

Primary premarket reference:

- 08:55 IST.

Primary intraday references:

- 09:25.
- 10:20.
- 12:30.
- 14:00.

Additional clocks may be used for secondary mechanism diagnostics.

Investigate:

- Next 5 minutes.
- Next 15 minutes.
- Next 30 minutes.
- Next 60 minutes.
- Next 90 minutes.
- Next 120 minutes.
- Remaining regular session.
- Next full trading session.

Preserve separate weekly and monthly forecasting lanes.

No target may extend past the actual session end unless explicitly defined as a multi-session or overnight target.

Use exact buffered source eligibility.

Distinguish:

1. Physically future movement from issue time.
2. Movement from the latest available buffered reference.
3. The elapsed but not yet published interval.
4. Already observed market movement.

Do not credit predictions for outcomes that have already occurred.

---

## 7. TRACK A — RANGE EXPANSION AND CONTRACTION

This is the main V35 investigation.

V34 identified promising range-expansion and narrow-range probability forecasts.

Test whether these results survive stronger benchmarks.

Required comparisons:

- Historical event frequency.
- Same-clock/horizon rolling event frequency.
- Time-of-day-conditioned historical distribution.
- Current volatility-state model.
- HAR-derived event probability.
- HAR-scaled empirical range distribution.
- V34 base market-state model.
- V34 richer-feature model.
- One bounded new conditional model.

The HAR-derived event probability is particularly important.

If the expansion threshold is known and HAR already produces a predictive range distribution, calculate the expansion probability directly from that distribution.

Do not claim a new classifier is useful merely because it beats historical frequency.

It must demonstrate incremental information beyond the strongest eligible volatility-based distribution.

Investigate expansion and contraction jointly.

Report:

- Brier.
- Log loss.
- Calibration.
- Precision and recall.
- Event frequency.
- False-positive frequency.
- Probability discrimination.
- Dependence-aware uncertainty.
- Chronological stability.

Do not select probability thresholds using confirmation outcomes.

---

## 8. TRACK B — VOLATILITY COMPRESSION AND EXPANSION

Investigate whether the market's recent behavior predicts future expansion or contraction.

Potential inputs:

- Recent realized volatility.
- Range relative to historical same-clock range.
- ATR compression.
- Bollinger-band width.
- Donchian-channel width.
- Short-versus-long volatility ratio.
- Time spent within a narrow price band.
- Distance from recent extrema.
- Overnight gap magnitude.
- Opening-range size.
- Recent high-frequency variation.
- Previous-session compression.

Test:

- Compression followed by expansion.
- Compression followed by continued compression.
- Elevated volatility followed by persistence.
- Elevated volatility followed by normalization.

Do not assume that low volatility necessarily precedes a breakout.

Compare against HAR and simple volatility mean-reversion controls.

Use time-of-day-normalized measurements.

---

## 9. TRACK C — WHEN IS THE NEXT LARGE MOVE LIKELY?

Investigate the timing of future movement rather than only its total magnitude.

Construct coherent incremental risk bands over the remaining session.

For example:

- Next 5 minutes.
- Minutes 6–15.
- Minutes 16–30.
- Minutes 31–60.
- Minutes 61–120.
- Remaining session.

Investigate:

- Expected realized variance in each band.
- Expected contribution to remaining-session variance.
- Probability of a range expansion in each band.
- Probability of the first future barrier touch.
- Probability of prolonged compression.

Compare against:

- Historical intraday seasonality.
- HAR-based risk allocation.
- Flat risk allocation.
- Current-state-adjusted allocation.

Include a fixed-total-risk-budget control to isolate timing intelligence from changes in the overall variance estimate.

Do not invent intrabar first-passage ordering.

Treat unresolved touches as censored where appropriate.

Report independent event and date counts.

---

## 10. TRACK D — CONDITIONAL MARKET BEHAVIOR

Investigate whether future market behavior can be predicted from information available at the decision time.

Potential behaviors:

- Trending market.
- Range-bound market.
- Reversal market.
- Volatility expansion.
- Volatility contraction.
- Opening-range continuation.
- Opening-range failure.

Retain exact V33/V34 definitions where appropriate.

Develop separate future-only definitions when the inherited label includes an already observed portion of the session.

Do not treat overlapping events as mutually exclusive regimes.

Compare:

- Historical event frequencies.
- Time-of-day-conditioned frequencies.
- Gap-conditioned frequencies.
- HAR-conditioned probabilities.
- Simple price-state models.
- Bounded multi-factor models.

Distinguish predicting a trending session from predicting its direction.

A model may estimate that a strong trend is likely without knowing whether it will be upward or downward.

---

## 11. TRACK E — HAR ENHANCEMENT

HAR has repeatedly been a strong historical reference.

Do not replace it with a weaker complicated model.

Investigate a limited family of justified extensions:

- Intraday seasonality-adjusted HAR.
- Overnight/regular-session HAR decomposition.
- Upside/downside realized-variation inputs.
- Jump-sensitive HAR.
- Realized-range-based HAR.
- Conditional HAR with eligible implied volatility.
- HAR with event/participant context.

Use authentic observations only.

Where jump measures are investigated, distinguish statistical jump proxies from confirmed jump events.

Compare against the exact inherited HAR specification and strong same-clock alternatives.

Test whether improvement survives both:

- Direct variance forecasting.
- Coherent future-path distribution forecasting.

Do not compare models using incompatible RV, QV or QLIKE definitions.

---

## 12. TRACK F — FUTURES AND OPTIONS MOVEMENT INTELLIGENCE

Use corrected next-live-expiry information from V33/V34.

Investigate whether derivatives provide better information about movement magnitude than direction.

Potential inputs:

- ATM implied volatility.
- Implied expected movement.
- Volatility skew.
- Term structure.
- OI concentration.
- Strike-level volume.
- Near-ATM versus OTM contract activity.
- Distance to major OI concentrations.
- Futures OI changes.
- Futures volume.
- Basis.
- Expiry proximity.

Research whether derivatives inputs improve predictions of:

- Future range.
- Volatility expansion.
- Volatility contraction.
- Extreme movement.
- Future barrier touches.
- Remaining-session risk.

Compare against HAR, price-distance and historical event controls.

Specifically test whether options OI improves future barrier prediction after accounting for:

- Strike distance.
- Implied volatility.
- Historical volatility.
- Time remaining.
- Expiry.
- Round-number effects.

Do not assume OI levels are support or resistance.

Use only genuine historical derivatives observations.

Do not fabricate intraday options chains, signed order flow, dealer positions, historical bid/ask data or Greeks.

Record data-blocked hypotheses separately from failed hypotheses.

---

## 13. TRACK G — MULTI-FACTOR MOVEMENT INTELLIGENCE

The agent may use any authentic factor from the existing dataset.

Potential groups:

### Technical structure

- EMA/SMA slopes.
- Trend consistency.
- Moving-average separation.
- Support/resistance proximity.
- Compression and breakout structure.

### GIFT NIFTY

- Latest eligible movement.
- Seven-session weighted history.
- Basis.
- Forecast residuals.
- Opening surprise.

### Domestic indices

- BANK NIFTY.
- FINNIFTY.
- NIFTY IT.
- Other available sector indices.
- SENSEX only if authentic eligible data is recovered.

### Global markets

- US equities.
- Asian equities.
- European markets.
- Global futures.

### Commodities and currencies

- Crude oil.
- Gold.
- Silver.
- Copper.
- USD/INR.
- Dollar index.

### Market internals

- Breadth.
- Constituent dispersion.
- Sector leadership.
- Concentration of index movements.

### Participant and event information

- Eligible derivatives participant positions.
- Corporate events.
- Scheduled economic announcements.
- Expiry context.

Investigate whether these inputs predict movement scale even when their directional information is weak.

Use feature-group ablation and redundancy controls.

Do not reopen an unrestricted search across thousands of arbitrary interactions.

Focus on mechanisms with a plausible relationship to future risk.

---

## 14. TRACK H — COHERENT FUTURE PRICE DISTRIBUTIONS

Construct a joint predictive law for:

- Future closing price.
- Future high.
- Future low.
- Future range.
- Future realized volatility.
- Maximum drawdown.
- Maximum upward excursion.
- Future barrier probabilities.

Compare:

1. Original historical path library.
2. Exact V34 HAR-scaled paths.
3. HAR-scaled paths with bounded shape correction.
4. HAR-scaled paths with improved conditional risk allocation.
5. Sign-neutralized scenario laws.

Do not assume an improved marginal volatility distribution produces a better joint price-path distribution.

Evaluate all relevant proper scores.

Preserve:

- Valid OHLC geometry.
- Nonnegative variance.
- Arithmetic compounding.
- Consistent range and extrema.
- Scenario-level dependence.
- Valid probability normalization.

Where the experiment is intended to isolate risk improvement, preserve the parent's directional probability and expected arithmetic return.

Document exact constraints and fallback rules.

Do not silently change expected returns to improve movement scores.

---

## 15. TRACK I — FUTURE RANGE CALIBRATION

V34's HAR-based path risk intervals exhibited overcoverage:

- Nominal 80% coverage was approximately 89.58%.
- Nominal 90% coverage was approximately 96.12%.

Investigate whether this reflects:

- Excessive predictive dispersion.
- Systematic range overestimation.
- Conditional distribution errors.
- Incorrect scenario geometry.
- Numerical approximation.

Use small, predetermined static calibration controls before conditional corrections.

Compare coverage, interval width and proper interval scores.

Do not improve nominal coverage by arbitrarily widening intervals.

Preserve the lessons from V32:

Static calibration can improve certain marginal distributions without improving coherent joint laws or beating stronger protected models.

Do not reopen broad volatility-calibration research unless genuinely new daily or intraday mechanisms justify it.

---

## 16. TRACK J — CONDITIONAL DIRECTIONAL RESEARCH

Do not abandon directional prediction.

However, V35 should avoid repeating V34's broad unconditional directional search.

Investigate a narrower question:

**Does a genuinely pre-outcome prediction of movement magnitude identify conditions under which directional forecasting becomes more informative?**

For example:

- Forecast high-volatility state.
- Forecast compression state.
- Forecast range expansion.
- Forecast persistent movement.
- Forecast narrow range.

Evaluate directional probabilities conditional on these predicted states.

Do not condition a deployable forecast on the actual future realized state.

Realized-state conditioning is permitted only as an explicitly labeled diagnostic.

Compare against:

- Neutral probabilities.
- Unconditional directional parents.
- Matched-coverage controls.
- Simple past-known volatility states.

Test whether any apparent directional improvement survives selection-aware controls.

Do not claim that predicting movement magnitude automatically provides directional intelligence.

---

## 17. TRACK K — OPTION-RELEVANT MOVEMENT DIAGNOSTICS

This track is research only.

Investigate whether physical future-movement forecasts differ systematically from option-implied movement estimates.

Potential quantities:

- Forecast physical range versus implied movement.
- Forecast absolute return versus implied movement.
- Forecast volatility versus implied volatility.
- Probability of exceeding predetermined movement thresholds.

Distinguish:

- Realized volatility.
- Absolute endpoint movement.
- High-low range.
- Implied volatility.
- Option premium.

These are not interchangeable.

A large intraday high-low range does not automatically produce profitable option buying.

Do not claim profitability without a separate, authentic execution-aware option-pricing study including premiums, expiry, theta, spread, transaction costs and entry/exit timing.

Do not generate trade recommendations.

---

## 18. PRIMARY HYPOTHESES

Register no more than six primary hypotheses before new confirmation scoring.

Suggested hypotheses:

### H1 — Range expansion

Conditional expansion forecasts outperform the strongest HAR-derived and historical event-probability benchmarks.

### H2 — Range contraction

Conditional narrow-range forecasts outperform strong same-clock historical and HAR-derived controls.

### H3 — Future movement magnitude

HAR-based conditional distribution models improve future range and excursion forecasts beyond the exact V34 HAR-scaled parent.

### H4 — Risk timing

Conditional risk allocation improves incremental future-band forecasts while preserving the expected total-risk budget.

### H5 — Derivatives information

Eligible futures/options information improves future movement forecasts beyond HAR and price structure.

### H6 — Conditional direction

Pre-outcome predicted movement states identify incremental directional information beyond neutral and protected controls.

Every hypothesis must specify:

- Exact features.
- Target.
- Clock.
- Horizon.
- Parent.
- Model.
- Training method.
- Practical threshold.
- Primary metric.
- Guardrails.
- Null-world design.
- Selection procedure.
- Pass/fail rules.

Treat additional studies as secondary or exploratory.

---

## 19. VALIDATION

Preserve V34's chronology:

- Development through December 31, 2025.
- Confirmation through November 17, 2026.

Both remain historically research-exposed.

Use:

- Matured-label fitting.
- Walk-forward evaluation.
- Date-clustered scoring.
- Nested chronological selection.
- Past-only normalization.
- Whole-date embargo.
- Overlap-aware purging.
- Earlier/later cohorts.
- Quarterly performance.
- Matched-origin comparisons.
- Effective sample-size diagnostics.
- 5-, 10-, 21- and 42-session block uncertainty.
- Future-information poisoning.
- Duplicate-feature invariance.
- Independent score reconstruction.
- Scenario convergence.

Use at least 99 appropriate dependence-preserving null worlds where computationally feasible.

Repeat the actual screening and selection procedure.

Account for selection across clocks, horizons, model families and primary hypotheses.

Secondary V34 findings do not automatically possess selection-adjusted significance.

A new version number does not make previously examined history independent.

---

## 20. ACCEPTANCE CRITERIA

Retain V34's applicable practical thresholds, including:

- Directional Brier gain of at least the maximum of 0.0025 and 1% of development-control loss.
- Risk QLIKE gain of at least the maximum of 0.01 and 2% of development-HAR loss.
- Intraday return CRPS gain of at least the maximum of 0.00001 and 2% of development-control CRPS.

Pre-register practical thresholds for range-event Brier, range CRPS and incremental-band scores before confirmation evaluation.

Require:

1. Meaningful improvement over the strongest eligible parent.
2. Positive later-cohort performance.
3. Positive lower uncertainty bounds under both 21- and 42-session blocks.
4. At least 60% positive eligible quarters.
5. Calibration preservation.
6. No excessive interval widening.
7. Applicable selection-adjusted null evidence.
8. Numerical stability.
9. No leakage.
10. Exact reproducibility.

If a candidate fails, retain the finding with its correct exploratory classification.

Do not force a promotion.

---

## 21. CUMULATIVE RESEARCH KNOWLEDGE BASE

This is mandatory from V35 onward.

Create a cumulative findings register covering V1–V35.

For each established or promising finding, save:

- Finding ID.
- Original research version.
- Forecasting objective.
- Exact model.
- Required inputs.
- Forecast clock.
- Target definition.
- Evaluation population.
- Historical performance.
- Strongest comparator.
- Statistical limitations.
- Data limitations.
- Reproduction status.
- Current research status.
- Exact artifact references.

Create a separate negative-findings register.

Include tested ideas that failed, why they failed, and whether the failure was caused by:

- Lack of predictive information.
- Weak sample size.
- Leakage.
- Incorrect timing.
- Missing data.
- Stronger benchmark performance.
- Poor calibration.
- Selection instability.

Do not allow valuable previous findings to disappear merely because the latest version found no replacement.

---

## 22. PRESERVE THE EXISTING FORECAST ENGINE REFERENCES

Maintain the strongest existing research references separately.

### Daily

- V16/V17 GIFT opening intelligence.
- V33 price/GIFT full-day direction.
- V34 predicted-gap plus historical-session distribution.
- V33/V34 HAR regular-session risk.
- V27 GIFT-informed total quadratic variation.
- V34 HAR-scaled future-range distributions.

### Weekly

- V23/V26 directional references.
- V25 return-distribution reference.
- Raw-IV risk reference.

### Monthly

- V23/V26 directional references.
- V26 return-distribution reference.
- Gaussian EGARCH.
- Ordinarily refreshed Gaussian future-risk reference.

Do not combine incompatible best scores into one fictional model.

Do not claim these references are independently validated.

Do not modify the existing operational system.

---

## 23. REQUIRED ARTIFACTS

Create a complete V35 research archive containing:

1. Executive report.
2. Prior-research novelty inventory.
3. Exact V34 risk-result reproduction.
4. Range-expansion research report.
5. Range-contraction research report.
6. Volatility compression/expansion report.
7. Future-risk timing report.
8. Market-behavior classification report.
9. HAR enhancement report.
10. F&O movement-intelligence report.
11. Multi-factor contribution report.
12. Coherent future-price distribution report.
13. Future-range calibration report.
14. Conditional directional research report.
15. Option-relevant movement diagnostics.
16. Complete model leaderboard.
17. Null-world and falsification report.
18. Cumulative V1–V35 findings register.
19. Cumulative negative-findings register.
20. Consolidated forecasting model inventory.
21. Candidate specifications where supported.
22. Reproducibility manifest.

Save all data lineage, code, source receipts, feature definitions, forecasts, probability laws, scores, fitted states and failed experiments.

Preserve all previous research artifacts.

---

## 24. FINAL RESEARCH QUESTIONS

Answer explicitly:

1. Can we predict future range expansion?
2. Can we predict future range contraction?
3. Do these forecasts outperform HAR-derived probabilities?
4. Can we forecast when the next large movement is likely?
5. Does volatility compression provide incremental predictive information?
6. Can we identify future trending or range-bound behavior?
7. Can we outperform the existing HAR future-risk models?
8. Does F&O data improve magnitude forecasts?
9. Do technical indicators provide better risk information than directional information?
10. Do seven-session memory features help future movement prediction?
11. Can we improve future high and low distributions?
12. Can we improve future drawdown and excursion forecasts?
13. Can we calibrate future range probabilities reliably?
14. Do predicted movement states improve directional forecasting?
15. Which findings survive the strongest comparators?
16. Which findings remain merely exploratory?
17. What have we learned cumulatively across all 35 research versions?
18. What genuinely new research opportunity remains?

**The purpose is to expand our forecasting engine beyond bullish and bearish probabilities into a comprehensive understanding of future NIFTY movement, risk, range and market behavior.**

Continue creative research, but never confuse predictive accuracy with historical selection or trading profitability.

END OF V35 MASTER RESEARCH PROMPT