# NIFTY V34 — DAILY DIRECTION DECOMPOSITION, OPENING INTELLIGENCE & MULTI-HORIZON INTRADAY PREDICTABILITY

## 1. MISSION

Continue our comprehensive NIFTY forecasting research, with primary emphasis on genuine daily and intraday predictive intelligence.

V33 established the following historical references:

- 08:55 opening direction: 90.32% accuracy.
- 08:55 full daily direction: 73.73% accuracy.
- 08:55 full daily direction Brier: 0.188501.
- Regular-session price baseline: 52.53% accuracy.
- Regular-session baseline Brier: 0.249407.
- Daily regular-session HAR variance QLIKE: 0.178833.
- Zero of 72 new primary candidate cells qualified.

The central question for V34 is:

**Can we predict what NIFTY will do after the opening gap, rather than simply predict where the market will open?**

Additionally, determine whether useful predictive information exists over shorter intraday horizons that disappears when forecasting the entire trading session.

Continue creative research using the entire authentic available dataset.

Do not restrict the investigation to conventional technical indicators.

---

## 2. HISTORICAL SCOPE AND SAFETY

Use exclusively 2025–2026 market observations.

Frozen primary research:

- January 1, 2025 through November 17, 2026.
- All eligible daily and intraday observations.
- Existing protected weekly and monthly populations.

Preserve separately classified post-freeze observations.

Do not use pre-2025 observations, training states, warm-up data or labels.

Do not extend forecast targets into 2027 without explicit authorization.

All historical results remain research-exposed.

No trades, orders, capital deployment, production promotions, operational forecast issuance or scheduler modifications.

---

## 3. REVIEW PREVIOUS RESEARCH

Read the complete V33 archive:

`C:/Users/dipanshu.namdev/Desktop/my_space/trading-desk/artifacts/nifty_forecast_v33/2026-11-30/run-001/README.md`

Review the relevant V1–V32 artifacts.

Pay particular attention to:

- V15 opening-gap research.
- V16 GIFT intelligence.
- V17 opening surprise and intraday continuation.
- V18 corporate announcements.
- V19 participant positioning.
- V23 directional models.
- V27 high-frequency volatility.
- V29 information clocks.
- V30 future-only targets.
- V33 comprehensive daily forecasting.

Create a novelty matrix identifying previously tested intraday targets, clocks, feature groups and models.

Do not announce an identical previous experiment as a new discovery.

---

## 4. TRACK A — DECOMPOSE THE 73.73% DAILY ACCURACY

This is a mandatory foundational investigation.

Exactly reconstruct V33's daily price/GIFT control.

Use the original 217 confirmation dates and matched eligible comparison populations.

Determine how much daily directional predictability is attributable to:

1. Expected opening-gap direction.
2. Expected opening-gap magnitude.
3. Expected regular-session movement.
4. Dependence between gap and regular-session movement.
5. Other price information.

Construct comparable models:

### A0 — Neutral direction

Probability of positive daily return = 50%.

### A1 — Historical daily probability

Past-only empirical probability.

### A2 — GIFT sign only

Use the eligible GIFT direction.

### A3 — Predicted gap plus zero regular-session median

Use the predicted gap with an appropriately specified neutral regular-session distribution.

### A4 — Predicted gap plus historical regular-session distribution

Combine the GIFT opening distribution with a past-only empirical regular-session distribution.

### A5 — Predicted gap plus gap-conditioned session distribution

Estimate regular-session outcomes conditional on opening-gap characteristics.

### A6 — V33 price/GIFT control

Exact protected model.

### A7 — Joint conditional model

One coherent model for gap and regular-session outcomes using eligible information.

Compare:

- Accuracy.
- Brier.
- Log loss.
- CRPS.
- Calibration.
- Expected-return error.
- Closing-price error.

Use common dates and common forecast clocks.

Do not credit the model for an actual opening price that was unavailable at the decision.

Determine whether V33's 73.73% accuracy materially exceeds what a strong gap-only model can achieve.

---

## 5. TRACK B — OPENING SURPRISE INTELLIGENCE

Define opening surprise as the difference between the realized opening gap and the opening-gap forecast available before the session.

