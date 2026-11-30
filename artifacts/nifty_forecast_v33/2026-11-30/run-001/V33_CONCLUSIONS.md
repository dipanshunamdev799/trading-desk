# NIFTY V33 — Answers to all 23 research questions

The useful distinction is opening information versus a new ability to predict the unknown regular session. All numbers below describe exposed historical research.

## 1. How accurately can we forecast daily direction?

The 08:55 price/GIFT control scores **73.73% accuracy, 0.188501 Brier and 0.003978 CRPS** on 217 dates in 2026. Positive days account for 50.23% of that sample. The selected technical addition falls to 69.59% accuracy and 0.196651 Brier. This is useful exposed historical discrimination, consistent with substantial opening information. It is not a new qualified V33 edge.

## 2. How accurately can we forecast the opening gap?

The exact V16 result reproduces **88.709677% accuracy, 0.100841452503 Brier and 0.001458802494 CRPS on 248 mornings**. In the new 2026 population, the 08:55 control scores 90.32% and 0.085639 on 217 dates. The current-GIFT-required baseline scores 90.95% and 0.086147 on 210 dates. Different samples and recipes prevent treating these figures as a prospective improvement. [Exact replay](replay/opening.json).

## 3. Can we predict what happens after the market opens?

No dependable new general direction result is established. Before the open, the simple price model predicts the regular-session sign with **52.53% accuracy and 0.249407 Brier** on 217 dates. Neutral Brier is 0.25. After opening, forecasts of the still-unknown suffix remain difficult. Updating a full-day outcome after observing part of it is legitimate nowcasting, but it answers a different question.

## 4. Which forecast clock is most useful?

The evening-to-morning offshore update is useful for the imminent open. The protected 08:55 reference is before the auction; native 09:10 remains separately labeled. Later cash clocks contain more observed return and risk, so they improve knowledge of the full day. There is no single qualified clock for every unknown outcome. Source availability and matched dates matter more than selecting the highest accuracy in the clock table. [Clock report](V33_CLOCKS.md).

## 5. Do EMA and MA slopes add genuine information?

Not in the fixed tested head after recent-return and current-GIFT controls. Its selected daily addition worsens Brier by **0.008150** in 2026. Removing it improves the model. The database stores multiple periods and slope definitions; untested settings are not hidden optimized winners. This finding concerns the bounded head, not a claim that every possible trend relationship is impossible.

## 6. Does weighted seven-session GIFT beat the latest signal?

It does not establish an opening or daily-direction replacement. The strict-support sensitivity has **171 dates** per scheme. Equal, reliability and volatility weights improve RV point loss over latest-GIFT-only, reaching approximately 0.373279, 0.364913 and 0.368636. Their matched HAR benchmark is substantially stronger at **0.263601**; the price/GIFT control is 0.355144. This is risk memory relative to a weak risk benchmark, not a new qualified signal. [Full tests](V33_GIFT_SEVEN.md).

## 7. Which domestic indices lead NIFTY?

No bank, financial, IT or other tested residual is established as a qualified new leader. The shared market component is removed with a past-only beta, and native intraday sector inputs are tested only at authentic snapshots. Individual and next-session point changes remain uncertain. An authenticated Sensex series was unavailable in the selected frozen source set. [Domestic tests](V33_DOMESTIC.md).

## 8. Does previous-session closing behavior matter?

Close location, wicks, body, prior gap and last 15/30/60-minute movement have mixed point effects. Previous behavior was nominated for regular-session research in development, but the resulting combination fails the full confirmation gates. A strong-looking close is not established as a dependable next-session direction rule.

## 9. Do futures OI and contract volume predict daily moves?

The fixed unit-aware futures head does not establish an incremental daily directional edge. Lot sizes, contract units, rolls and the next-session 08:15 publication allowance are retained. Price/OI quadrants describe joint changes; they do not identify aggressive buying, forced liquidation or trader intent. Every open contract has both a long and a short side. [Futures report](V33_FUTURES.md).

## 10. Do strike-level OI and volume concentrations help?

The primary lagged-activity head does not qualify. The expiry audit distinguishes expired previous-front activity from a live concentration. In the corrected next-live-expiry task, Brier moves **0.081129 → 0.080490 over 423 side-events**. The date-weighted gain is 0.000672, with 21-session interval **[−0.000752, +0.002335]** and 42-session interval **[−0.001097, +0.002713]**. This does not establish a support/resistance rule. Random strikes and round numbers have different distance distributions and event rates. [Corrected evidence](V33_OPTIONS.md).

## 11. Does international information add beyond GIFT?

The compact global head usually weakens directional scores after current GIFT and price controls. The secondary regional check represents all **52 valid foreign series through three primary-market regional composites**. It also fails to establish a new daily directional increment. Some global/HF/IV risk combinations have favorable own-control point results, with stronger-parent limits.

