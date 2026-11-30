# NIFTY V26 — MARKET-PATH GEOMETRY, DIRECTIONAL PERSISTENCE & CONDITIONAL RISK INTELLIGENCE

## MISSION

You are an autonomous quantitative research scientist with access to our complete trading research infrastructure, Upstox API, NSE archives, Indian equities, global markets, derivatives, corporate disclosures, participant positioning, historical candles, constituent holdings, databases and Python execution capabilities.

We have completed V1 through V25 of our NIFTY forecasting research.

V25 investigated daily return innovations, dynamic conditional distributions and recursive multi-session forecasting.

Its primary directional findings were negative. However, it produced two interesting risk candidates:

- Fitted-state VAR monthly range CRPS: 0.012909.
- Zero-drift EGARCH monthly expansion Brier: 0.166967.

It also completed reconstruction of all ten original native forecasting configurations.

V26 must investigate a new central hypothesis:

**Can the structure and geometry of future market movements be predicted more reliably than the final return, and can that information improve our original weekly and monthly predictive distributions?**

Do not merely repeat earlier volatility, path-simulation or regime-classification experiments.

Investigate scale-independent path properties, directional persistence, volatility concentration, market efficiency ratios, drawdown and recovery, and the relationship between future market-path shape and terminal return.

Continue actively experimenting with 2025–2026 observations.

Run genuine forecast issuance independently of the research experiments.

---

# PRIMARY OBJECTIVES

Retain our original objectives:

- NIFTY return over the next five trading sessions.
- NIFTY return over the next 21 trading sessions.
- Positive-return probability.
- Expected return.
- Median return.
- Complete predictive distributions.

Additionally investigate:

- Future trend persistence.
- Directional efficiency.
- Path roughness.
- Trading ranges.
- Drawdown and recovery.
- Volatility concentration.
- Return asymmetry.
- Future barrier touches.
- Joint endpoint and risk distributions.

## RESTRICTIONS

- Use only 2025–2026 market observations.
- Preserve the November 17, 2026 frozen historical vintage.
- Acquire additional completed 2026 observations separately.
- No pre-2025 observations or fitted states.
- Preserve all V1–V25 artifacts.
- No live trading, broker orders or capital deployment.
- All previously examined historical outcomes remain research-exposed.
- Do not issue forecast targets extending into 2027.
- Do not manufacture independent validation claims.

---

# WORKSTREAM A — OPERATIONAL FORECAST ISSUANCE

This workstream must execute independently of the statistical research.

Do not postpone forecast issuance until V26 is complete.

## A1. Verify the reconstructed native pipeline

Read the V25 engineering reports and exact configuration manifests.

V25 reported:

- 10/10 original native configurations reconstructed.
- 4,386 historical reconstruction instances.
- Date generalization on five post-freeze dates.
- 15 concrete laws staged.

Verify which exact configurations are ready for future issuance.

Keep the separate full V23 worst-environment weekly direction model classified BLOCKED BY REPLAY until its international/GIFT feature states and chronological residuals reproduce exactly.

The available location-only variant is not an interchangeable substitute.

## A2. Establish a forecast-only runner

Separate:

- Source acquisition.
- Historical training preparation.
- Chronological fitted-state preparation.
- Final input snapshot.
- Forecast-law generation.
- Immutable issuance.
- Outcome settlement.

The runner must not require completion of another statistical research version.

Use explicit decision dates, information cutoffs and official exchange-session calendars.

Implement idempotency, source freshness checks, duplicate-issue prevention, cutoff enforcement and explicit failure states.

Where local scheduling is authorized and available, configure and verify a dedicated forecast-only task.

If unattended execution is unavailable, document the exact operational blocker and provide a verified manual command.

## A3. Frozen research panel

Prioritize distinct verified models:

### Weekly

- Neutral or historical benchmark.
- V14 original parent.
- V18 corporate correction.
- Strong verified V23 or V24 distribution candidate.

### Monthly

- Neutral benchmark.
- V21 positioning parent.
- V23 sign-reweighted distribution.
- V24 rolling historical shape.

### Risk

- Weekly ATM IV reference.
- Weekly IV/RV expansion reference.
- Monthly GJR volatility.
- Monthly Student-t EGARCH expansion.
- V25 fitted-state VAR path candidate, once its production implementation is verified.

### Opening

- Existing GIFT NIFTY pre-auction forecast.

Do not include unverified configurations.