Examples:

- Expected gap: +0.50%.
- Actual gap: +0.80%.
- Opening surprise: +0.30 percentage points.

Investigate whether opening surprises are followed by:

- Continuation.
- Reversal.
- Volatility expansion.
- Volatility contraction.
- No predictable movement.

Normalize surprises using past-only forecast errors and expected volatility.

Investigate:

- Positive and negative opening surprises.
- Large and small surprises.
- GIFT agreement and disagreement.
- Global-market agreement and disagreement.
- Domestic breadth confirmation, where authentic.
- Previous closing strength.
- Recent market trend.
- Expiry proximity.
- Prior volatility state.

Compare against the actual gap alone.

Do not assume that an opening surprise creates a reversal or continuation signal.

Only use realized opening information at post-opening clocks.

Reconstruct V17 and V33 opening-surprise studies before adding genuinely new conditional mechanisms.

---

## 6. TRACK C — MULTI-HORIZON INTRADAY DIRECTION

Instead of only predicting the closing price, research multiple forward horizons.

At each supported intraday clock, predict the unknown return over:

- Next 5 minutes.
- Next 15 minutes.
- Next 30 minutes.
- Next 60 minutes.
- Next 90 minutes.
- Next 120 minutes.
- Remaining trading session.

Use available clocks such as:

- 09:25.
- 09:40.
- 10:05.
- 10:20.
- 11:00.
- 11:30.
- 12:30.
- 13:30.
- 14:00.
- 14:30.
- 15:00.

Additional clocks may be used if authentic data supports them.

Use buffered reference prices and complete future target intervals.

Do not extend a regular-session target beyond the market close.

Distinguish:

- Next completed-bar return.
- Buffered-mark return.
- Fixed-clock future return.
- Remaining-session return.

Do not count numerous overlapping intraday observations as independent experiments.

Aggregate and cluster evaluation by trading date.

Investigate whether predictable information exists at 15–60-minute horizons but disappears over the entire session.

---

## 7. TRACK D — MULTI-TIMEFRAME TECHNICAL INTELLIGENCE

Reinvestigate technical features using appropriate intraday timeframes.

Potential timeframes:

- 1-minute.
- 5-minute.
- 15-minute.
- 30-minute.
- 60-minute.
- Daily.

Use only completed candles at the forecast cutoff.

Research:

- EMA and SMA slopes.
- Slope acceleration.
- Price distance from moving averages.
- Trend agreement across timeframes.
- MACD.
- RSI.
- ADX.
- ATR.
- Volatility compression.
- Range breakout.
- Failed breakout.
- Momentum exhaustion.
- Pullback depth.
- Candle structure.

Investigate interactions rather than merely isolated indicator values.

Examples:

- Daily uptrend with a 15-minute pullback.
- Positive EMA slope with weakening short-term momentum.
- Strong opening trend with declining realized variation.
- Breakout followed by immediate rejection.
- Multiple timeframe trend agreement.

Use precise mathematical definitions.

Do not use unconfirmed swing highs or lows.

Compare indicators against the raw return and price-history inputs from which they are derived.

Determine whether the indicators genuinely provide useful representations or merely duplicate existing information.

---

## 8. TRACK E — SUPPORT, RESISTANCE AND PRICE STRUCTURE

Construct past-only support and resistance features from:

- Previous-day high and low.
- Previous-week high and low.
- Previous close.
- Opening price.
- Opening 15-minute range.
- Opening 30-minute range.
- Confirmed swing highs and lows.
- Rolling price extrema.
- Mechanically defined pivot levels.
- ATR-normalized price distances.

Research:

- Breakout continuation.
- Failed breakout reversal.
- Retest behavior.
- Opening-range breakout.
- Rejection from historical levels.
- Compression near a level.
- Time spent near a level.

Every event must have an exact definition and timestamp.

Do not evaluate breakouts only after visually observing successful examples.

Compare against:

- Price-distance baselines.
- Randomized historical levels.
- Round-number levels.
- Volatility-adjusted barriers.

Determine whether support and resistance adds predictive information beyond proximity and volatility.

