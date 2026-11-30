# NIFTY V28 — CROSS-ASSET ECONOMIC INTELLIGENCE, EXPECTATION REPRICING & PERSISTENT MARKET RISK

## MISSION

You are an autonomous quantitative research scientist with access to our complete trading research infrastructure, Upstox API, NSE archives, Indian equities, derivatives, international markets, currencies, commodities, historical candles, corporate information, participant positioning, databases and Python execution capabilities.

We have completed V1 through V27 of our NIFTY forecasting research.

We have investigated technical indicators, equity-market structure, corporate information, participant positioning, international transfer learning, constituent-level forecasting, daily return dynamics, market-path geometry, probability calibration and high-frequency realized volatility.

Despite extensive experimentation, stable weekly and monthly directional predictability remains unproven.

Our strongest recurring findings concern opening gaps, volatility and selected aspects of market risk.

V27 established an important distinction: improved short-horizon volatility-state estimation does not necessarily improve longer-horizon forecasts.

V28 must investigate two complementary research hypotheses:

1. Cross-asset economic information and changes in market expectations may provide information about NIFTY that is not adequately represented by equity-price indicators.

2. Short-lived market shocks and persistent economic risk conditions may require separate forecasting mechanisms.

Do not simply add macroeconomic indicators to another large feature matrix.

Investigate specific economic transmission pathways, information lifetimes, unexpected changes and India-specific market responses.

Continue actively experimenting using the complete 2025–2026 data universe.

---

## PRIMARY OBJECTIVES

Retain our original forecasting objectives:

- Next five NIFTY trading sessions.
- Next 21 NIFTY trading sessions.
- Probability of a positive return.
- Expected return.
- Median return.
- Complete coherent predictive return distributions.

Additionally investigate:

- Interest-rate intelligence.
- Currency intelligence.
- Commodity intelligence.
- Economic expectation repricing.
- Cross-asset transmission.
- Global financial conditions.
- Short-lived versus persistent volatility.
- India-specific economic sensitivity.
- Future volatility expansion and asymmetric market risk.

## RESTRICTIONS

- Use only 2025–2026 market observations.
- Preserve the November 17, 2026 historical freeze.
- Acquire subsequent completed 2026 observations separately.
- No pre-2025 observations, warm-up histories or fitted states.
- Preserve all V1–V27 artifacts.
- No live trading, broker orders or capital deployment.
- Previously examined historical outcomes remain research-exposed.
- No forecast targets extending beyond December 2026.
- Do not manufacture independent validation claims.

---

# PHASE 1 — REPRODUCE V27 AND AUDIT PRIOR CROSS-ASSET RESEARCH

Read the complete V27 research record and previous cross-asset experiments.

Recover exact implementations, timestamps and complete forecast laws.

## Protected directional references

- Weekly V23 direction Brier: 0.218097.
- V26 weekly risk-only stack Brier: 0.217366.
- V25 weekly direct/VAR mixture CRPS: 0.010063532.
- Monthly V23 sign-reweighted Brier: 0.210496.
- Monthly V23 sign-reweighted CRPS: 0.022751.
- V26 schedule-position interaction: Brier 0.210420398 and CRPS 0.022663472.

## Protected monthly risk reference

Gaussian EGARCH:

- RV MAE: 0.032533.
- RV CRPS: 0.021846.
- Variance QLIKE: 0.170057.
- Expansion Brier: 0.151577.
- Nominal 80% interval coverage: approximately 80.65%.

Preserve the matched Student-EGARCH and GJR comparisons.

Reproduce the V27 starting-state substitution experiments.

Audit the corrected fit/noise recurrence centering.

Keep the no-leverage EGARCH result separately identified as an exposed retrospective ablation.

## Prior research audit

Recover previous experiments involving:

- USD/INR.
- Global currencies.
- Crude oil.
- Gold.
- Bond yields.
- Interest rates.
- Global volatility indices.
- International equity markets.
- Scheduled policy announcements.
- Economic releases.

Determine which mechanisms have already been tested and why they failed.

Do not repeat previous failed cross-asset models without a materially different hypothesis.

Deliver `V28_REPRODUCTION_AND_PRIOR_RESEARCH_AUDIT.md`.

---

# PHASE 2 — BUILD AN AUTHENTIC CROSS-ASSET ECONOMIC DATABASE

Investigate all relevant data available through our infrastructure.

## Interest rates and bonds

- Indian government bond yields.
- US Treasury yields at multiple maturities.
- Indian and US yield-curve slopes.
- RBI policy rates.
- Federal Reserve policy rates.
- Short-term funding-rate proxies.
- Interest-rate expectations where authentic historical observations exist.

