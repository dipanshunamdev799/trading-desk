# NIFTY V24 — CONDITIONAL PROBABILITY INTELLIGENCE, ASYMMETRIC RETURN DISTRIBUTIONS & FORECAST CALIBRATION

## MISSION

You are an autonomous quantitative research scientist with access to our complete trading research infrastructure, Upstox API, NSE archives, Indian equities, international markets, derivatives, corporate disclosures, participant positioning, historical candles, databases and Python execution capabilities.

We have completed V1 through V23 of our NIFTY forecasting research.

We have investigated an extensive universe of predictive information, including technical indicators, market internals, corporate information, participant positioning, international markets, constituent-level forecasting, volatility dynamics and historical market paths.

V23 produced a significant new retrospective discovery.

Replacing the V21 monthly positioning distribution's shape with domestic historical returns, while preserving its log-return median and interdecile dispersion, improved monthly Brier from 0.223819 to 0.210496.

Reweighting the original V21 atoms to the corrected sign probability reproduced the same Brier and improved CRPS to 0.022751.

Approximately 57% of the Brier improvement was attributed to average probability correction and 43% to date-specific changes.

This raises a fundamentally different research question:

**Can we substantially improve NIFTY directional forecasting by learning better conditional probability distributions, rather than continuously attempting to improve expected-return predictions?**

V24 must investigate this mechanism deeply.

Additionally, resolve the operational dependency blockers that prevented ten native directional configurations from issuing genuine forward forecasts at 09:10.

Continue actively experimenting using 2025–2026 observations.

Do not simply repeat V1–V23 with additional features and hyperparameters.

---

## PRIMARY OBJECTIVES

Retain our original forecasting objectives:

- NIFTY return over the next five trading sessions.
- NIFTY return over the next 21 trading sessions.
- Probability of a positive return.
- Expected return.
- Median return.
- Complete coherent predictive return distributions.

Additionally investigate:

- Conditional directional probabilities.
- Probability bias.
- Probability calibration versus resolution.
- Historical distribution asymmetry.
- Sign-and-magnitude decomposition.
- Threshold-specific forecasting.
- Conditional residual distributions.
- Robust return-distribution construction.
- Probability-estimation uncertainty.
- Coherent market-path calibration.

## RESTRICTIONS

- Use only 2025–2026 observations.
- Preserve the original November 17, 2026 frozen historical vintage.
- Acquire additional completed 2026 observations separately.
- No pre-2025 observations, warm-up histories or fitted model states.
- Preserve all V1–V23 artifacts and issued forecasts.
- No live trading, broker orders or capital deployment.
- All previously examined historical outcomes remain research-exposed.
- Do not manufacture independent validation claims.

---

# PHASE 1 — EXACT REPRODUCTION AND BENCHMARK CORRECTION

Read the complete V23 research index, all 18 reports, source code, archived predictive laws, configurations, case-level scores and verification artifacts.

## Weekly benchmarks

| Model | Brier | CRPS |
|---|---:|---:|
| V14 parent | 0.228529 | 0.010457 |
| V18 corporate correction | 0.223481 | 0.010318 |
| V20 direction leader | 0.221693 | 0.010274 |
| V21 asymmetry correction | 0.222129 | 0.010167 |
| V22 combined correction | 0.220133 | Recover exact matching score |
| V22 V20-parent domestic correction | 0.220368 | 0.010130 |
| V22 V21-parent domestic correction | 0.222142 | 0.010121 |
| V23 worst-environment residual | 0.218097 | Recover exact matching score |
| V23 location-only component | Recover exact matching score | 0.010090 |

## Monthly benchmarks

| Model | Brier | CRPS |
|---|---:|---:|
| V14 parent | 0.245042 | 0.024989 |
| V19 positioning correction | 0.228199 | 0.024010 |
| V20 smoothed positioning | 0.228602 | 0.023786 |
| V21 aggregate positioning | 0.223819 | 0.023184 |
| V22 foreign-tail mixture | 0.223431 | 0.023174 |
| V23 domestic shape | 0.210496 | 0.022911 |
| V23 sign-reweighted original atoms | 0.210496 | 0.022751 |