Do not retrospectively issue forecasts for missed cutoffs.

## A4. Preserve existing forward evidence

Maintain all 17 prior issues.

Preserve the resolved V4 late diagnostic and the genuine November 26 GIFT forecast.

Resolve November 26 endpoint forecasts only after their original session and 18:00 IST outcome guard have completed.

Verify authoritative outcomes.

Archive all new issues with actual timestamps, source receipts, model hashes, complete predictive laws and target dates.

Prospective evidence must remain separate from retrospective research.

Deliver:

- V26_FORECAST_ONLY_RUNNER.md
- V26_OPERATIONAL_VERIFICATION.md
- V26_FORWARD_RESEARCH_LEDGER.md

---

# WORKSTREAM B — STATISTICAL RESEARCH

## PHASE 1 — EXACT REPRODUCTION AND BENCHMARK AUDIT

Recover exact model IDs, forecast clocks, target definitions and saved laws.

### Directional and endpoint references

| Model | Brier | CRPS |
|---|---:|---:|
| V23 weekly direction | 0.218097 | 0.010116 |
| V23 weekly distribution | 0.220248 | 0.010090 |
| V24 weekly distribution | 0.222114 | 0.010072 |
| V25 weekly direct/VAR mixture | Recover exact | 0.010063532 |
| V23 monthly sign reweighting | 0.210496 | 0.022751 |
| V24 rolling monthly shape | 0.212337 | 0.022705 |
| V24 Student/GJR sign-weighted path | Recover exact | 0.022693259 |

### Risk and path references

| Objective | Score |
|---|---:|
| Weekly offshore/domestic volatility MAE | 0.036469 |
| Monthly GJR volatility MAE | 0.033179 |
| Weekly IV/RV expansion Brier | 0.152707 |
| Monthly Student-EGARCH expansion Brier | 0.172872 |
| V25 zero-drift EGARCH monthly expansion | 0.166967 |
| V25 zero-drift GJR monthly range CRPS | 0.014096 |
| V25 fitted-state VAR monthly range CRPS | 0.012909 |
| V24 sign-weighted independent-candle range CRPS | 0.013633 |

Preserve the distinct forecast clocks.

Recompute all comparison scores on identical eligible origins.

Do not assume the V25 range candidate is superior to V24 merely because its reported point estimate is smaller.

Reproduce V25's corrected state-volatility units and horizon-specific risk thresholds.

Do not restore withdrawn first-pass implementations.

Deliver V26_REPRODUCTION_AND_BENCHMARKS.md.

---

## PHASE 2 — BUILD A MARKET-PATH GEOMETRY DATABASE

Construct a chronological database of historical five-session and 21-session NIFTY paths.

Use authenticated daily OHLC and eligible intraday data.

For every realized path, calculate:

### Endpoint geometry

- Signed terminal return.
- Absolute terminal return.
- Terminal return relative to initial forecast volatility.

### Excursion geometry

- Maximum upside excursion.
- Maximum downside excursion.
- High-low range.
- Maximum drawdown.
- Maximum recovery from a prior low.

### Directional geometry

- Percentage of positive sessions.
- Percentage of negative sessions.
- Longest same-direction sequence.
- Number of direction changes.
- Cumulative signed return.
- Cumulative absolute daily return.

### Directional efficiency

Define a close-to-close efficiency ratio:

Efficiency = absolute cumulative log return / sum of absolute daily log returns.

Handle zero denominators explicitly.

Investigate separate signed and unsigned efficiency measures.

### Volatility geometry

- Realized variance.
- Downside semivariance.
- Upside semivariance.
- Largest daily variance contribution.
- Volatility concentration across sessions.
- Overnight versus regular-session variance contribution.

### Temporal geometry

- Session of maximum high.
- Session of minimum low.
- Session-level first passage.
- Recovery duration.
- Time spent above or below the origin.
- Contribution of the first week to the monthly endpoint.

Do not infer unavailable intrabar ordering from daily OHLC.

All historical path labels become eligible only after the required observation window has completed.

Deliver V26_MARKET_PATH_GEOMETRY_DATABASE.md.

---

## PHASE 3 — SEPARATE VOLATILITY SCALE FROM PATH SHAPE

This is the central V26 scientific investigation.

A market can have elevated volatility but remain directionally inefficient. Another market can produce a persistent trend without unusually high realized volatility.

Investigate normalized path properties:

