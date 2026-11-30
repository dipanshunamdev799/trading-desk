# NIFTY V30 — Downside and upside risk

## Executive Summary

The asymmetric update gives a monthly upside-variation point gain, but its side-selected conditional null rank is 0.42 and downside variation worsens. It is not a qualified asymmetric-risk winner.

| horizon | parent | clock | metric | gain | later_gain | low21 | high21 | low42 | high42 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 1500 | rv_crps | 0.000013982 | -0.000009734 | -0.000005130 | 0.000036654 | -0.000006138 | 0.000038747 |
| 5 | Gaussian_EGARCH | 1500 | downvar_crps | -0.000006394 | 0.000006200 | -0.000016938 | 0.000002192 | -0.000017795 | 0.000002830 |
| 5 | Gaussian_EGARCH | 1500 | upvar_crps | 0.000007637 | -0.000003440 | -0.000005157 | 0.000022760 | -0.000005125 | 0.000020821 |
| 5 | Gaussian_EGARCH | 1815 | rv_crps | 0.000010165 | -0.000008293 | -0.000004139 | 0.000025601 | -0.000006661 | 0.000028229 |
| 5 | Gaussian_EGARCH | 1815 | downvar_crps | -0.000006272 | 0.000002091 | -0.000013076 | 0.000000584 | -0.000014462 | 0.000000322 |
| 5 | Gaussian_EGARCH | 1815 | upvar_crps | 0.000002013 | -0.000008171 | -0.000012066 | 0.000015367 | -0.000009926 | 0.000011909 |
| 5 | raw_IV | 1500 | rv_crps | -0.000004684 | -0.000003897 | -0.000011848 | 0.000001626 | -0.000013083 | 0.000002538 |
| 5 | raw_IV | 1500 | downvar_crps | -0.000009369 | 0.000003544 | -0.000020314 | 0.000000317 | -0.000022662 | 0.000000266 |
| 5 | raw_IV | 1500 | upvar_crps | 0.000004109 | -0.000006044 | -0.000006244 | 0.000015274 | -0.000006410 | 0.000013989 |
| 5 | raw_IV | 1815 | rv_crps | -0.000007109 | -0.000004051 | -0.000012957 | -0.000001473 | -0.000014174 | -0.000001006 |
| 5 | raw_IV | 1815 | downvar_crps | -0.000009861 | -0.000000739 | -0.000018565 | -0.000001787 | -0.000020546 | -0.000001781 |
| 5 | raw_IV | 1815 | upvar_crps | 0.000002399 | -0.000009363 | -0.000008535 | 0.000012255 | -0.000008392 | 0.000011367 |
| 21 | Gaussian_EGARCH | 1500 | rv_crps | 0.000179295 | 0.000079254 | 0.000062636 | 0.000318088 | 0.000045669 | 0.000326011 |
| 21 | Gaussian_EGARCH | 1500 | downvar_crps | -0.000008904 | -0.000002210 | -0.000016675 | -0.000002519 | -0.000018323 | -0.000001467 |
| 21 | Gaussian_EGARCH | 1500 | upvar_crps | 0.000058421 | 0.000011905 | 0.000014925 | 0.000114455 | 0.000010894 | 0.000125536 |
| 21 | Gaussian_EGARCH | 1815 | rv_crps | 0.000141889 | 0.000060692 | 0.000051332 | 0.000237432 | 0.000035583 | 0.000249278 |
| 21 | Gaussian_EGARCH | 1815 | downvar_crps | -0.000007853 | -0.000002985 | -0.000014191 | -0.000003073 | -0.000015251 | -0.000002432 |
| 21 | Gaussian_EGARCH | 1815 | upvar_crps | 0.000036937 | -0.000002424 | 0.000004035 | 0.000072739 | -0.000000836 | 0.000081627 |
| 21 | raw_IV | 1500 | rv_crps | 0.000001101 | 0.000002791 | -0.000001950 | 0.000004739 | -0.000002221 | 0.000004598 |
| 21 | raw_IV | 1500 | downvar_crps | -0.000036832 | -0.000007539 | -0.000066243 | -0.000012299 | -0.000072770 | -0.000006378 |
| 21 | raw_IV | 1500 | upvar_crps | 0.000031583 | 0.000006637 | 0.000007948 | 0.000059362 | 0.000002858 | 0.000066905 |
| 21 | raw_IV | 1815 | rv_crps | 0.000001707 | 0.000002253 | -0.000001356 | 0.000005267 | -0.000001305 | 0.000005361 |
| 21 | raw_IV | 1815 | downvar_crps | -0.000029848 | -0.000008613 | -0.000048263 | -0.000013013 | -0.000052369 | -0.000009344 |
| 21 | raw_IV | 1815 | upvar_crps | 0.000021481 | -0.000002580 | 0.000002638 | 0.000042376 | -0.000001511 | 0.000047829 |

![Two-sided risk](figures/two-sided-risk.png)

For Gaussian monthly C at 15:00, upside semivariance CRPS improves by **0.0000584213**, with 21-session interval [0.000014… ,0.000114…] and positive later gain; downside worsens by **0.0000089035**. On raw IV, monthly upside improves about 0.0000315832 but downside worsens about 0.0000368319. Joint sign probabilities are held fixed, but H5 need not hold arithmetic means fixed; therefore location remains a possible explanation. The known Gaussian no-leverage ablation remains exposed prior evidence, not a new V30 champion. [Student/no-leverage/constant-state C controls](comparison/exposed-controls-C.csv), [empirical-parent target blocker](audit/empirical-parent-target-blocker.json). [Tail-side reselection ranks](validation/reselection-ranks.csv), [extreme-event counts/episodes](comparison/extreme-event-episodes.csv). Main OHLC drawdown is an upper envelope because intrabar ordering is unknown; exact close-grid drawdown is supplied separately as a lower bound, not mislabeled as true intraday maximum. [Metric definitions](verification/metric-definitions.json), [close drawdown](scores/close-drawdown.csv.gz).

[Research index](README.md).