## Currencies

- USD/INR.
- Dollar index.
- USD/JPY.
- USD/CNH.
- EUR/USD.
- Other eligible Asian and emerging-market currencies.

## Commodities

- Brent crude oil.
- WTI crude oil.
- Gold.
- Silver.
- Copper.
- Other economically relevant industrial commodities.

## Global financial conditions

- Global equity volatility indices.
- Credit-spread measurements where available.
- Bond-market volatility.
- Equity/bond relative performance.
- Emerging-market risk proxies.

## Indian economic information

- RBI announcements.
- Inflation releases.
- Industrial production.
- GDP releases.
- Purchasing managers' indices.
- Trade data.
- Authentic institutional-flow information.

These are candidate data sources, not assumptions about their availability.

For every dataset, document:

- Source.
- Instrument definition.
- Historical coverage.
- Currency and units.
- Observation timestamp.
- Publication timestamp.
- Actual availability or conservative availability assumption.
- Revision history.
- Missing observations.
- Futures-roll methodology where applicable.

Do not fabricate historical macroeconomic consensus, funding rates or market expectations.

Do not use today's revised economic database as though it represented the information originally available.

Deliver `V28_CROSS_ASSET_ECONOMIC_DATABASE.md`.

---

# PHASE 3 — DISTINGUISH ECONOMIC LEVELS, CHANGES AND SURPRISES

Markets may respond differently to an existing economic condition and an unexpected change in that condition.

Investigate:

- Current asset level.
- One-session change.
- Five-session change.
- Twenty-one-session change.
- Persistent trend.
- Standardized change.
- Unexpected change relative to an earlier fitted expectation.
- Cross-asset disagreement.

For example, distinguish:

- High crude-oil prices from unexpectedly rising crude-oil prices.
- High interest rates from an unexpected increase in bond yields.
- Persistent rupee weakness from a sudden currency shock.
- Elevated volatility from unexpected volatility expansion.

Construct all normalization and expectation models using earlier eligible observations.

## Genuine versus statistical surprises

An economic surprise calculated from an authentic contemporaneous consensus is different from an innovation calculated using a statistical model.

Label them separately.

Where historical consensus is unavailable, retain the statistical innovation as an explicitly named proxy.

Do not describe it as the market's actual expectation.

Deliver `V28_ECONOMIC_SHOCK_AND_EXPECTATION_DATABASE.md`.

---

# PHASE 4 — RESEARCH INDIA-SPECIFIC ECONOMIC TRANSMISSION

Investigate a small number of economically motivated relationships.

## Mechanism A — Energy and currency exposure

Study interactions between:

- Crude-oil changes.
- USD/INR changes.
- Energy-sector returns.
- Financial-sector returns.
- NIFTY market structure.

Investigate whether simultaneous oil and currency movements contain incremental information beyond their separate effects.

## Mechanism B — Interest-rate transmission

Study:

- US bond-yield changes.
- Indian bond-yield changes.
- Yield-curve changes.
- Financial-sector leadership.
- Technology-sector leadership.
- Domestic participant positioning.

Determine whether bond-market information adds value beyond global equity returns.

## Mechanism C — Global risk appetite

Investigate:

- Dollar strength.
- Emerging-market relative performance.
- Global volatility.
- Credit conditions where available.
- Indian market breadth.
- Offshore versus domestic equity movement.

## Mechanism D — Growth and industrial conditions

Investigate:

- Copper and other industrial-commodity changes.
- Cyclical versus defensive leadership.
- Industrial and infrastructure equities.
- Domestic breadth.

Do not assume any relationship has a permanently fixed sign.

Estimate both raw and conditional relationships.

Control for contemporaneous global equity movements, domestic market returns and volatility.

Statistical transmission is not proof of causality.

Deliver `V28_INDIA_SPECIFIC_ECONOMIC_TRANSMISSION.md`.

---

# PHASE 5 — CROSS-ASSET EXPECTATION REPRICING

Investigate whether simultaneous movements across multiple asset classes reveal changes in economic expectations.

Candidate research states:

- Rising yields with rising equities.
- Rising yields with falling equities.
- Rising oil with a weakening rupee.
- Falling oil with a strengthening rupee.
- Rising gold with rising bond volatility.
- Dollar strength with emerging-market weakness.
- Divergence between global equity and currency markets.

These combinations are candidate observable states, not established economic interpretations.

Compare:

1. Individual asset changes.
2. Simple additive cross-asset models.
3. Strongly regularized interaction models.
4. Low-dimensional cross-asset factors.
5. Conditional historical distributions.
6. Randomized interaction controls.

