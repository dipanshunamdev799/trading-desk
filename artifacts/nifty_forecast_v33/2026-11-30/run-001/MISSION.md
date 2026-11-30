# NIFTY V33 — COMPREHENSIVE DAILY MARKET PREDICTION, MULTI-FACTOR INTELLIGENCE & INTRADAY DISTRIBUTION FORECASTING

## 1. MISSION

Expand our existing NIFTY forecasting research to include comprehensive **daily NIFTY prediction** as a third primary objective alongside weekly and monthly forecasting.

We have completed 32 research versions and accumulated an extensive market dataset, forecasting infrastructure, mathematical models and research findings.

V33 must leverage everything we have collected and learned.

The objective is to investigate whether daily NIFTY movements can be predicted using combinations of:

- Technical indicators.
- Moving-average slopes.
- GIFT NIFTY.
- Previous-session behavior.
- Domestic market indices.
- Futures and options data.
- Open interest and contract volume.
- Global markets.
- Commodities.
- Currencies.
- Market breadth.
- Institutional positioning.
- Corporate information.
- High-frequency market behavior.
- Cross-market relationships.
- Statistical and machine-learning approaches.

Do not restrict research to the user's suggested factors.

You are encouraged to develop creative, mathematically justified approaches using any authentic information available within the authorized dataset.

The ultimate objective is a comprehensive probabilistic forecasting system capable of describing the upcoming NIFTY trading session.

Do not merely produce another indicator leaderboard.

Investigate which information is useful, when it becomes useful, how signals interact, how long they remain useful, and whether they genuinely improve predictions of unknown outcomes.

---

# 2. HISTORICAL SCOPE AND RESEARCH SAFETY

Use exclusively market observations from 2025–2026.

Primary frozen historical scope:

- January 1, 2025 through November 17, 2026.

Retain the established frozen weekly and monthly populations.

For daily research, construct the maximum eligible chronological daily population from the frozen historical dataset.

Do not unnecessarily restrict daily research to the original weekly or monthly evaluation origins.

Daily targets have different maturity, warm-up and eligibility requirements.

Explicitly calculate:

- Total available sessions.
- Feature warm-up requirements.
- Eligible forecast origins.
- Training observations.
- Evaluation observations.
- Matched comparison populations.
- Missing-data populations.
- Earlier and later cohorts.
- Non-overlapping outcome counts.
- Effective sample-size diagnostics.

Do not assume that non-overlapping daily outcomes are statistically independent.

Do not use:

- Pre-2025 observations.
- Pre-2025 warm-up data.
- Pre-2025 fitted model states.
- Pre-2025 historical performance.
- Future observations.
- Future-revised information unavailable at the forecast timestamp.
- Targets extending into 2027 without explicit authorization.

Separately preserve previously acquired post-freeze observations.

Previously examined post-freeze data cannot be represented as pristine validation data.

This is research only.

No trades, orders, capital deployment, production promotions, operational forecast issuance or scheduler modifications.

---

# 3. READ AND LEARN FROM ALL PREVIOUS RESEARCH