Recover the exact model identifiers and complete predictive laws for every benchmark.

Do not mix scores from separate models.

Reproduce the V23 monthly attribution:

- Original average up probability: 57.92%.
- Corrected average up probability: 54.91%.
- Realized positive rate: 43.78%.
- Average-probability contribution: 0.007592 Brier.
- Date-specific contribution: 0.005731 Brier.

Recover the exact decomposition formula.

Reproduce all relevant matched comparisons, including earlier and later cohorts, favorable-block removal and adjusted uncertainty.

Deliver `V24_REPRODUCTION_AND_BENCHMARK_AUDIT.md`.

---

# PHASE 2 — FORENSIC ANALYSIS OF DIRECTIONAL PROBABILITY

Determine why our historical monthly positioning laws assigned excessive average probability to positive returns.

## Research questions

- Was the predicted return location systematically too positive?
- Was the predicted median miscalibrated?
- Did distribution asymmetry inflate positive probability?
- Did the residual distribution change over time?
- Did the original model incorrectly represent negative-return magnitude?
- Did parameter uncertainty cause excessive directional confidence?
- Did the problem originate in training-sample composition?

## Required diagnostics

For every original forecast, extract:

- Mean log return.
- Median log return.
- Arithmetic expected return.
- Positive-return probability.
- Negative-return probability.
- Probability mass at zero.
- Predictive variance.
- Interdecile dispersion.
- Skewness.
- Lower and upper tail mass.
- Conditional positive-return magnitude.
- Conditional negative-return magnitude.

Investigate the relationship between these quantities and subsequent forecast errors.

Do not assume excessive average positive probability establishes a persistent bearish market bias.

Compare earlier and later historical cohorts.

Determine whether the V23 correction improves discrimination between individual dates or predominantly improves unconditional calibration.

Deliver `V24_DIRECTIONAL_PROBABILITY_FORENSICS.md`.

---

# PHASE 3 — STRONG CAUSAL BASE-RATE AND CALIBRATION CONTROLS

This is essential.

V23 attributed approximately 57% of its monthly Brier improvement to changing average positive probability.

Determine whether a much simpler probability correction could achieve similar results.

## Candidate controls

1. Constant neutral probability of 0.50.
2. Expanding historical positive frequency.
3. Rolling historical positive frequency.
4. Beta-binomial shrinkage toward 0.50.
5. Historical frequency with dependence-aware weighting.
6. Intercept-only logistic calibration.
7. Logistic calibration with a regularized slope.
8. Fixed shrinkage toward 0.50.
9. Fixed shrinkage toward a causally estimated historical positive frequency.
10. Bias correction learned from fully matured forecast errors.

For historical parent probability p, investigate:

p_adjusted = logistic(a + b × logit(p))

Use a = 0 and b = 1 as the unchanged-parent reference.

Estimate any calibration parameters only from earlier fully matured outcomes.

Register numerical handling for probabilities at zero and one.

## Critical control

The realized 43.78% positive rate from the complete evaluation sample is retrospective information.

It must not enter earlier historical forecasts.

A full-sample base-rate correction may be used only as a labeled hindsight diagnostic.

## Main question

Does the V23 domestic shape improve forecasts beyond a strong chronological intercept correction?

If it does not, prefer the simpler explanation.

Deliver `V24_CAUSAL_PROBABILITY_CALIBRATION.md`.

---

# PHASE 4 — INVESTIGATE DATE-SPECIFIC DIRECTIONAL INFORMATION

Approximately 43% of the V23 Brier improvement was associated with date-specific probability changes.

Investigate whether those changes represent useful conditional information.

## Candidate explanatory variables

- Parent probability.
- Parent median return.
- Parent expected return.
- Parent predictive dispersion.
- Parent asymmetry.
- Positioning changes.
- Position concentration.
- Financial-sector rotation.
- Official breadth.
- Corporate price reactions.
- Realized volatility.
- Implied volatility.