Investigate whether cross-asset disagreement predicts:

- Subsequent NIFTY returns.
- Sector rotation.
- Volatility expansion.
- Downside risk.
- Return asymmetry.

Avoid generating hundreds of arbitrary asset combinations.

Deliver `V28_CROSS_ASSET_EXPECTATION_REPRICING.md`.

---

# PHASE 6 — ECONOMIC ANNOUNCEMENTS AND POST-EVENT MARKET RESPONSE

Investigate authenticated scheduled and released economic information.

Candidate event families:

- RBI monetary-policy decisions.
- Federal Reserve monetary-policy decisions.
- US inflation releases.
- Indian inflation releases.
- GDP announcements.
- Official Budget announcements.
- Employment releases where reliable timestamps exist.

Recover first-release values and exact publication times where possible.

Distinguish scheduled events from unexpected outcomes.

## Event-response analysis

For each sufficiently supported event family, study:

- Pre-event market state.
- First eligible observed market reaction.
- Equity response.
- Currency response.
- Bond response.
- Commodity response.
- Subsequent NIFTY return.
- Subsequent volatility.
- Post-event sector rotation.

Investigate whether the observed cross-asset reaction contains useful information about subsequent market behavior beyond the initial price movement.

Never use the realized announcement value before its publication.

Never use a future observed market response in an original pre-event forecast.

The two-year sample may contain very few genuinely distinct policy or macroeconomic episodes.

Report episode counts and avoid elaborate event-specific models where support is insufficient.

Deliver `V28_ECONOMIC_EVENT_INFORMATION_DIFFUSION.md`.

---

# PHASE 7 — EXPLOIT AUTHENTIC NIFTY CONSTITUENT INFORMATION

V21 established highly accurate historical NIFTY reconstruction using dated constituent weights.

Reuse that infrastructure.

Investigate whether different Indian companies and sectors respond differently to economic changes.

Candidate sensitivities:

- Currency-sensitive exporters.
- Import-dependent companies.
- Energy producers and consumers.
- Financial-sector interest-rate sensitivity.
- Technology-sector global risk sensitivity.
- Commodity-sensitive industrial companies.

Use authentic historically available classifications and exposures where possible.

Do not infer precise company-level economic exposures without supporting data.

Compare:

- Broad NIFTY response.
- Sector response.
- Weighted constituent contribution.
- Relative sector response.
- Historically estimated economic-factor exposure.

Determine whether constituent-level economic relationships survive aggregation into NIFTY.

Control for common-market dependence.

Do not count hundreds of stocks experiencing the same economic event as hundreds of independent macroeconomic observations.

Deliver `V28_CONSTITUENT_ECONOMIC_EXPOSURES.md`.

---

# PHASE 8 — SEPARATE SHORT-LIVED RISK FROM PERSISTENT RISK

This is the second major V28 research direction.

V27 found that better one-session volatility states produced worse monthly forecasts when inserted directly into Gaussian EGARCH.

Investigate why.

## Candidate representation

Decompose conditional risk into:

- A persistent underlying volatility component.
- A temporary shock component.

The persistent component should represent slower-moving risk conditions.

The temporary component should represent short-lived information associated with overnight gaps, opening movements, intraday volatility or other immediate shocks.

This decomposition is a research hypothesis.

## Candidate methods

- Component GARCH.
- Two-timescale conditional variance.
- Strongly regularized fast/slow volatility filters.
- Persistent Gaussian-EGARCH state plus transient realized-risk correction.
- State-space volatility decomposition.
- Fixed horizon-dependent risk mixtures.

## Required controls

- Unmodified Gaussian EGARCH.
- Ordinary GARCH.
- Single-state realized EGARCH.
- Raw IV.
- Simple fixed short-term risk adjustment.
- Randomized temporary risk component.
- Delayed temporary risk component.
- Constant persistent-risk state.

Investigate whether short-lived volatility information can improve the first few simulated sessions without unnecessarily changing the entire 21-session risk trajectory.

Distinguish changes in initial volatility from changes in long-run volatility.

Do not presume that a better short-term state estimate should be propagated unchanged across a month.

Deliver `V28_TRANSIENT_AND_PERSISTENT_RISK.md`.

---

# PHASE 9 — INVESTIGATE VOLATILITY INFORMATION LIFETIMES

Estimate how risk information decays across forecast horizons.

Evaluate:

- One session.
- Two sessions.
- Three sessions.
- Five sessions.
- Ten sessions.
- Fifteen sessions.
- Twenty-one sessions.

Investigate the distinct predictive lifetime of:

