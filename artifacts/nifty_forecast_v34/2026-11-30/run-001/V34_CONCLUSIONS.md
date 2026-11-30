# NIFTY V34 — All 18 final research answers

V34 reinforces a distinction: forecasting the opening and forecasting future risk are easier here than demonstrating a new reliable unknown-market directional edge.

## 1. How much of V33’s 73.73% daily accuracy comes from GIFT opening-gap intelligence?

A gap forecast plus independent historical RTH reaches 156/217=71.89%, versus 160/217=73.73% for V33. Both are right on 151 days; V33 adds 9 and loses 5, a net 4 days. The gap model retains 92.23% of uplift over a 50% chance benchmark and 94.05% of Brier skill versus 0.25. These are descriptive recipe comparisons, not causal attribution. [Decomposition](V34_DECOMPOSITION.md).

## 2. Does the full-day model outperform a strong gap-only model?

In point scores, yes: A6 Brier 0.188501 versus A4 of 0.192158, gain 0.003657 and 1.84 percentage points accuracy. The 21-session paired interval [-0.002718,0.011157] and 42-session [-0.002451,0.010097] include zero. The new A7 joint model is worse than A6 and does not qualify. [Gap-only controls](V34_GAP_ONLY.md).

## 3. Can we predict what happens after the market opens?

We do not establish a new reliable general directional edge. Across 16 primary cells, raw-price Brier 0.253299 and the nominated combination 0.254358 both lose to neutral 0.25. Conditional future risk/range is more informative than sign. [Intraday direction](V34_INTRADAY.md).

## 4. Which intraday horizon is most predictable?

There is no qualified universal winner. On the same four primary clocks, the nominated combination has Brier 0.251911/0.253961/0.257622 for 15/30/60 minutes; remaining is 0.253939. Fifteen minutes looks least bad in that particular aggregate but still loses to 0.25. Clock selection after seeing results remains exposed. [Clock map](V34_CLOCKS.md).

## 5. Is there useful predictive information over 15–60 minute periods?

The new directional additions do not qualify. Some cells have small point gains, but the largest matched directional gain 0.001945 is below practical requirements and has negative 21/42 block lower bounds. Future scale and range expansion have useful secondary information; this is different from direction. [Cell gates](V34_CANDIDATES.md).

## 6. Do opening surprises predict continuation or reversal?

Positive/negative surprises have different observed groups, but the incremental directional head worsens pooled Brier to 0.253700 versus 0.253299. V17/V33 surprise tests replay exactly; their old endpoints are not relabeled new results. Tail subgroups are descriptive and overlapping. [Opening surprise](V34_SURPRISE.md).

## 7. Do multi-timeframe EMA/MA slopes help?

The primary MTFhead was nominated in 2025 but reaches 0.253864 confirmation Brier, worse than raw-price control 0.253299. Completed-bar, raw-return, one-date-delay and past-random controls remain in the archive. Technical features are price-history encodings. [MTF](V34_MTF.md).

## 8. Do support/resistance and price structure add information?

No primary structure replacement qualifies after distance, round/random-level, calendar-week and raw-price/risk controls. Coherent path forecasts can give probabilistic future touch estimates, but fitted lines do not establish a causal turning force. [Structure](V34_STRUCTURE.md).

## 9. Do BANK NIFTY or other sectors genuinely lead NIFTY?

No new reliable residual lead is established. The pooled domestic Brier 0.253306 does not improve 0.253299. Beta removes NIFTY exposure at the exact sector bar end, and delay/random/raw-sector tests are retained. Most native sectors are 25 minute bars; claiming 5 minute leadership from them would exceed the data. [Domestic](V34_DOMESTIC.md).

## 10. Does corrected F&O information improve daily or intraday forecasts?

The primary return/risk additions do not qualify. Prior-EOD next-live OI gives a small secondary future-touch Brier improvement 0.02784465→0.02770901, gain 0.00013564; unadjusted 21/42 date-block intervals are positive, but the effect is small and lacks its own registered selection-null family. Intraday-chain/dealer-flow hypotheses remain data-limited. [F&O](V34_OPTIONS.md).

## 11. Does seven-day weighted market memory help?

None of the five fixed 7 session schemes qualifies against the same-source 1/5/21 session and strong-parent controls. Linear memory worsens directional Brier to 0.254590. On dailyRV5, the new memory variants have QLIKE 0.201578–0.207559 versus protected HAR 0.178833. [Memory](V34_MEMORY.md).

## 12. Can global and commodity information add value under specific conditions?

The bounded global head does not qualify: pooled Brier 0.254863 and QLIKE 0.232907 trail the relevant controls. Fixed surprise/trend/prefix conditions are retained as descriptive source-available subsets; no subgroup winner is promoted. European completed days are not a fabricated current European opening. [Global](V34_GLOBAL.md).

## 13. Can we improve daily and intraday volatility prediction beyond HAR?

No new primary replacement qualifies. Daily HAR 0.178833 beats every new daily head. Intraday context has pooled QLIKE 0.217710 versus HAR 0.219028, only 0.001318 gain, below the 0.01 minimum; cell block uncertainty and corrected ranks fail. The selected risk combination is worse at 0.226667. [Risk](V34_RISK.md).

## 14. Can we forecast movement magnitude without predicting direction?

There is retrospective evidence for conditional scale: HAR-scaled paths improve range CRPS 0.00112002→0.00092320 while sign Brier stays 0.253465. Sign-neutralized profiles and absolute/squared-return events are explicitly scored. Fixed logistic large-move classifiers lose to their frequency baselines, so magnitude success is target-specific and not an options-profit claim. [Magnitude](V34_MAGNITUDE.md).

## 15. Can we predict remaining-session behavior?

Expansion/narrow-range probabilities provide the clearest secondary lead. Expansion improves historical Brier 0.172599→base 0.158886→rich 0.156405; narrow improves 0.176180→base 0.161220, with richer inputs worsening 0.162540. Trend/reversal classifiers generally fail against history. These are overlapping future classes and remain secondary. [Behavior](V34_BEHAVIOR.md).

## 16. Which results survive strong controls and dependence-aware validation?

No new primary model:0/417 qualify. Of 416 intraday cells, 24 are small uncertain improvements and 392 fail; all corrected intraday maximum ranks are 1.0. Protected opening laws and the exact dominance of gap intelligence reproduce. Secondary scale/classification leads need their own frozen selection/prospective validation. [Falsification](V34_FALSIFICATION.md).

## 17. What is the strongest research model for each objective?

Retain original GIFT opening references, protected V33 daily direction, cautious price/neutral unknown-session direction, HAR for daily/intraday variance and coherent HAR-scaled paths as a risk/range reference. Post-selected context or class winners are descriptive, not replacements. Preserve direct weekly/monthly directional/distribution/raw-IV/GaussianEGARCH references with their own clocks and targets. [Reference inventory](V34_REFERENCES.md).

## 18. What should be consolidated into the knowledge base?

Separate opening-gap intelligence, observed-prefix nowcasting, strictly future sign, buffered-quote returns, conditional scale and path/event probability. Add the 217-date A0–A7 decomposition, exact surprise replay, 11-clock target audit, minimum 32 inner-date correction, source-granularity limits, 99 refitted conditional nulls and qualified-count 0/417. Keep every failed test and protected longer-horizon reference. A future independent prospective research ledger must freeze choices before outcomes. [Reproducibility](V34_REPRODUCIBILITY.md).



All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Forecast scenarios and overlapping clock windows are not extra independent market days.

[Archive index](README.md) · [All 18 final answers](V34_CONCLUSIONS.md)