## 12. Do crude oil, gold and currencies improve forecasts?

The fixed oil/metals/FX head does not establish daily directional improvement after current GIFT and price behavior. These daily tests are distinct from earlier weak weekly/monthly evidence. Observed contract-chain changes, timestamp limits and correlations remain explicit; a regression coefficient is not an isolated causal economic effect.

## 13. Does market breadth improve prediction?

Broad exchange participation and dated NIFTY-weight proxies are separate inputs. The weighted proxy uses **21,999 constituent rows, 22 snapshots and 438 source sessions**. Its daily RV point gain of 0.009724 has 21/42-session intervals crossing zero. Native intraday breadth exists only at authentic snapshots; there is no fabricated 10:05 breadth observation. No new daily directional breadth model qualifies.

## 14. Which feature groups are redundant?

Moving-average and lagged-return features overlap. The five GIFT history schemes are related, while international returns overlap current offshore price discovery. Training-period correlation clusters and complete pairwise group diagnostics are archived. Exact duplicate copies do not change the fitted forecasts. Correlation diagnostics do not become full-period feature selection.

## 15. Which combinations are genuinely complementary?

No tested combination establishes qualified complementarity. IV/HF/global improves some risk point scores over the compact control, yet removing global can improve confirmation and stronger HAR comparisons remain limiting. The development-selected technical combination fails to retain a daily directional gain. Adding groups is not itself evidence of new information.

## 16. Can we forecast the high, low, close and range?

We can generate and score coherent probability distributions, not promise exact prices. Each joint candle satisfies its high/low constraints and return compounding. Intraday forecasts preserve known extremes; unknown suffix highs/lows and surviving barriers are scored separately. Already reached levels are not credited as new predictive success. [High/low and barriers](V33_BARRIERS.md).

## 17. Can we generate calibrated daily probability laws?

The archive supplies empirical laws, reliability curves, calibration intercept/slope, randomized PIT, interval coverage/width, CRPS and quantile scores. High accuracy and valid candle geometry do not guarantee calibrated tails. No new fully calibrated superior replacement is established, and no calibrator is fitted on the entire confirmation period to repair its own evaluation.

## 18. Can we predict unknown remaining-session movement?

No qualified general directional suffix signal is established. At 15:00 the best-single result reaches **56.48% accuracy but 0.250286 Brier**, slightly worse than neutral 0.25. The buffered reference is 14:59, leaving 31 minutes plus official-close reconciliation. HAR is a strong suffix-risk benchmark. Next-full-session tests remain separate and secondary.

## 19. Which model is strongest for each objective?

The answer depends on the target, metric, clock and eligible dates. Current/protected GIFT is central for opening; the price/GIFT control is a useful full-daily reference; price or neutral is competitive for regular direction. Selected trees lead some risk/range point scores, while HAR is stronger on important QLIKE and suffix-risk comparisons. The direct GIFT daily baseline scores 0.187683 Brier on 210 dates, which cannot be ranked directly against a 217-date score. Complete matched comparisons are retained; no universal winner is selected after seeing the table.

## 20. Which findings survive strong controls?

The inherited opening relationship and legitimate observed-prefix accounting remain clear. Some risk results improve weak or compact controls, but **0 of 72 new primary cells** passes every strong eligible parent with all registered gates. The 99 worlds repeat the implemented selection procedure. All **42,893 predecessor files** remain unchanged. [Gates](V33_CANDIDATES.md) and [null scope](V33_NULLS.md).

## 21. What remains uncertain?

Small risk/strike increments, dated-weight breadth, native-sector next-session effects, tail calibration and small conditional cohorts. Original delivery receipts, exact GIFT alias rolls, daily freefloat-weight drift, genuine intraday option chains/Greeks/order flow, dealer position sides and some requested series remain limited or unavailable. Explicit protocol deviations are recorded; the study is not presented as a pristine preregistered trial.

## 22. Does any candidate qualify for prospective verification?

**No candidate qualifies under the V33 rules: 0/72.** Four cells are promising relative to their own control, 27 show small uncertain improvements, and 41 fail their own-control test classification. None clears every stronger-parent gate. These are classifications of the tested cells, not universal claims about markets. No model is promoted and no operational forecast is issued.

## 23. What consolidated daily, weekly and monthly architecture should remain?

Keep separate research components: a GIFT opening law; cautious regular/suffix return laws; HF/HAR/IV risk references; and one coherent daily scenario layer with source-specific clocks. Preserve weekly direction, distributions, raw-IV risk and existing range/barrier references. Preserve monthly direction/distributions, Gaussian EGARCH and ordinarily refreshed Gaussian future-risk references. V32 calibration replacements remain unqualified. Daily improvements must not be naively compounded into longer-horizon laws without modeling dependence. No production change is made by this research.

[Executive report](V33_EXECUTIVE.md) · [Complete research index](README.md).