## Attribution experiments

Compare:

A. Unchanged parent.

B. Intercept-only calibration.

C. Intercept plus probability-slope calibration.

D. Date-specific V23 shape correction.

E. Strongly regularized conditional calibration.

F. Constant correction with the same average probability change.

G. Block-permuted date-specific corrections.

H. Delayed date-specific corrections.

I. Synthetic persistent random corrections.

Any control that uses the realized full-sample average correction must remain diagnostic-only.

For operational candidates, estimate the corresponding average using earlier matured forecasts.

## Evaluation

Separate:

- Calibration improvement.
- Resolution improvement.
- Ranking improvement.
- Forecast sharpness.
- Changes in confidence.
- Proper-score improvement.

Use Brier, log loss, discrimination metrics, calibration slope and reliability diagnostics.

Investigate finite-sample limitations of Brier reliability-resolution decomposition.

Deliver `V24_DATE_SPECIFIC_DIRECTIONAL_INFORMATION.md`.

---

# PHASE 5 — CONDITIONAL HISTORICAL RETURN SHAPES

V23 obtained its strongest monthly directional result by using historical Indian return shapes.

Investigate which aspects of those shapes matter.

## Candidate shape libraries

- Expanding domestic return history.
- Rolling domestic return history.
- Volatility-normalized returns.
- Standardized chronological forecast residuals.
- Median-centered empirical returns.
- Symmetric historical residuals.
- Separate positive and negative residual distributions.
- State-conditioned residual distributions.
- Regularized mixtures of conditional and unconditional shapes.

## Candidate conditioning variables

- Volatility state.
- Recent market direction.
- Financial-sector leadership.
- Participant positioning.
- Market breadth.
- Return dispersion.
- Corporate announcement activity.

Begin with one conditioning mechanism at a time.

Do not construct numerous sparsely populated multidimensional regimes.

## Distribution mapping

Investigate transformations preserving:

- Parent median.
- Parent mean.
- Parent interdecile dispersion.
- Parent variance.
- Selected combinations of these constraints.

Report which quantities are preserved and which change.

A model cannot generally replace distribution shape while preserving every possible moment and quantile.

## Required controls

Compare against:

- Original parent shape.
- Symmetric shape.
- Gaussian shape.
- Student-t shape.
- Unconditional domestic shape.
- Randomly selected eligible historical shapes.

Every empirical donor outcome must be fully matured before the historical forecast cutoff.

Deliver `V24_CONDITIONAL_RETURN_SHAPES.md`.

---

# PHASE 6 — SIGN-AND-MAGNITUDE FORECASTING

Investigate a different probabilistic construction.

Instead of estimating one return distribution directly, estimate:

1. Probability of a positive return.
2. Probability of a negative return.
3. Conditional positive-return magnitude.
4. Conditional negative-return magnitude.
5. Probability mass at zero, where relevant.

Construct a complete distribution from these components.

## Candidate probability models

- V23 domestic-shape probability.
- Intercept-calibrated parent.
- Regularized directional model.
- Historical probability.
- Positioning-informed monthly probability.
- Corporate-informed weekly probability.

## Conditional magnitude models

- Historical empirical magnitudes.
- Volatility-normalized magnitudes.
- IV-scaled weekly magnitudes.
- GJR-scaled monthly magnitudes.
- Separate upside and downside residual distributions.
- Strongly regularized conditional magnitude models.

## Required construction

For a continuous law with no mass at zero:

P(R > 0) = p.

Expected return = p × E[R | R > 0] + (1 − p) × E[R | R < 0].

Adapt the construction explicitly when a zero-return atom exists.

All derived quantities must come from the resulting complete law.

## Main research question

Can direction and magnitude be estimated using different mechanisms without damaging distribution calibration?

Compare against direct return distributions and V23 sign-mass reweighting.