Begin by reading:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v32/2026-11-30/run-001/README.md`

Review the relevant artifacts from V1–V32, particularly:

- Technical indicator research.
- Domestic rotation and breadth research.
- Global market and lead-lag research.
- Corporate announcement research.
- Derivatives positioning research.
- GIFT NIFTY opening-gap research.
- Intraday continuation and reversal research.
- High-frequency volatility research.
- Daily return modeling.
- Forecast-clock experiments.
- Options-implied distributions.
- Coherent OHLC scenario construction.
- Volatility and distribution calibration.

Create a detailed prior-research inventory.

Identify which daily forecasting experiments already exist.

Separate:

1. Exact reproduction of previous results.
2. Previously investigated ideas applied to genuinely different daily targets.
3. Completely new research hypotheses.

Do not discard a factor merely because it failed to predict weekly or monthly outcomes.

A signal that is useless over 21 sessions may be valuable over one session.

However, do not repeat an already failed identical daily experiment without a specific reason.

---

# 4. DEFINE ALL DAILY FORECASTING TARGETS

This is essential.

Let:

- C₋₁ = previous completed NIFTY closing price.
- O = upcoming/current session opening price.
- H = session high.
- L = session low.
- C = session closing price.

Construct the following distinct forecasting targets.

## Target D1 — Opening gap

Predict:

O / C₋₁ − 1

Outputs:

- Opening direction.
- Probability of gap-up.
- Probability of gap-down.
- Expected gap.
- Median gap.
- Opening-price distribution.
- Gap magnitude.
- Predictive intervals.

## Target D2 — Regular-session direction

Predict:

C / O − 1

Outputs:

- Probability of closing above the open.
- Probability of closing below the open.
- Expected open-to-close return.
- Intraday return distribution.

At a premarket decision, O is unknown and must be simulated or integrated over the joint predictive law rather than supplied as a realized input.

## Target D3 — Full daily direction

Predict:

C / C₋₁ − 1

Outputs:

- Probability of closing above the previous close.
- Probability of closing below the previous close.
- Expected daily return.
- Median daily return.
- Closing-price distribution.

## Target D4 — Remaining-session movement

At each eligible intraday decision timestamp, predict the return from the latest available index reference price to the eventual close.

The current reference price must respect source latency.

## Target D5 — High and low

Forecast the session's:

- High relative to the previous close.
- Low relative to the previous close.
- High relative to the open.
- Low relative to the open.
- Remaining-session high and low after an intraday decision.

## Target D6 — Daily volatility and range

Forecast:

- Absolute daily return.
- Squared daily return.
- Regular-session realized variance.
- Overnight variation.
- High-low range.
- Maximum drawdown.
- Maximum upward excursion.

Keep different volatility definitions separate.

## Target D7 — Barrier probabilities

Estimate probabilities of touching predetermined upside and downside thresholds.

Examples may include:

- ±0.25%.
- ±0.50%.
- ±0.75%.
- ±1.00%.
- Past-known ATR-normalized barriers.

Pre-register the actual thresholds.

Distinguish already touched barriers from genuinely future barrier events.

## Target D8 — Session behavior

Research the probability of:

- Directional trending sessions.
- Range-bound sessions.
- Reversal sessions.
- Opening-gap continuation.
- Opening-gap reversal.
- High-volatility sessions.
- Low-volatility sessions.

These classes must have exact mathematical definitions.

Future outcome-defined classes may be prediction labels but must never enter the forecast inputs.

---

# 5. FORECAST INFORMATION CLOCKS

Do not use one universal information timestamp.

Construct separate research populations for the following clocks where genuinely supported by the dataset:

### Previous-session post-close

- 17:00 IST.
- 18:15 IST.
- Later exchange-report availability where authenticated.

Predict the next full session.

### Premarket

- 07:00 IST.
- 08:30 IST.
- 08:45 IST.
- 08:55 IST.
- Native 09:10 IST where appropriate.

Predict opening gap, full daily direction, regular-session direction and daily risk.

### Intraday

- 09:25 IST.
- 10:05 IST.
- 10:20 IST.
- 11:30 IST.
- 12:30 IST.
- 14:00 IST.
- 15:00 IST.

Predict unknown remaining-session movements and final session outcomes.

Use source-specific completion and publication buffers.

Do not fabricate snapshots at unsupported clocks.

Do not treat a forecast issued at 09:10 as available at 08:55.

Do not use an exchange end-of-day report before its verified or conservatively assumed publication time.

Pay special attention to:

- Different global market timezones.
- US daylight-saving transitions.
- Indian and international holidays.
- GIFT session boundaries.
- Delayed exchange reports.
- Incomplete intraday bars.
- Vendor timestamps.
- Futures rolls.
- Option expiry transitions.
- Special trading sessions.

Every feature must have an exact source-availability timestamp and eligibility rule.

---

# 6. BUILD A COMPREHENSIVE DAILY FEATURE DATABASE

Use the entire authentic dataset.

Inventory available historical sources before assuming a feature can be constructed.

The following research groups are suggested, not exhaustive.

## GROUP A — Moving averages and technical trend

Investigate:

- SMA and EMA values.
- SMA and EMA slopes.
- Normalized moving-average slopes.
- Slope acceleration.
- Price distance from moving averages.
- Moving-average crossovers.
- Separation between short and long moving averages.
- Trend consistency across multiple lookbacks.

Potential periods:

- 5.
- 9.
- 10.
- 20.
- 21.
- 50.
- 100.
- 200.

Use only periods supported by valid post-January-2025 warm-up history.

Compare slope definitions:

- One-step percentage change.
- Multi-session change.
- Linear-regression slope.
- ATR-normalized slope.
- Volatility-adjusted slope.

Also investigate:

- MACD.
- RSI.
- Rate of change.
- ATR.
- Bollinger-band position and width.
- ADX.
- Donchian channels.
- Historical volatility.
- Momentum persistence.
- Price relative to recent highs and lows.

Do not assume conventional indicator settings are optimal.

Limit parameter families before evaluation and control selection across tested settings.

## GROUP B — Previous-session market structure

Investigate:

- Previous daily return.
- Previous session open-to-close return.
- Previous opening gap.
- Closing price location inside the daily range.
- Upper and lower wick lengths.
- Body-to-range ratio.
- Previous session volatility.
- Previous session high-low range.
- Last 15-, 30- and 60-minute movement.
- Closing acceleration.
- Closing trend strength.
- Consecutive bullish/bearish closes.
- Return patterns over the previous 2, 3, 5 and 7 sessions.
- Gap continuation and reversal.
- Breakout or failed-breakout structure.
- Distance from previous highs and lows.
- Volatility compression and expansion.

Construct mechanical support/resistance features using past-only information.

Potential approaches:

- Previous day high and low.
- Previous week high and low.
- Pivot levels.
- Rolling extrema.
- Swing highs and lows confirmed before the forecast.
- ATR-normalized distance from historical levels.

Do not use retrospectively identified swing points before their confirmation timestamps.

## GROUP C — GIFT NIFTY intelligence

This is one of the most important research groups.

Preserve the strongest historical GIFT opening-gap reference:

- Brier: 0.100841.
- Accuracy: 88.71%.
- Evaluation origins: 248.

Reconstruct its exact original target, timestamp and sample.

Investigate:

- Latest eligible GIFT movement.
- GIFT versus previous NIFTY close.
- GIFT versus its own previous matched closing anchor.
- Historical GIFT/NIFTY basis.
- Basis changes.
- Basis-normalized returns.
- Historical GIFT opening-gap forecast errors.
- Previous GIFT-to-NIFTY divergence.
- Current GIFT direction versus recent GIFT trend.
- Overnight GIFT volatility.
- Recent GIFT momentum.
- Global-market agreement with GIFT.
- Premarket GIFT trend and reversal.

### Specific user hypothesis: weighted last seven sessions

Test multiple predetermined seven-session weighting schemes.

Examples:

- Equal weights.
- Linearly increasing recency weights.
- Exponentially decaying weights.
- Volatility-normalized weights.
- Past-only reliability-based weights.

Investigate whether recent GIFT history improves forecasting of:

1. The next NIFTY opening gap.
2. Regular-session direction.
3. Full daily return.
4. Daily volatility.
5. Gap continuation or reversal.

Use basis-adjusted and normalized GIFT returns.

Do not blindly average raw GIFT price levels across different market levels or contract regimes.

Separate the current eligible GIFT observation from historical lagged observations.

The seven-session model must outperform the simpler latest-GIFT baseline to establish incremental value.

Preserve futures-roll and vendor-alias limitations.

## GROUP D — Domestic market indices

Investigate eligible historical and intraday information from:

- NIFTY 50.
- BANK NIFTY.
- SENSEX.
- FINNIFTY.
- NIFTY NEXT 50.
- NIFTY MIDCAP.
- NIFTY SMALLCAP.
- NIFTY IT.
- NIFTY AUTO.
- NIFTY METAL.
- NIFTY PHARMA.
- NIFTY FMCG.
- NIFTY ENERGY.
- Other authentic available indices.

Construct:

- Relative returns.
- Relative strength.
- Moving-average slope differences.
- Lead-lag relationships.
- Sector leadership.
- Banking-versus-technology rotation.
- Large-cap versus mid-cap leadership.
- Index divergence.
- Cross-index trend agreement.
- Relative volatility.
- Correlation changes.

Account for overlapping constituents.

SENSEX, NIFTY and BANK NIFTY must not be treated as independent information sources merely because they are different indices.

Investigate incremental information after removing their shared market component.

## GROUP E — Futures market intelligence

Use available authentic futures data.

Investigate:

- Open interest.
- Change in open interest.
- Percentage change in open interest.
- Traded contract volume.
- Volume relative to recent history.
- Futures premium or discount.
- Basis changes.
- Front-versus-next-contract differences.
- Roll activity.
- Expiry proximity.
- Price and OI interaction.
- Futures momentum.
- Unexpected changes in OI.

Test conventional price-OI classifications:

- Price up, OI up.
- Price down, OI up.
- Price up, OI down.
- Price down, OI down.

These are commonly described as long buildup, short buildup, short covering and long unwinding.

Treat those descriptions as heuristic classifications, not proven identification of trader intentions.

Every open contract has both a long and a short side.

Do not infer aggressive buying, aggressive selling, forced liquidation or participant identity from aggregate OI alone.

Correctly handle:

- Changing lot sizes.
- Contract expiry.
- Contract rolls.
- Volume units.
- OI units.
- Missing settlement observations.
- Publication delays.

## GROUP F — Options and strike-level F&O intelligence

Use all genuinely available historical option-chain and derivatives archive data.

Investigate:

### Open interest

- Total call OI.
- Total put OI.
- OI by strike.
- Change in OI by strike.
- OI concentration.
- OI distribution around ATM.
- Put/call OI ratios.
- Changes in put/call ratios.
- Near-ATM versus far-OTM OI.
- Strike-level OI migration.

### Contract trading activity

- Call and put traded volume.
- Strike-wise volume.
- Volume-to-OI ratio.
- Near-ATM contract activity.
- OTM contract activity.
- Relative activity across expiries.
- Abnormal volume concentration.

### Implied risk

- ATM implied volatility.
- Implied-volatility changes.
- Put-call skew.
- Term structure.
- Implied-versus-realized volatility disagreement.
- Implied expected movement.
- Risk-neutral tail probabilities where reconstructible.

### Strike structure

Research whether concentrated OI levels have incremental predictive information for:

- Daily direction.
- Future high and low.
- Barrier touches.
- Price proximity.
- Expiry-related behavior.

Investigate whether call and put OI concentrations actually behave as support or resistance in the historical sample.

Do not assume they do.

Compare against round-number effects, price-distance controls and randomized strike concentrations.

Normalize strike distance using:

- Percentage moneyness.
- Log moneyness.
- Implied-volatility-adjusted moneyness.
- Days to expiry.

Do not compare raw strike numbers across different NIFTY price levels.

### Critical data restrictions

Distinguish:

- Historical EOD derivatives archives.
- Genuine historical intraday option-chain snapshots.
- Current API snapshots.
- Reconstructed estimates.

Do not manufacture historical intraday chains, historical Greeks, order flow, bid/ask prices or dealer positioning.

Do not infer dealer gamma exposure without authentic position-side information or explicitly justified assumptions.

An option's traded volume is not a direct measure of net buying pressure.

Test only what the dataset can support.

## GROUP G — Global equity market intelligence

Investigate all authentic available global market series, including:

- S&P 500.
- Nasdaq.
- Dow Jones.
- Russell 2000.
- US technology indices.
- Nikkei.
- Hang Seng.
- Other Asian indices.
- DAX.
- FTSE.
- Other European indices.
- Global emerging-market indices.
- Relevant global futures.

Test:

- Latest eligible returns.
- Previous-session returns.
- Overnight movement.
- Multi-session momentum.
- Market breadth proxies.
- Global risk appetite.
- Cross-market agreement.
- US-versus-Asia divergence.
- Global volatility shocks.
- Correlation-weighted global signals.

Investigate whether global information adds value beyond GIFT NIFTY.

GIFT may already incorporate much of the overnight global information.

Measure incremental contribution rather than counting correlated information multiple times.

## GROUP H — Commodities and currencies

Investigate:

- Brent crude.
- WTI crude.
- Gold.
- Silver.
- Copper.
- USD/INR.
- Dollar index.
- Other available relevant currency pairs.

Potential features:

- Overnight changes.
- Previous-session changes.
- Multi-day momentum.
- Volatility.
- Standardized shocks.
- Cross-asset divergence.
- Oil/rupee interaction.
- Gold/equity interaction.
- Dollar/emerging-market interaction.

Previous cross-asset weekly and monthly results were weak.

Reinvestigate these relationships specifically for daily outcomes.

Use appropriate contract-roll and timestamp controls.

Do not interpret a statistical association as an isolated causal economic effect.

## GROUP I — Market breadth and constituent intelligence

Use available authentic point-in-time constituent and equity datasets.

Investigate:

- Advancing versus declining stocks.
- Percentage of stocks above their EMAs.
- Percentage of stocks making new highs or lows.
- Equal-weight versus capitalization-weighted performance.
- Index-weighted constituent momentum.
- Index-weighted constituent closing strength.
- Concentration of positive or negative contributions.
- Sector-level breadth.
- Large-stock versus small-stock divergence.
- Breadth thrust.
- Breadth deterioration.
- Dispersion of individual stock returns.

Use authentic dated constituent weights.

Do not use future constituent membership or future index weights.

Determine whether broad participation predicts daily continuation better than a movement driven by a few large constituents.

## GROUP J — Participant and institutional positioning

Investigate eligible:

- FII derivatives positioning.
- DII positioning.
- Pro positioning.
- Client positioning.
- Gross long and short positions.
- Net positioning.
- Position concentration.
- Position changes.
- Participant contract volume.

Separate exchange-wide figures from NIFTY-specific figures.

Do not fabricate cash-market institutional flows.

Do not relabel exchange-wide derivatives positions as NIFTY-only positions.

Investigate whether positioning adds incremental daily information after controlling for price, volatility and market conditions.

## GROUP K — Corporate and event intelligence

Use existing authentic announcement and economic event archives.

Investigate:

- Index-weighted corporate announcement reactions.
- Earnings-related information.
- Major constituent events.
- Scheduled RBI announcements.
- Federal Reserve decisions.
- Inflation releases.
- GDP announcements.
- Budget announcements.
- Expiry days.
- Holidays and long weekends.

Do not use realized announcement reactions before dissemination.

Do not fabricate historical consensus expectations.

Statistical surprise proxies must be identified as such.

---

# 7. CREATIVE RESEARCH APPROACHES

The agent is encouraged to develop additional mechanism-driven approaches.

Potential examples:

### Cross-market residual intelligence

Estimate the NIFTY movement explained by GIFT, global equities, currencies and domestic indices.

Investigate whether unexplained residuals have predictive value.

### Agreement and disagreement

Determine whether agreement among technical, derivatives, global and breadth signals improves daily probability forecasts.

Do not assume consensus necessarily improves accuracy.

### Overnight versus regular-session decomposition

Model separately:

- Previous close to open.
- Open to close.

Construct a coherent full-day law from these components.

### Closing behavior and next-session relationship

Investigate whether previous-session closing strength, weakness or failed breakouts provide incremental next-session information.

### Weighted historical patterns

Research recency-weighted combinations of previous returns, GIFT residuals, OI changes and cross-market behavior.

### Market-state-conditioned models

Investigate whether relationships differ across:

- High and low volatility.
- Trend and range conditions.
- Expiry and non-expiry.
- Large and small opening gaps.
- Global risk-on and risk-off conditions.

Define states using past-known information.

### Intraday surprise intelligence

Investigate deviations between the premarket forecast and the actual opening behavior.

Test whether those deviations predict unknown remaining-session outcomes.

### Cross-sectional leadership intelligence

Determine whether the behavior of banking, financial, technology and other large constituent groups leads or merely reflects NIFTY movement.

These are examples.

The agent may propose additional approaches if their novelty, mechanism and availability can be justified.

---

# 8. MODEL FAMILIES

Experiment with a diverse but controlled set of model families.

## Simple statistical models

- Historical probability.
- Empirical conditional distributions.
- Logistic regression.
- Ridge regression.
- Elastic Net.
- Robust regression.
- Quantile regression.
- Simple autoregressive models.

## Nonlinear models

- Generalized additive models.
- Shallow decision trees.
- Random forests.
- Gradient boosting.
- LightGBM.
- XGBoost or CatBoost where justified.

## Time-series models

- Distributed-lag models.
- AR and ARX.
- Regularized VAR.
- State-space models.
- Volatility-conditioned return models.
- Dynamic linear models.

## Probabilistic forecasting models

- Empirical residual distributions.
- Gaussian and Student distributions.
- Conditional quantile laws.
- Sign-and-magnitude models.
- Mixture distributions.
- Copula or scenario-based joint laws where feasible.

## Ensembles

- Equal-weight combinations.
- Fixed-weight combinations.
- Chronologically estimated constrained combinations.
- Feature-group-specific experts.

More complexity is not automatically better.

Large neural networks or sequence models must not be used without a defensible sample-size argument.

If tested, treat them as exploratory and compare against strong regularized controls.

---

# 9. FEATURE DISCOVERY AND ABLATION

This is a major V33 requirement.

Do not combine every available feature into one enormous model without understanding its contribution.

Conduct:

1. Individual feature-group research.
2. Simple baseline comparisons.
3. Cross-group combinations.
4. Incremental information tests.
5. Feature-group removal.
6. Redundancy analysis.
7. Correlation clustering.
8. Duplicate-feature invariance.
9. Feature stability across chronological cohorts.

Build a feature-contribution report.

For each factor group, answer:

- Does it improve opening prediction?
- Does it improve regular-session direction?
- Does it improve daily direction?
- Does it improve return magnitude?
- Does it improve daily volatility?
- Does it improve range and barrier predictions?
- At which clock is it useful?
- Does it remain useful after controlling for GIFT?
- Does it remain useful after controlling for simple price behavior?
- Is the result stable across time?

Use nested chronological feature selection.

Do not use the complete evaluation period to select features and then present the same period as an unbiased test.

Maintain a complete experiment registry.

---

# 10. PROTECTED DAILY BASELINES

Every model must compete against appropriate simple and strong benchmarks.

## Directional baselines

- Neutral 50% probability.
- Past-only historical positive-return frequency.
- Previous-session direction.
- Simple momentum.
- Simple reversal.
- Price-only regularized models.

## Opening-gap baselines

- Zero gap.
- Historical gap distribution.
- Latest eligible GIFT.
- Basis-adjusted GIFT.
- Exact V16/V17 protected GIFT reference.

## Regular-session baselines

- Neutral direction.
- Historical open-to-close distribution.
- Simple gap-conditioned behavior.
- Past-only conditional return distributions.

## Daily risk baselines

- Historical realized volatility.
- ATR-based range model.
- GARCH.
- Gaussian EGARCH.
- Student EGARCH.
- HAR where eligible.
- GIFT-informed volatility state.
- Raw options-implied volatility where eligible.

Reconstruct exact previous daily risk references rather than comparing incompatible scoring populations.

V27 reported favorable next-session GIFT-informed volatility results. Audit and retain those exact target and scoring definitions.

Use the strongest eligible benchmark at the same forecast clock and on matched dates.

---

# 11. SEPARATE KNOWN MOVEMENTS FROM FUTURE PREDICTION

This is non-negotiable.

Our previous research demonstrated that apparent improvement can come from observing part of an outcome.

For example:

- Knowing today's opening gap improves knowledge of today's cumulative close-to-close return.
- Knowing today's observed high and low improves estimates of the full-day range.
- Knowing most of today's return improves estimates of daily realized variation.

These improvements are legitimate nowcasting but do not prove predictive intelligence about the remaining session.

Every intraday experiment must report separately:

1. Full-session outcome forecasts incorporating the observed prefix.
2. Unknown remaining-session forecasts.
3. Future-only return and risk forecasts.

Include an exact observed-prefix baseline.

Determine whether improvements originate from newly predicted movements or already observed movements.

---

# 12. COHERENT DAILY MARKET DISTRIBUTIONS

The desired forecasting system should eventually produce a complete probability law.

Construct coherent joint scenarios for:

- Opening price.
- Closing price.
- Session high.
- Session low.
- Overnight gap.
- Regular-session return.
- Daily realized volatility.
- Range.
- Drawdown.
- Barrier touches.

Preserve:

- Valid OHLC candle geometry.
- Nonnegative variance.
- Consistent return compounding.
- Coherent probabilities.
- Source-clock constraints.
- Scenario-level dependence.

The daily arithmetic return must satisfy:

1 + daily return = (1 + opening-gap return) × (1 + regular-session return).

Do not add arithmetic returns without accounting for compounding.

At premarket clocks, jointly model the unknown opening and regular-session outcomes.

At intraday clocks, incorporate only the eligible observed prefix.

Do not construct contradictory high, low and closing distributions independently and present them as one coherent market forecast.

Intrabar first-passage ordering remains unknown unless authentic finer data establish it.

---

# 13. DAILY FORECAST OUTPUT FORMAT

Create a research forecast schema capable of representing the following:

## Forecast metadata

- Forecast date.
- Issue timestamp.
- Information cutoff.
- Forecast target.
- Model ID.
- Reference price.
- Data freshness.
- Missing inputs.

## Opening forecast

- Expected opening gap.
- Median opening price.
- Probability of opening higher.
- Probability of opening lower.
- Predictive intervals.

## Direction forecast

- Probability of closing above the previous close.
- Probability of closing above the opening price.
- Probability of positive remaining-session return, where applicable.

## Price forecast

- Expected close.
- Median close.
- Closing-price quantiles.
- High-price quantiles.
- Low-price quantiles.

## Risk forecast

- Expected daily volatility.
- Expected trading range.
- Predictive risk intervals.
- Upside and downside barrier probabilities.
- Drawdown distribution.
- Volatility-expansion probability.

## Session behavior

- Trend-session probability.
- Range-session probability.
- Reversal probability.

Only provide behavior probabilities if models and definitions support them.

## Research explanation

- Most influential feature groups.
- Agreement and disagreement diagnostics.
- Source availability.
- Historical model performance.
- Calibration limitations.
- Uncertainty.

Do not present feature importance as a causal explanation.

Produce example schemas and historical replay examples.

Do not issue new operational forecasts.

---

# 14. EVALUATION METRICS

Evaluate direction, magnitude, distribution and risk separately.

## Direction

- Brier score.
- Brier skill score.
- Log loss.
- Accuracy.
- Balanced accuracy.
- Calibration curves.
- Calibration intercept and slope.
- ROC-AUC as a secondary discrimination diagnostic.

## Return magnitude

- MAE.
- RMSE.
- Median absolute error.
- Mean forecast error.
- Rank correlation.

## Probability distributions

- CRPS.
- Quantile loss.
- Interval score.
- Predictive coverage.
- Predictive width.
- Randomized PIT where appropriate.

## Risk

- Volatility MAE.
- RV CRPS.
- QLIKE.
- Range CRPS.
- Drawdown CRPS.
- Expansion/contraction Brier.

## Path and barrier predictions

- Upper-touch Brier.
- Lower-touch Brier.
- Joint path validity.
- Survival-conditioned barrier scores.

Score all outcomes against exact appropriate baselines.

Do not compare accuracy across different class balances without context.

Do not treat a high directional accuracy as proof of profitable trading.

---

# 15. VALIDATION DESIGN

Daily forecasting provides more non-overlapping windows, but the sample remains limited and research-exposed.

Required:

- Walk-forward evaluation.
- Chronological training.
- Matured-label fitting.
- Nested chronological hyperparameter selection.
- Past-only feature normalization.
- Purging and embargo where required.
- Exact matched-origin comparisons.
- Earlier/later cohorts.
- Monthly performance breakdowns.
- Training-period sensitivity.
- Feature ablation.
- Source-availability checks.
- Future-information poisoning.
- Duplicate-feature invariance.
- Independent score verification.

Use dependence-preserving block uncertainty.

Consider predetermined block lengths such as:

- 5 sessions.
- 10 sessions.
- 21 sessions.
- 42 sessions.

Use appropriate blocks for daily targets rather than assuming every daily observation is independent.

Preserve exact-parent fallback when insufficient matured training observations exist.

Report effective sample-size diagnostics.

A successful historical replay is not a prospective test.

---

# 16. RESEARCH BREADTH AND SELECTION CONTROL

V33 should be considerably broader than V31 and V32.

However, broad research must be organized.

### Stage 1 — Data and prior-research audit

Verify feature sources, previous daily experiments, targets, clocks and available populations.

### Stage 2 — Feature-family screening

Explore individual feature groups and simple combinations using chronological development comparisons.

### Stage 3 — Mechanism discovery

Investigate promising interactions and mechanisms without unrestricted brute force.

### Stage 4 — Controlled candidate research

Register a bounded primary family of candidates and exact comparisons before confirmatory scoring.

### Stage 5 — Falsification

Test:

- Delayed features.
- Randomized feature timing.
- Randomized feature groups.
- Simple historical controls.
- Correlated-feature controls.
- Missing-data sensitivity.
- Chronological cohort stability.

### Stage 6 — Full reselection controls

Repeat the actual candidate-selection procedure in dependence-preserving null worlds.

Use at least 99 applicable null worlds where computationally feasible.

Distinguish conditional controls from full upstream refitting.

Do not present selected results as independent discoveries merely because a new version number has been assigned.

All historical observations have already been exposed to varying amounts of previous research.

---

# 17. SPECIFIC USER-SUGGESTED HYPOTHESES

Explicitly investigate the following.

### H1 — Moving-average slope

Do EMA/SMA slopes improve daily direction after controlling for recent returns?

### H2 — Seven-session weighted GIFT

Does a weighted history of GIFT movements improve prediction beyond the latest GIFT signal?

### H3 — Domestic index leadership

Does BANK NIFTY, SENSEX or sector-relative behavior lead NIFTY after controlling for common market movement?

### H4 — Previous closing behavior

Does previous-session closing strength, weakness or last-hour movement predict the next session?

### H5 — Futures OI and volume

Do price-OI relationships and contract activity improve daily direction or movement magnitude?

### H6 — Strike-level options intelligence

Does the distribution of OI and volume across strikes improve direction, range or barrier forecasting beyond price-distance and implied-volatility baselines?

### H7 — Global overnight information

Do international equity markets improve daily forecasting beyond the information already incorporated into GIFT?

### H8 — Commodities and currency

Do crude oil, gold, USD/INR and other cross-asset movements add useful daily information?

### H9 — Market breadth

Does broad constituent participation improve daily forecast quality?

### H10 — Multi-factor intelligence

Does combining genuinely complementary information groups improve predictions beyond the strongest individual group?

These are required research questions, not permission to optimize endlessly.

Map them into a pre-registered primary hypothesis family with a documented selection budget.

Additional hypotheses are welcome if scientifically justified and clearly classified.

---

# 18. PRESERVE WEEKLY AND MONTHLY RESEARCH

Do not discard the existing forecasting system.

Retain separate protected references for:

### Weekly

- Directional forecasting.
- Return distributions.
- Raw-IV volatility forecasting.
- Existing range and barrier forecasts.

### Monthly

- Directional forecasting.
- Return distributions.
- Gaussian EGARCH.
- Ordinarily refreshed Gaussian future-risk forecasts.

Preserve V32's conclusion that the tested calibration corrections did not qualify as superior replacements.

Use daily research as the main V33 objective.

Daily forecast improvements may be tested for incremental value at weekly and monthly horizons only as secondary, explicitly defined experiments.

Do not assume that improved daily forecasting automatically creates improved weekly or monthly forecasting.

Do not automatically compound daily forecasts into longer-horizon laws without modeling dependence.

---

# 19. ACCEPTANCE CRITERIA

Before primary evaluation, define practical improvement thresholds.

Use existing thresholds where the scoring functionals remain comparable.

Define appropriate daily-specific thresholds from development-period information when required.

A candidate should require:

- Improvement over strong eligible baselines.
- Meaningful practical improvement.
- Positive later-cohort performance.
- Reasonable consistency across time.
- Dependence-aware uncertainty support.
- Calibration preservation.
- Falsification robustness.
- Reselection-aware controls.
- Numerical stability.
- No information leakage.
- Reproducibility.

Do not force every research finding to become a model promotion.

Classify findings into:

1. Strong retrospective evidence.
2. Promising retrospective evidence.
3. Small uncertain improvement.
4. Failed hypothesis.
5. Unresolved data limitation.

Even the strongest retrospective classification does not establish independent prospective validation.

---

# 20. REQUIRED RESEARCH ARTIFACTS

Create a comprehensive V33 archive.

Deliver:

1. Executive summary.
2. Complete prior-research novelty inventory.
3. Daily source and feature database.
4. Data availability and timestamp report.
5. Moving-average and technical indicator report.
6. Seven-session GIFT weighting report.
7. Previous-session behavior report.
8. Domestic index leadership report.
9. Futures OI and contract-volume report.
10. Strike-level options intelligence report.
11. Global market report.
12. Commodities and currency report.
13. Market breadth and constituent report.
14. Participant positioning report.
15. Corporate and event intelligence report.
16. Multi-factor model comparison.
17. Opening-gap forecast report.
18. Regular-session direction forecast report.
19. Full daily direction forecast report.
20. Return magnitude and distribution report.
21. Remaining-session forecast report.
22. Daily volatility and range report.
23. High/low and barrier probability report.
24. Feature-group ablation report.
25. Forecast-clock comparison.
26. Conditional market-state analysis.
27. Coherent daily scenario report.
28. Complete model leaderboard.
29. Null-world and falsification report.
30. Candidate specifications, if supported.
31. Historical forecast examples and output schema.
32. Reproducibility manifest.

Save:

- Code.
- Data lineage.
- Source hashes.
- Feature definitions.
- Model configurations.
- Fitted states.
- Forecast distributions.
- Scenario laws.
- Evaluation results.
- Uncertainty intervals.
- Failed experiments.

Preserve every predecessor artifact.

---

# 21. FINAL RESEARCH QUESTIONS

At the end of V33, answer explicitly:

1. How accurately can we forecast NIFTY's daily direction?
2. How accurately can we forecast the opening gap?
3. Can we predict what happens after the market opens?
4. Which forecast clock contains the most useful information?
5. Do EMA and MA slopes provide genuine incremental information?
6. Does weighted seven-session GIFT outperform the latest-GIFT baseline?
7. Which domestic indices provide useful leading information?
8. Does previous-session closing behavior matter?
9. Do futures OI and contract-volume changes predict daily movements?
10. Do strike-level options OI and volume concentrations provide useful information?
11. Does global market information add value beyond GIFT?
12. Do crude oil, gold and currencies improve daily forecasts?
13. Does market breadth improve prediction?
14. Which feature groups are redundant?
15. Which feature combinations are genuinely complementary?
16. Can we forecast the day's high, low, close and range?
17. Can we generate calibrated daily probability distributions?
18. Can we predict unknown remaining-session movements?
19. Which model is strongest for each daily forecasting objective?
20. Which findings survive strong baselines and falsification?
21. Which findings remain uncertain?
22. Do any candidates qualify for separate prospective verification?
23. What should the consolidated daily, weekly and monthly forecasting architecture look like?

The objective is not to force a single bullish or bearish signal.

**Build a comprehensive understanding of NIFTY's daily market behavior using all available authentic information, creative research, rigorous chronological testing and coherent probabilistic forecasting.**

Be ambitious in discovery, skeptical in evaluation and completely honest in reporting.

END OF V33 MASTER RESEARCH PROMPT