---

## 9. TRACK F — DOMESTIC MARKET LEADERSHIP

Use all authentic domestic index and constituent information.

Investigate:

- BANK NIFTY.
- FINNIFTY.
- NIFTY IT.
- NIFTY AUTO.
- NIFTY METAL.
- NIFTY NEXT 50.
- Midcap and smallcap indices.
- Major NIFTY constituents.
- SENSEX, only if authentic eligible data can be recovered.

Do not manufacture SENSEX coverage.

Investigate leadership over short intraday horizons.

For example:

- Does BANK NIFTY movement precede NIFTY movement by 5, 15 or 30 minutes?
- Does IT strength offset weakness in financials?
- Does broad constituent participation predict continuation?
- Does concentrated movement tend to reverse?
- Do sector divergences predict subsequent convergence?

Remove shared contemporaneous NIFTY exposure using past-only estimation.

Distinguish genuine leading information from overlapping constituents and simultaneous market reactions.

Use delayed-feature and randomized-lead controls.

---

## 10. TRACK G — IMPROVED F&O INTELLIGENCE

Build on V33's corrected next-live-expiry construction.

Never use expired OI as though it belongs to a current live contract.

Use authentic available:

- Futures OI.
- OI changes.
- Contract volumes.
- Futures basis.
- Strike-level call and put OI.
- Strike-level volume.
- PCR.
- IV.
- Skew.
- Moneyness.
- Expiry proximity.

Research:

### OI concentration

- Distance from the nearest major call OI concentration.
- Distance from the nearest major put OI concentration.
- Concentration relative to expected movement.
- Changes in concentration between eligible snapshots.

### Contract activity

- Abnormal near-ATM volume.
- Call/put relative activity.
- Volume-to-OI ratio.
- Strike-wise activity concentration.

### Derivatives and price interaction

- Price approaching major OI concentrations.
- Breakout through a previously identified OI level.
- Divergence between price and futures OI.
- Basis expansion and contraction.

Distinguish prior EOD information from genuinely available intraday information.

Do not invent historical intraday option-chain snapshots.

If authentic historical intraday F&O coverage is insufficient, classify the corresponding hypothesis as blocked.

Do not infer dealer positions or net buying pressure from OI and volume alone.

---

## 11. TRACK H — SEVEN-DAY MARKET MEMORY

Continue the user's weighted-history hypothesis.

Investigate whether the preceding seven sessions contain useful information about:

- Opening-gap forecast errors.
- GIFT/NIFTY basis.
- Regular-session returns.
- Closing strength.
- Realized volatility.
- Upside/downside variation.
- Futures positioning.
- Global market returns.

Compare predetermined weighting methods:

- Equal weighting.
- Linear recency weighting.
- Exponential decay.
- Volatility normalization.
- Past-only forecast reliability.

Avoid averaging raw price levels.

Use normalized returns, residuals and risk measures.

Investigate whether different memory structures work better for direction and volatility.

Compare against simple one-session, five-session and 21-session controls.

Preserve the V33 finding that weighted GIFT improved a weaker risk baseline but failed against HAR.

---

## 12. TRACK I — GLOBAL AND COMMODITY INFORMATION

Investigate whether global information becomes more valuable under particular premarket or intraday conditions.

Use eligible:

- US equity markets.
- Asian markets.
- European markets.
- Global futures.
- Crude oil.
- Gold.
- Silver.
- Copper.
- USD/INR.
- Dollar index.

Test:

- GIFT/global disagreement.
- Overnight market shocks.
- Crude/rupee interaction.
- Gold/equity divergence.
- Asian market developments during Indian trading hours.
- European opening information where genuinely available.
- Cross-market correlation changes.

Measure incremental information beyond GIFT and contemporaneous domestic price.

Do not repeat the entire V33 global-factor search.

Focus on timing, residual information and short-horizon interactions.

---

## 13. TRACK J — DAILY AND INTRADAY RISK INTELLIGENCE

Preserve the strongest existing daily risk models.

Primary references:

- HAR regular-session variance QLIKE: 0.178833.
- V33 selected tree QLIKE: 0.190995.
- V27 GIFT-informed total-quadratic-variation QLIKE: 0.265910 on its distinct target and population.