Deliver `V24_SIGN_AND_MAGNITUDE_INTELLIGENCE.md`.

---

# PHASE 7 — DISTRIBUTION REWEIGHTING AND MINIMUM-DISTORTION CORRECTION

Investigate how to adjust a strong existing return distribution without unnecessarily destroying its other useful properties.

## Candidate methods

- Sign-mass reweighting.
- Exponential tilting.
- Minimum-relative-entropy reweighting.
- Location adjustments.
- Scale adjustments.
- Monotone probability transformations.
- Regularized quantile calibration.
- Mixtures of corrected and original laws.

## Sign-mass reference

Given original weighted positive atoms with total probability q, and a new desired positive probability p:

- Multiply positive-atom weights by p/q.
- Multiply negative-atom weights by (1−p)/(1−q).

This simple form assumes no zero mass and both signs have positive support.

Implement explicit handling for zero mass and degenerate distributions.

Do not manufacture support through division by zero.

If new atoms are introduced through a fallback distribution, document that mechanism separately.

## Measure the resulting changes in

- Up probability.
- Expected return.
- Median return.
- Variance.
- Interdecile dispersion.
- Tail probabilities.
- CRPS.
- Interval coverage.

A sign-reweighted law does not necessarily preserve the parent's median or dispersion.

## Minimum-distortion research

Determine whether a constrained reweighting method can preserve important parts of the original law while improving directional calibration.

Where desired constraints are incompatible, report the incompatibility rather than silently relaxing them.

Deliver `V24_MINIMUM_DISTORTION_DISTRIBUTION_CORRECTION.md`.

---

# PHASE 8 — THRESHOLD-SPECIFIC PROBABILITY FORECASTING

A forecast of positive versus negative return uses only one threshold: zero.

Investigate whether learning probabilities across multiple economically meaningful thresholds can produce a better complete return distribution.

## Weekly thresholds

Investigate returns exceeding:

- −3%.
- −2%.
- −1%.
- 0%.
- +1%.
- +2%.
- +3%.

## Monthly thresholds

Investigate returns exceeding:

- −10%.
- −5%.
- −3%.
- 0%.
- +3%.
- +5%.
- +10%.

Additionally test origin-volatility-scaled thresholds.

## Candidate approaches

- Ordered distribution regression.
- Regularized threshold classifiers.
- Shared-slope cumulative probability models.
- Monotone CDF calibration.
- Empirical probability transformations.
- Joint quantile estimation.

## Mathematical requirements

Probabilities must respect threshold ordering.

For thresholds a and b, where a is smaller than b:

P(R > a) must be at least P(R > b).

A collection of threshold probabilities does not uniquely determine a continuous predictive law.

Document the interpolation and tail assumptions used to construct a complete distribution.

Evaluate those assumptions separately.

Compare against the unmodified parent distribution.

Avoid fitting detailed rare-tail models when the number of distinct tail episodes is insufficient.

Deliver `V24_THRESHOLD_PROBABILITY_INTELLIGENCE.md`.

---

# PHASE 9 — CONDITIONAL ASYMMETRY AND UPSIDE/DOWNSIDE RISK

Investigate whether forecasting asymmetry is more achievable than forecasting return location.

## Candidate questions

- Is monthly downside magnitude more predictable than monthly direction?
- Do positive and negative returns exhibit different volatility relationships?
- Does participant positioning help estimate return asymmetry?
- Does corporate information improve weekly downside or upside magnitude?
- Does broad-market deterioration affect downside probability independently of expected return?

## Candidate representations

- Downside semivariance.
- Upside semivariance.
- Conditional positive-return magnitude.
- Conditional negative-return magnitude.
- Quantile asymmetry.
- Historical asymmetric residual distributions.
- Options-informed tail-shape proxies.

Risk-neutral option probabilities must not be treated as physical return probabilities without calibration and explicit evaluation.

Compare against symmetric distributions with the same location and dispersion.

Determine whether any gains reflect genuine asymmetric information or simply a more conservative probability estimate.