- Range divided by realized volatility under a consistent horizon convention.
- Drawdown divided by realized volatility.
- Absolute endpoint displacement relative to total path variation.
- Directional efficiency.
- Upside/downside excursion imbalance.
- Variance concentration.
- Overnight contribution.
- Persistence of return signs.

Future realized volatility may be used to define historical diagnostic labels.

It must not be used as a forecast-origin feature.

For genuine forecasts, estimate the joint distribution of future volatility and normalized geometry, or use an eligible predicted-volatility anchor.

Do not multiply independently forecast scale and shape quantities without addressing their dependence.

Compare:

1. Unconditional historical shape.
2. Volatility-conditioned shape.
3. Momentum-conditioned shape.
4. Positioning-conditioned shape.
5. Breadth-conditioned shape.
6. Strongly regularized joint scale-shape estimation.

Determine whether market-path properties contain predictable structure beyond future volatility alone.

Deliver V26_SCALE_INDEPENDENT_PATH_INTELLIGENCE.md.

---

## PHASE 4 — EXPLAIN THE V25 FITTED-STATE VAR RANGE RESULT

Investigate why the V25 fitted-state VAR achieved monthly range CRPS of 0.012909.

Perform controlled component ablations.

Compare:

- Unchanged fitted-state VAR.
- Zero-drift fitted-state VAR.
- Fixed-state simulation.
- Mean-reverting state simulation.
- Randomized state transitions.
- Fitted-state volatility without fitted location.
- Fitted-state location without fitted volatility.
- Joint innovation sampling.
- Independently sampled state innovations.
- Historical residual path sampling.

Keep origin information, scenario budgets and random numbers matched where applicable.

Determine whether improvement comes from:

- More accurate volatility evolution.
- Changes in daily volatility concentration.
- Serial dependence.
- Cross-state innovation dependence.
- Conditional return asymmetry.
- Better intraday excursions.
- Distribution widening.
- Changes in return-location behavior.

Specifically compare against V23/V24 domestic-candle and diffusion references.

If simple controls reproduce the improvement, preserve the simpler explanation.

Deliver V26_VAR_RANGE_MECHANISM_FORENSICS.md.

---

## PHASE 5 — DEEP VOLATILITY-TRANSITION RESEARCH

Investigate the V25 zero-drift EGARCH expansion result.

The reported monthly expansion Brier was 0.166967 versus 0.172872 for the protected Student-EGARCH reference.

However, its monthly volatility-level MAE remained worse than GJR.

Determine whether transition forecasting requires a different distribution from point-volatility forecasting.

### Required targets

- Volatility expansion by 25%.
- Volatility expansion by 50%.
- Volatility contraction by 20%.
- Entry into high-volatility conditions.
- Persistence of high volatility.
- Volatility concentration within the horizon.

Preserve the original threshold definitions.

Compare:

- Raw implied volatility.
- GJR.
- EGARCH.
- Student-t EGARCH.
- IV/RV mixtures.
- Conditional historical volatility distributions.
- State-dependent volatility-transition models.

Investigate whether a model can correctly estimate transition probabilities despite weaker point-volatility accuracy.

Assess calibration, Brier, log loss, QLIKE, CRPS and interval coverage separately.

Deliver V26_VOLATILITY_TRANSITION_INTELLIGENCE.md.

---

## PHASE 6 — FORECAST DIRECTIONAL PERSISTENCE

We have struggled to forecast whether the market will finish higher or lower.

Investigate whether it is more feasible to forecast how persistently it may move.

### Candidate targets

- High directional efficiency.
- Low directional efficiency.
- Persistent upward movement.
- Persistent downward movement.
- Volatile direction changes.
- Large excursion with a small terminal return.
- Large initial movement followed by recovery.
- Concentration of return in one or two sessions.

Define each event before evaluation using training-derived thresholds or fixed economically interpretable thresholds.

Avoid retrospectively selecting favorable path categories.

### Candidate information

- Financial-sector rotation.
- Market breadth.
- Constituent contribution concentration.
- Participant positioning.
- Corporate price reactions.
- ATM IV.
- Recent realized volatility.
- Recent directional efficiency.

Compare against unconditional frequencies, simple momentum controls and volatility-conditioned historical probabilities.

A forecast of strong future trend persistence does not establish the direction of that trend.

Deliver V26_DIRECTIONAL_PERSISTENCE_FORECASTING.md.

---

## PHASE 7 — JOINT MARKET-PATH PROBABILITY MODELS