Do not compare these incompatible risk targets directly.

Investigate:

- Next 15-minute volatility.
- Next 30-minute volatility.
- Next 60-minute volatility.
- Next 120-minute volatility.
- Remaining-session volatility.
- Remaining-session range.
- Future high and low.
- Future drawdown.
- Future barrier-touch probabilities.

Test whether conditional intraday risk can improve on:

- HAR.
- Historical time-of-day risk profiles.
- ATR.
- GIFT-informed risk.
- Eligible IV.
- Simple realized-volatility controls.

Distinguish already observed range and variance from genuinely future movement.

Use survival-conditioned barrier evaluations.

---

## 14. TRACK K — CAN WE PREDICT MOVEMENT WITHOUT DIRECTION?

Investigate whether the market can be forecast more reliably in terms of movement magnitude than sign.

Potential outputs:

- Probability of a move exceeding 0.25%.
- Probability of a move exceeding 0.50%.
- Probability of a move exceeding 0.75%.
- Probability of volatility expansion.
- Probability of a narrow range.
- Expected absolute return.
- Expected future range.

Research whether these probabilities can be estimated independently of bullish or bearish direction.

Preserve coherent joint distributions where claiming a complete market law.

Do not interpret magnitude prediction as evidence of profitable option buying.

Option premiums, implied volatility, theta, execution costs and spreads are separate considerations.

---

## 15. TRACK L — DAILY MARKET BEHAVIOR CLASSIFICATION

Investigate whether observable early-session information can predict the remaining session's behavior.

Potential outcome classes:

- Trending.
- Range-bound.
- Reversal.
- Volatility expansion.
- Volatility contraction.
- Opening-range continuation.
- Opening-range failure.

Use precise mathematical definitions.

Do not force overlapping event labels into mutually exclusive probabilities.

Compare against:

- Unconditional class frequencies.
- Gap-conditioned class frequencies.
- Volatility-conditioned frequencies.
- Simple early-session controls.

Evaluate proper probability scores and calibration.

Do not use future-defined market regimes as current input features.

---

## 16. MODELING APPROACH

Use a controlled variety of models:

- Historical conditional distributions.
- Logistic regression.
- Ridge and Elastic Net.
- Distributed-lag regression.
- Robust regression.
- Generalized additive models.
- Regularized quantile regression.
- Shallow trees.
- Random forest.
- LightGBM.
- Other justified low-complexity approaches.

Allow creative feature interactions.

Use nested chronological selection and strong regularization.

Do not assume that thousands of minute bars justify a large neural network.

The number of distinct trading dates remains limited.

Compare complex models against strong simple baselines.

---

## 17. PROTECTED FORECASTING REFERENCES

Preserve the following historical models and exact specifications:

### Daily

- V16/V17 GIFT opening forecasts.
- V33 price/GIFT full-day direction model.
- V33 regular-session direction reference.
- V33 HAR risk reference.
- V27 GIFT-informed total-risk reference.

### Weekly

- V23/V26 directional models.
- V25 return distribution.
- Raw-IV risk reference.

### Monthly

- V23/V26 directional models.
- V26 return distribution.
- Gaussian EGARCH.
- Ordinarily refreshed Gaussian future-risk reference.

Do not automatically replace protected models with selected historical winners.

Do not naively compound daily forecasts into weekly/monthly forecasts.

---

## 18. VALIDATION DESIGN

Use the maximum eligible historical daily and intraday population.

Preserve the V33 development/confirmation chronology:

- Development through December 31, 2025.
- Confirmation through November 17, 2026.

Recognize that both periods remain research-exposed.

Required:

- Walk-forward fitting.
- Matured labels.
- Nested chronological feature selection.
- Timestamp availability.
- Past-only normalization.
- Corrected inner-fold minimum label counts.
- Purging and embargo for overlapping targets.
- Date-clustered scoring.
- Matched-clock comparisons.
- Earlier/later cohorts.
- Monthly and quarterly breakdowns.
- Effective sample-size diagnostics.
- 5-, 10-, 21- and 42-session block uncertainty.
- Future-information poisoning.
- Duplicate-feature invariance.
- Exact score reconstruction.