Deliver `V24_ASYMMETRIC_RETURN_AND_TAIL_INTELLIGENCE.md`.

---

# PHASE 10 — MODEL UNCERTAINTY AND PROBABILITY SHRINKAGE

V23 found median monthly probability uncertainty of approximately:

- 4.99 percentage points from coefficient refitting.
- 0.58 points from ensemble-weight uncertainty.
- 1.11 points under the tested input perturbations.
- 4.30 points from shortening the estimation history.

Investigate whether accounting for this uncertainty improves directional forecasts.

## Candidate mechanisms

- Parameter-averaged predictive laws.
- Bootstrap parameter mixtures.
- Strongly regularized calibration.
- Conservative shrinkage toward historical probabilities.
- Hierarchical probability shrinkage.
- Fixed uncertainty-dependent mixture rules.

Distinguish:

- Uncertainty about future market returns.
- Uncertainty about the estimated probability.
- Disagreement between model families.
- Numerical simulation uncertainty.

Do not simply average confidence-interval endpoints to create a probability forecast.

Integrate parameter uncertainty into a valid predictive distribution where feasible.

Compare against simple fixed shrinkage.

Avoid training elaborate uncertainty-dependent gates when the historical sample cannot support them.

Deliver `V24_PROBABILITY_ESTIMATION_UNCERTAINTY.md`.

---

# PHASE 11 — RESEARCH PROBABILITY CALIBRATION ACROSS HORIZONS

Investigate whether directional probability calibration changes as the forecast horizon increases.

## Horizons

- One session.
- Three sessions.
- Five sessions.
- Ten sessions.
- Fifteen sessions.
- Twenty-one sessions.

The original five-session and 21-session objectives remain primary.

## Research questions

- Are monthly forecasts systematically more optimistic than weekly forecasts?
- Does forecast confidence rise faster than actual predictive information?
- Are calibration parameters transferable between adjacent horizons?
- Does shared calibration improve parameter stability?
- Are separate weekly and monthly calibrators more effective?

## Compare

- Independent horizon-specific calibration.
- Shared calibration parameters.
- Regularized horizon-dependent calibration.
- Horizon-specific empirical shapes.
- Joint multi-horizon probability models.

Do not treat overlapping outcomes at different horizons as independent observations.

When claiming cross-horizon joint coherence, construct a genuine joint law or consistent simulated path ensemble.

Separate marginal forecasts may remain separate when joint coherence has not been established.

Deliver `V24_MULTIHORIZON_PROBABILITY_CALIBRATION.md`.

---

# PHASE 12 — CALIBRATE COMPLETE MARKET PATHS

Continue the strongest V23 monthly range discoveries.

## Protected references

| Monthly range model | CRPS |
|---|---:|
| Same-clock GJR | 0.015488 |
| V22 mixed historical paths | 0.014195 |
| V23 matched India-only paths | 0.014230 |
| Independent Indian candles | 0.013639 |
| Constant-volatility bridge | 0.013730 |
| Student-t GJR bridge | 0.013795 |

Preserve the differences in coverage, drawdown accuracy and volatility expansion.

## New experiment

Investigate whether complete market paths can be reweighted to improve endpoint directional probability while preserving useful risk characteristics.

For each simulated path:

- Determine its endpoint sign.
- Apply an eligible endpoint probability correction.
- Preserve the complete OHLC sequence.
- Recalculate all outcomes using the corrected path weights.

Evaluate:

- Endpoint Brier.
- Endpoint CRPS.
- Realized-volatility distributions.
- Trading ranges.
- Drawdowns.
- Upside and downside excursions.
- Barrier-touch probabilities.
- First-passage behavior.

Do not assume improving endpoint probability also improves path forecasting.

An endpoint correction may damage volatility or range calibration.

Investigate conservative mixtures that balance these objectives.

Deliver `V24_COHERENT_PATH_PROBABILITY_CALIBRATION.md`.

---

# PHASE 13 — IMPROVE ORIGINAL WEEKLY AND MONTHLY FORECASTS