Construct coherent complete paths using the strongest justified risk anchors.

Investigate:

### A. Historical geometry mixture

Retrieve fully matured historical paths and scale them using eligible conditional volatility forecasts.

### B. Dynamic conditional shape model

Allow path properties to vary with a small number of validated market-state variables.

### C. Empirical innovation model

Generate daily innovations with conditional dependence and appropriate intraday excursion behavior.

### D. Scale-shape mixture

Jointly sample future volatility and normalized path geometry.

### E. Direct endpoint-informed paths

Reweight or transform complete paths using a protected direct endpoint law.

### F. Conservative complete-law mixture

Mix complete path generators instead of independently combining incompatible marginal statistics.

All endpoint, range, drawdown, volatility and barrier outcomes must come from the same path support and weights when joint coherence is claimed.

Compare against independent-candle, contiguous-candle, constant-volatility bridge, Student-t GJR and fitted-state VAR controls.

Deliver V26_JOINT_MARKET_PATH_DISTRIBUTIONS.md.

---

## PHASE 8 — TEST WHETHER PATH INTELLIGENCE IMPROVES DIRECTION

The original NIFTY forecasting objective remains central.

Investigate whether predicted path geometry contains information that can improve endpoint forecasts.

Candidate mechanisms:

- Predicted persistence combined with a weak directional forecast.
- Predicted range combined with positioning-informed location.
- Predicted asymmetry combined with corporate residual correction.
- Predicted volatility concentration combined with historical endpoint distributions.
- Conditional sign-magnitude distributions.

Compare against the strongest direct V23 and V24 parents.

### Critical leakage safeguard

Historical realized path geometry is a future outcome.

When using predicted path geometry as an input to another model, generate it chronologically at each historical origin.

Do not train the endpoint model on realized future efficiency, realized future range, realized volatility or future trend classifications.

Any stacked predictor must use genuinely chronological first-stage predictions.

Determine whether geometry-informed forecasting improves direction, or only risk.

Deliver V26_GEOMETRY_INFORMED_ENDPOINT_FORECASTING.md.

---

## PHASE 9 — NEW DIRECTIONAL RESEARCH TRACK: SCHEDULED MARKET STRUCTURE

Allocate a smaller, distinct research track to information associated with known market-calendar structures.

Investigate where authentic historical evidence permits:

- Derivative expiry proximity.
- Monthly and quarterly portfolio-rebalancing periods.
- Officially announced index changes.
- Publicly scheduled policy decisions.
- Scheduled earnings concentration.
- Holiday-related session gaps.
- Contract-roll periods.

These mechanisms have appeared in earlier research, mainly as risk controls or event features.

V26 should investigate explicit interactions between scheduled market structure, participant positioning and subsequent return persistence.

Separate known schedules from realized event outcomes.

Do not infer the size or direction of institutional rebalancing flows without supporting data.

Compare against ordinary calendar controls.

Prioritize economically interpretable hypotheses rather than searching arbitrary day-of-week and month-of-year patterns.

Given the two-year sample, acknowledge that annual seasonality and rare scheduled events may have extremely limited support.

Deliver V26_SCHEDULED_MARKET_STRUCTURE_RESEARCH.md.

---

## PHASE 10 — PARAMETER UNCERTAINTY AND ROBUST PATH GENERATION

V25's six-origin parameter sensitivity produced mean probability standard deviations of approximately:

- Weekly: 12.11 percentage points.
- Monthly: 19.52 percentage points.

Investigate why uncertainty accumulated so strongly.

Separate:

- Return-location parameter uncertainty.
- Volatility parameter uncertainty.
- State-transition uncertainty.
- Innovation uncertainty.
- Future feature uncertainty.

Compare:

- Fixed parameters.
- Block-refitted parameters held for an entire simulated path.
- Strongly regularized parameter distributions.
- Zero-location parameter mixtures.
- Conservative complete-law averaging.

Investigate whether parameter uncertainty has a larger effect on directional probability than on range and volatility.

Expand representative-origin diagnostics only where computationally feasible.

Do not treat six selected origins as population estimates.

Use exact finite-law calculations where available and sufficient simulation budgets otherwise.

Deliver V26_ROBUST_PATH_PARAMETER_ESTIMATION.md.

---

## PHASE 11 — COMPREHENSIVE FALSIFICATION

Register no more than 12 materially distinct primary hypotheses.

Mandatory controls:

- Unconditional historical path geometry.
- Zero-drift models.
- Volatility-only models.
- Random historical paths.
- Temporally shuffled paths.
- Randomized state transitions.
- Shifted market-state inputs.
- Independent versus joint scale-shape sampling.
- Matched simple GARCH and EGARCH controls.
- Strongest prior endpoint and path models.

Test future-information poisoning and exact-copy invariance.

Use chronological fitting, matured labels, training-only transformations, exact forecast-clock matching and matched populations.

Preserve earlier/later comparisons and all disjoint-window phases.

Run representative refit-and-reselection nulls that specifically cover the selected path-geometry mechanisms.

Do not claim that V26-only adjustment accounts for cumulative V1–V26 search exposure.

Deliver V26_VALIDATION_AND_FALSIFICATION.md.

---

## PHASE 12 — COMPLETE RESEARCH COMPARISON

Preserve:

- 265 weekly origins: 173 earlier and 92 later.
- 217 monthly origins: 141 earlier and 76 later.
- 53 and 11 non-overlapping outcome windows.

Maintain separate leaderboards for:

1. Weekly direction.
2. Monthly direction.
3. Weekly return distributions.
4. Monthly return distributions.
5. Volatility levels.
6. Volatility transitions.
7. Trading ranges.
8. Directional persistence.
9. Drawdowns and recovery.
10. Barrier probabilities.
11. Scale-independent path geometry.
12. Joint market-path distributions.

Report proper scores, calibration, coverage, interval width, matched origin count, disjoint outcome count, numerical uncertainty and dependence-aware statistical uncertainty.

Preserve the strongest earlier models whenever V26 fails to improve them.

Do not force a new champion.

Deliver V26_COMPLETE_MODEL_COMPARISON.md.

---

# REQUIRED ARTIFACTS

Produce:

1. V26_FORECAST_ONLY_RUNNER.md
2. V26_OPERATIONAL_VERIFICATION.md
3. V26_FORWARD_RESEARCH_LEDGER.md
4. V26_REPRODUCTION_AND_BENCHMARKS.md
5. V26_MARKET_PATH_GEOMETRY_DATABASE.md
6. V26_SCALE_INDEPENDENT_PATH_INTELLIGENCE.md
7. V26_VAR_RANGE_MECHANISM_FORENSICS.md
8. V26_VOLATILITY_TRANSITION_INTELLIGENCE.md
9. V26_DIRECTIONAL_PERSISTENCE_FORECASTING.md
10. V26_JOINT_MARKET_PATH_DISTRIBUTIONS.md
11. V26_GEOMETRY_INFORMED_ENDPOINT_FORECASTING.md
12. V26_SCHEDULED_MARKET_STRUCTURE_RESEARCH.md
13. V26_ROBUST_PATH_PARAMETER_ESTIMATION.md
14. V26_VALIDATION_AND_FALSIFICATION.md
15. V26_COMPLETE_MODEL_COMPARISON.md
16. V26_FINAL_RESEARCH_CONCLUSIONS.md
17. V26_NEXT_EXPERIMENTS.md

Preserve reproducible source code, feature definitions, source receipts, configurations, fitted states, complete predictive laws, simulation parameters, failed experiments and verification artifacts.

Keep all V1–V25 research artifacts unchanged.

---

# FINAL EXECUTION DIRECTIVE

Execute both workstreams.

Do not stop at producing a research plan.

Do not delay genuine issuance of verified existing models while developing new ones.

Continue actively exploiting the complete 2025–2026 market-data universe.

Investigate genuinely different mechanisms.

Do not import pre-2025 observations.

Do not extend into 2027.

Do not place trades or deploy capital.

## CENTRAL V26 QUESTIONS

Can market-path geometry be forecast beyond volatility scale?

Why did the V25 fitted-state VAR improve monthly range predictions?

Can we predict future directional persistence without confidently predicting direction?

Can we improve volatility-transition forecasting beyond the strongest existing EGARCH and IV/RV systems?

Can predicted market-path structure improve our original weekly and monthly endpoint forecasts?

Can scheduled market structure reveal new directional information?

Can our reconstructed native forecasting systems begin accumulating genuine forward evidence while retrospective research continues?

We have spent twenty-five research versions investigating where the market might finish.

V26 must investigate the structure of how it gets there.

Be creative.

Execute meaningful experiments.

Preserve negative findings.

Prioritize knowledge over experiment counts.

Do not manufacture certainty.

**BEGIN V26 RESEARCH.**