Ensure that multiple intraday forecasts from the same session do not artificially inflate statistical significance.

---

## 19. SELECTION AND FALSIFICATION

Allow broad exploratory investigation across the research tracks.

Before confirmation scoring, register a bounded primary candidate family.

Suggested primary hypotheses:

- H1: Full daily direction contains predictive information beyond the gap.
- H2: Opening surprises improve unknown post-opening forecasts.
- H3: Short-horizon intraday direction is more predictable than full-session direction.
- H4: Multi-timeframe trend structure adds information beyond raw returns.
- H5: Domestic sector leadership provides incremental intraday information.
- H6: Corrected F&O structure improves future barrier or return forecasts.
- H7: Conditional daily risk forecasts outperform strong HAR/time-of-day baselines.
- H8: Multiple complementary information groups improve unknown-outcome forecasts.

Do not use these hypotheses as authorization for unlimited model selection.

Register practical thresholds before primary scoring.

Use dependence-preserving null worlds that repeat the actual screening and selection procedure.

Use at least 99 applicable null worlds where computationally feasible.

Use documented randomized block starting rotations where appropriate.

Preserve all failures.

---

## 20. ACCEPTANCE AND REPORTING

Separate findings into:

- Strong retrospective evidence.
- Promising retrospective evidence.
- Small uncertain improvement.
- Failed hypothesis.
- Data availability limitation.

Require practical improvement, positive later-cohort performance, appropriate block uncertainty, calibration preservation and strong-baseline success for qualified candidates.

Do not equate high accuracy with profitability.

Do not confuse full-day nowcasting with prediction of the unknown remainder.

All historical model findings remain research-exposed.

No independent prospective validation is implied.

---

## 21. REQUIRED ARTIFACTS

Create a comprehensive V34 archive containing:

1. Executive summary.
2. Prior-research novelty inventory.
3. Exact V33 daily baseline replay.
4. Daily-direction accuracy decomposition.
5. Gap-only versus full-day model comparison.
6. Opening-surprise research report.
7. Multi-horizon intraday direction report.
8. Multi-timeframe technical research.
9. Support/resistance and breakout report.
10. Domestic leadership report.
11. Corrected F&O intelligence report.
12. Seven-session memory report.
13. Global/commodity interaction report.
14. Daily and intraday risk report.
15. Movement-magnitude report.
16. Session-behavior classification report.
17. Feature-family contribution report.
18. Forecast-clock leaderboard.
19. Complete model comparison.
20. Statistical falsification report.
21. Candidate specifications where supported.
22. Consolidated daily/weekly/monthly reference inventory.
23. Reproducibility manifest.

Preserve all underlying data, code, configurations, forecasts, fitted states, scores, uncertainty estimates and failed experiments.

---

## 22. FINAL QUESTIONS

Answer explicitly:

1. How much of V33's 73.73% daily accuracy comes from GIFT opening-gap intelligence?
2. Does the full-day model outperform a strong gap-only model?
3. Can we predict what happens after the market opens?
4. Which intraday forecasting horizon is most predictable?
5. Is there useful predictive information over 15–60-minute periods?
6. Do opening surprises predict continuation or reversal?
7. Do multi-timeframe EMA/MA slopes help?
8. Do support/resistance and price structure add information?
9. Do BANK NIFTY or other sectors genuinely lead NIFTY?
10. Does corrected F&O information improve daily or intraday forecasts?
11. Does seven-day weighted market memory help?
12. Can global and commodity information add value under specific conditions?
13. Can we improve daily and intraday volatility prediction beyond HAR?
14. Can we forecast movement magnitude without predicting direction?
15. Can we predict remaining-session behavior?
16. Which results survive strong controls and dependence-aware validation?
17. What is the strongest research model for each forecasting objective?
18. What new findings should be consolidated into the existing knowledge base?

**Be creative in discovering mechanisms, rigorous in testing them, and honest about the difference between knowing the opening gap and predicting the future market.**

END OF V34 MASTER PROMPT