Develop a small set of clearly differentiated forecasting candidates.

## Weekly candidates

- Protected V23 direction leader.
- Protected V23 distribution leader.
- Causally calibrated weekly parent.
- Weekly sign-and-magnitude law.
- Weekly conditional empirical residual distribution.
- Weekly minimum-distortion correction.

## Monthly candidates

- Protected V21 positioning parent.
- Protected V22 foreign-tail mixture.
- V23 domestic-shape correction.
- V23 sign-reweighted original atoms.
- Simple historical-frequency calibration.
- Regularized intercept/slope calibration.
- Monthly conditional shape correction.
- Monthly sign-and-magnitude law.

## Required evaluation

Use the original historical populations:

- Weekly: 265 origins, including 173 earlier and 92 later.
- Monthly: 217 origins, including 141 earlier and 76 later.

These contain only 53 and 11 non-overlapping outcome windows.

Maintain identical forecast clocks and target definitions.

For every candidate, report:

- Brier.
- Log loss.
- CRPS.
- Accuracy.
- Balanced accuracy.
- Calibration intercept and slope.
- Return-magnitude error.
- Interval coverage.
- Interval width.
- Earlier/later stability.
- Matched origin count.
- Disjoint-window count.

Do not optimize accuracy by sacrificing probability calibration.

Deliver `V24_ORIGINAL_HORIZON_FORECASTING.md`.

---

# PHASE 14 — TARGETED FALSIFICATION OF THE V23 MONTHLY DISCOVERY

This is a primary research obligation.

V23's adjusted monthly Brier gain intervals against V22 excluded zero, but comparisons against the V21 parent remained inconclusive.

The full historical search remains research-exposed.

## Required challenges

- Compare against simple chronological base-rate correction.
- Compare against intercept-only calibration.
- Compare against regularized intercept/slope calibration.
- Block-permute date-specific probability adjustments.
- Delay the shape library.
- Change historical donor selection.
- Exclude the strongest favorable outcome block.
- Exclude individual training episodes.
- Test symmetric shape controls.
- Preserve all disjoint-window phases.
- Test earlier and later cohorts.
- Compare against equal-complexity random corrections.

## Search-risk analysis

Run representative refit-and-reselection null experiments that explicitly include the shape-selection and sign-reweighting mechanism.

The earlier residual-model null tests do not constitute a direct multiplicity adjustment for the V23 shape discovery.

Register the tested family before fitting.

Distinguish bounded new experiments from full V1–V24 cumulative search adjustment.

Where the sample cannot support meaningful inference, report that limitation rather than manufacturing precise confidence.

Deliver `V24_MONTHLY_DISCOVERY_FALSIFICATION.md`.

---

# PHASE 15 — REPAIR THE NATIVE FORECAST GENERATION PIPELINE

This phase must run independently of retrospective research.

V23 successfully issued four 08:55 forecasts on November 26.

However, ten native 09:10 configurations were blocked.

The authenticated option books and GJR state were available, while the freshly dated V12–V14 return-law chain and dependent correction inputs had not passed exact replay.

## Required investigation

Construct the complete dependency graph for:

- V12 return-law generation.
- V13 risk-informed distributions.
- V14 native return laws.
- V18 corporate corrections.
- V19 positioning corrections.
- V20–V22 dependent forecasts.
- V23 shape replacement and sign reweighting.

For each dependency, identify:

- Required input.
- Source.
- Availability time.
- Data transformation.
- Fitted state.
- Exact model configuration.
- Required predecessor artifact.
- Historical replay requirement.
- Current operational blocker.

## Engineering requirements

Develop a reproducible forecast-only pipeline with:

- Frozen model configuration manifests.
- Authenticated source receipts.
- Causal input snapshots.
- Deterministic preprocessing.
- Reproducible fitted states.
- Exact-law generation.
- Unit tests.
- Replay tests.
- Future-information checks.
- Explicit failure states.
- Immutable forecast issuance records.