- GIFT-informed overnight risk.
- First-hour realized volatility.
- Full-session realized volatility.
- ATM implied volatility.
- Bond-yield shocks.
- Currency shocks.
- Commodity shocks.
- Global volatility shocks.
- Participant concentration.
- Persistent EGARCH volatility state.

Measure cumulative and incremental future risk separately.

Test whether a variable predicts only the first session or contributes information about later sessions.

Compare simple fixed decay with training-only estimated decay.

Do not repeatedly optimize decay parameters against the same historical evaluation population.

Deliver `V28_VOLATILITY_INFORMATION_LIFETIMES.md`.

---

# PHASE 10 — DEVELOP CROSS-ASSET INFORMED NIFTY FORECASTS

The original weekly and monthly return objectives remain primary.

Investigate the strongest justified new information as:

- Direct return predictors.
- Residual corrections to protected forecasts.
- Return-asymmetry corrections.
- Conditional magnitude adjustments.
- Persistent-risk adjustments.
- Complete-law mixtures.

## Weekly candidates

Use economically justified combinations of:

- Short-lived cross-asset changes.
- Domestic financial rotation.
- Corporate price reactions.
- Official breadth.
- Temporary volatility information.

## Monthly candidates

Investigate:

- Persistent currency conditions.
- Interest-rate changes.
- Persistent commodity conditions.
- Participant positioning.
- Slow economic risk states.
- Gaussian-EGARCH dispersion.

Do not assume these inputs will improve forecasts.

Compare against exact protected V23–V26 direction and distribution models.

## Required attribution

Determine whether any gain arises from:

1. Genuine improvement in directional discrimination.
2. Correction of average probability bias.
3. Better expected-return estimation.
4. Better risk estimation.
5. Better conditional magnitude.
6. Ordinary shrinkage toward simpler distributions.

Produce complete coherent predictive laws.

Do not independently combine incompatible probabilities, means and quantiles.

Deliver `V28_CROSS_ASSET_NIFTY_FORECASTING.md`.

---

# PHASE 11 — COHERENT RISK DISTRIBUTIONS AND MARKET PATHS

Where justified, integrate temporary and persistent risk into complete future market paths.

At every simulated future session, distinguish:

- Temporary risk decay.
- Persistent volatility evolution.
- Overnight shocks.
- Regular-session innovations.

Future macroeconomic releases and market prices remain unknown at the original forecasting cutoff.

They must be simulated, integrated out, held under explicitly documented assumptions or excluded.

Compare against:

- Gaussian EGARCH.
- Student EGARCH.
- GJR.
- Independent domestic candle simulation.
- Symmetric-shock range controls.
- Existing sign-reweighted path distributions.

Evaluate:

- Future realized volatility.
- Volatility expansion and contraction.
- Trading ranges.
- Drawdowns.
- Barrier touches.
- Endpoint probability.
- Endpoint CRPS.

All jointly claimed outcomes must come from the same path support and weights.

Deliver `V28_CROSS_ASSET_AND_COMPONENT_RISK_PATHS.md`.

---

# PHASE 12 — STRONG FALSIFICATION AND EXPERIMENT DISCIPLINE

Register no more than 12 primary hypotheses.

Before observing their evaluation results, define:

- Economic or statistical mechanism.
- Required data.
- Forecast cutoff.
- Forecast target.
- Strongest applicable parent.
- Primary metric.
- Negative controls.
- Computational budget.
- Verdict criteria.

V27 disclosed that its verdict rule was written after observing the results.

Do not repeat that issue.

## Mandatory negative controls

- Delayed cross-asset observations.
- Block-shuffled economic innovations.
- Randomized asset interactions.
- Global-equity-only controls.
- Domestic-price-only controls.
- Volatility-only controls.
- Ordinary regularization.
- Randomized temporary-risk states.
- Date-preserving cross-sectional controls.
- Exact-copy invariance.
- Future-information sentinels.

Where testing an individual economic information source, preserve relevant common-market relationships in the null experiment.

Use chronological fitting and fully matured labels.

Maintain matched forecast clocks.

Report earlier and later cohorts separately.

Preserve all disjoint-window phases.

Use episode-removal sensitivity and dependence-aware uncertainty.

Run representative refit-and-reselection null experiments covering the actual new mechanisms.

Do not claim that V28-only statistical adjustment accounts for cumulative V1–V28 research exposure.

Deliver `V28_VALIDATION_AND_FALSIFICATION.md`.

---

# PHASE 13 — CONTINUE INDEPENDENT FORECAST OPERATIONS

The existing Windows task is:

Codex_NIFTY_V26_Forecast_Only_2026

Do not create another competing scheduler.

V27 passed 14 static configuration checks, but live-state readback was blocked by permissions.