Reuse authenticated and verified historical artifacts rather than rebuilding unnecessary research stages at every forecast cutoff.

Separate expensive model preparation from the final forecast-generation step.

## Replay requirements

First replay earlier known historical origins.

Then perform a dry-run using newly available data.

Do not issue a dry-run retrospectively as a genuine forecast.

If exact replay cannot be achieved, preserve the blocker and do not substitute an undocumented approximation under the original model identifier.

## Operational goal

Make the strongest existing directional models capable of producing genuine timestamped research forecasts at their next eligible cutoffs.

This is a forecasting pipeline, not a trading execution system.

Deliver:

- `V24_NATIVE_FORECAST_DEPENDENCY_GRAPH.md`
- `V24_FORECAST_PIPELINE_REPAIR.md`
- `V24_FORECAST_PIPELINE_VERIFICATION.md`

---

# PHASE 16 — FORWARD RESEARCH LEDGER

Preserve all 13 prior issues and the four genuine V23 forecasts issued at 08:55 on November 26.

## Resolve matured observations

The V23 GIFT forecast assigned:

- Positive-gap probability: 92.19%.
- Expected opening gap: +0.343%.

Retrieve the authoritative November 26 opening value when available.

Calculate its realized gap, Brier, log loss, absolute error and CRPS using the original saved predictive law.

Do not modify the forecast.

Resolve the V5 legacy forecasts targeting November 26 only after the applicable target session and outcome guard have completed.

Preserve their original research classifications.

## Frozen forward panel

Once the repaired native pipeline passes verification, prioritize these distinct models:

### Weekly

- Neutral reference.
- V14 original parent.
- V23 direction leader.
- V23 distribution leader.

### Monthly

- Neutral reference.
- V21 positioning parent.
- V23 domestic-shape correction.
- V23 sign-reweighted law.
- Simple causal probability-calibration reference.

### Risk

- Weekly IV reference.
- Monthly GJR reference.
- Independent domestic candle path.
- Student-t GJR bridge.

### Opening

- Existing GIFT NIFTY reference.

Avoid unnecessary near-duplicate prospective models.

Record actual issue timestamps, source cutoffs, model hashes, complete laws, target sessions and benchmark assignments.

If the applicable cutoff has already passed, record the missed forecast.

Never backdate an issue.

Check the official trading calendar before issuing any new monthly target.

Do not issue targets extending beyond December 2026 without authorization.

Continue historical experimentation independently.

Deliver `V24_FORWARD_RESEARCH_LEDGER.md`.

---

# PHASE 17 — EXPERIMENT DISCIPLINE AND COMPLETE COMPARISON

Begin with no more than 12 materially distinct primary statistical hypotheses.

Prioritize:

1. Causal average-probability correction.
2. Date-specific calibration.
3. Conditional empirical distribution shapes.
4. Sign-and-magnitude forecasting.
5. Minimum-distortion distribution reweighting.
6. Threshold-specific probability estimation.
7. Complete-path reweighting.

For each hypothesis, register the target, decision cutoff, parent, primary metric, negative controls and computational budget.

Use exact weighted-law calculations wherever possible.

Do not unnecessarily resample finite laws.

For simulated paths, use adequate numerical budgets and common random numbers for matched comparisons.

Preserve all negative results.

Maintain separate leaderboards for direction, distribution quality, calibration, discrimination, volatility, range and drawdown.

Distinguish new retrospective point leaders from independently validated forecasts.

Deliver:

- `V24_HYPOTHESIS_REGISTRY.md`
- `V24_COMPLETE_MODEL_COMPARISON.md`
- `V24_VALIDATION_AND_FALSIFICATION.md`

---

# REQUIRED FINAL ARTIFACTS

Produce:

1. V24_REPRODUCTION_AND_BENCHMARK_AUDIT.md
2. V24_DIRECTIONAL_PROBABILITY_FORENSICS.md
3. V24_CAUSAL_PROBABILITY_CALIBRATION.md
4. V24_DATE_SPECIFIC_DIRECTIONAL_INFORMATION.md
5. V24_CONDITIONAL_RETURN_SHAPES.md
6. V24_SIGN_AND_MAGNITUDE_INTELLIGENCE.md
7. V24_MINIMUM_DISTORTION_DISTRIBUTION_CORRECTION.md
8. V24_THRESHOLD_PROBABILITY_INTELLIGENCE.md
9. V24_ASYMMETRIC_RETURN_AND_TAIL_INTELLIGENCE.md
10. V24_PROBABILITY_ESTIMATION_UNCERTAINTY.md
11. V24_MULTIHORIZON_PROBABILITY_CALIBRATION.md
12. V24_COHERENT_PATH_PROBABILITY_CALIBRATION.md
13. V24_ORIGINAL_HORIZON_FORECASTING.md
14. V24_MONTHLY_DISCOVERY_FALSIFICATION.md
15. V24_NATIVE_FORECAST_DEPENDENCY_GRAPH.md
16. V24_FORECAST_PIPELINE_REPAIR.md
17. V24_FORECAST_PIPELINE_VERIFICATION.md
18. V24_FORWARD_RESEARCH_LEDGER.md
19. V24_HYPOTHESIS_REGISTRY.md
20. V24_COMPLETE_MODEL_COMPARISON.md
21. V24_VALIDATION_AND_FALSIFICATION.md
22. V24_FINAL_RESEARCH_CONCLUSIONS.md
23. V24_NEXT_EXPERIMENTS.md

Preserve all reproducible Python code, source hashes, feature definitions, calibration parameters, forecast configurations, exact probability distributions, failed experiments, dependency manifests and verification artifacts.

Keep all V1–V23 files unchanged.

---

# EXECUTION STRATEGY

## Wave 1 — Reproduction and pipeline repair

Reproduce V23 exactly.

Begin repairing native forecast generation immediately.

Do not wait for the remaining research phases before verifying existing frozen candidates.

## Wave 2 — Explain the monthly discovery

Investigate causal base-rate correction, date-specific changes, calibration and discrimination.

Determine whether V23's shape correction contains information beyond simple bias correction.

## Wave 3 — Develop new probability mechanisms

Investigate conditional shapes, sign-and-magnitude distributions, threshold probabilities and minimum-distortion reweighting.

## Wave 4 — Integrate probability and path intelligence

Test whether complete return and path distributions can be improved coherently.

Preserve the strongest risk benchmarks.

## Wave 5 — Falsification and synthesis

Challenge all apparent discoveries.

Compare against strong simple controls.

Preserve genuine forward forecasts independently of retrospective research.

---

# FINAL EXECUTION DIRECTIVE

You have permission to inspect our existing repository, access authenticated historical market observations, retrieve permitted datasets, write Python code, develop quantitative models, construct predictive distributions and execute feasible research experiments.

Do not stop after producing a research plan.

Execute the research.

Continue actively exploiting the complete 2025–2026 data universe.

Do not import pre-2025 observations.

Do not extend into 2027.

Do not place trades or deploy capital.

## CENTRAL V24 QUESTIONS

Is our monthly directional forecasting problem primarily a return-location problem or a probability-calibration problem?

Can a simple causal bias correction explain most of V23's improvement?

Do date-specific distribution-shape changes contain genuinely useful predictive information?

Can direction and return magnitude be forecast using distinct mechanisms?

Can threshold-specific forecasting produce more accurate complete distributions?

Can we improve endpoint probabilities without damaging volatility, range and tail calibration?

Can we repair the forecasting pipeline so our strongest directional candidates begin accumulating genuine forward research observations?

We have spent twenty-three research versions searching for better market forecasts.

V24 must investigate whether we can extract more accurate probabilities from the forecasting intelligence we already possess.

Be creative.

Execute meaningful experiments.

Challenge every apparent discovery.

Preserve negative findings.

Do not manufacture certainty.

**BEGIN V24 RESEARCH.**