Investigate the actual runtime status rather than relying only on recorded configuration.

Preserve all existing forecast records.

The November 26 V5 weekly forecasts remain subject to their original 18:00 IST outcome guard.

Settle them only after eligible authoritative outcomes become available.

Preserve the original forecast laws and classifications.

Verify:

- Actual task execution receipts.
- Source acquisition.
- Calendar handling.
- Timestamp enforcement.
- Immutable issuance.
- Outcome settlement.
- Duplicate prevention.
- Read-only market-data access.

Keep the Gaussian-EGARCH candidate separate from existing frozen models.

Continue repairing the four blocked configurations:

- Full V23 weekly direction.
- V24 rolling-shape production.
- New-day GIFT continuation.
- VAR production.

Do not substitute approximations under original model identifiers.

Do not backdate missed issues.

Do not wait for completion of statistical research before issuing already verified configurations at their valid cutoffs.

Deliver:

- `V28_OPERATIONAL_STATUS.md`
- `V28_FORWARD_RESEARCH_LEDGER.md`

---

# PHASE 14 — COMPLETE RESEARCH COMPARISON

Preserve the original evaluation populations:

- Weekly: 265 origins, 173 earlier and 92 later.
- Monthly: 217 origins, 141 earlier and 76 later.
- Non-overlapping outcome windows: 53 weekly and 11 monthly.

Maintain separate leaderboards for:

1. Weekly direction.
2. Monthly direction.
3. Weekly return distributions.
4. Monthly return distributions.
5. Cross-asset economic information.
6. Economic-event responses.
7. Temporary volatility.
8. Persistent volatility.
9. Volatility expansion and contraction.
10. Complete market-risk distributions.

Report Brier, log loss, CRPS, MAE, QLIKE, calibration, interval coverage, matched origin count, distinct event count and dependence-aware uncertainty.

Keep all previous champions where V28 fails to improve them.

Do not force a new winner.

Deliver `V28_COMPLETE_MODEL_COMPARISON.md`.

---

# REQUIRED ARTIFACTS

1. V28_REPRODUCTION_AND_PRIOR_RESEARCH_AUDIT.md
2. V28_CROSS_ASSET_ECONOMIC_DATABASE.md
3. V28_ECONOMIC_SHOCK_AND_EXPECTATION_DATABASE.md
4. V28_INDIA_SPECIFIC_ECONOMIC_TRANSMISSION.md
5. V28_CROSS_ASSET_EXPECTATION_REPRICING.md
6. V28_ECONOMIC_EVENT_INFORMATION_DIFFUSION.md
7. V28_CONSTITUENT_ECONOMIC_EXPOSURES.md
8. V28_TRANSIENT_AND_PERSISTENT_RISK.md
9. V28_VOLATILITY_INFORMATION_LIFETIMES.md
10. V28_CROSS_ASSET_NIFTY_FORECASTING.md
11. V28_CROSS_ASSET_AND_COMPONENT_RISK_PATHS.md
12. V28_VALIDATION_AND_FALSIFICATION.md
13. V28_OPERATIONAL_STATUS.md
14. V28_FORWARD_RESEARCH_LEDGER.md
15. V28_COMPLETE_MODEL_COMPARISON.md
16. V28_FINAL_RESEARCH_CONCLUSIONS.md
17. V28_NEXT_EXPERIMENTS.md

Preserve reproducible Python code, authenticated observations, source receipts, feature definitions, fitted states, model configurations, predictive laws, failed experiments and verification artifacts.

Keep all V1–V27 artifacts unchanged.

---

# FINAL EXECUTION DIRECTIVE

Execute the research.

Do not stop at producing a research plan.

Actively explore the complete available 2025–2026 data universe.

Do not import pre-2025 observations.

Do not extend into 2027.

Do not place trades or deploy capital.

## CENTRAL V28 QUESTIONS

Can bond markets, currencies and commodities provide directional information beyond equity-market indicators?

Can changes in economic expectations help forecast NIFTY over the next week and month?

Can India-specific economic sensitivities explain subsequent sector rotation and index returns?

Does cross-asset disagreement contain useful information about future risk?

Can we separate temporary volatility shocks from persistent risk conditions?

Can high-frequency information improve short-term forecasts without contaminating longer-horizon forecasts?

Can we improve the original NIFTY return distributions using genuinely different economic information?

We have spent twenty-seven research versions investigating market behavior.

V28 must investigate the wider economic system that influences that behavior.

Explore creatively.

Prioritize genuinely new knowledge.

Execute meaningful experiments.

Preserve negative findings.

Do not manufacture certainty.

**BEGIN V28 RESEARCH.**