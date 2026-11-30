# NIFTY V30 — Executive research report

## Executive Summary

**V30 does not establish a qualified new forecast of completely future NIFTY risk.** V29’s large fixed-window gain is overwhelmingly explained by incorporating the already observed current-session return. Once today is removed, the main learned scale and term updates worsen the protected-parent forecasts. Small implied-risk and asymmetric-variation gains remain exploratory; the asymmetric update improves upside variation while worsening downside variation. No model is promoted and no operational forecast is issued.

The question was whether new information forecasts market movements that have not happened yet. We used the original 265 weekly and 217 monthly origins, with matched 15:00 subsets of 263/217 and completed-session subsets of 265/217. Completely future targets are the next full sessions, excluding today even at the intraday clock. All observations and training remain January 2025–November 17, 2026.

At 15:00, Gaussian weekly future RV CRPS worsens **0.026742→0.026970** with the learned scale update; raw IV worsens **0.026553→0.027141**. Monthly Gaussian worsens **0.022500→0.023595**, while raw IV worsens **0.030694→0.031306**. The largest favorable RV point gain among the tested updates is about **0.000319**, below the **0.0005** registered practical threshold.

The monthly Gaussian asymmetry update at 15:00 improves RV CRPS by about **0.000179**, with positive individual 21/42 block intervals, but its downside semivariance forecast becomes worse. This is a limited one-sided research lead, not a balanced risk-distribution winner. The ordinary completed-day Gaussian filter is also a stronger monthly control than a stale morning state; this is a known-model continuation, not a new learned mechanism.

![Completely future risk](figures/future-risk.png)

The figure holds the 263 weekly/217 monthly dates fixed across clocks; the table retains each clock’s full eligible population.

| horizon | parent | clock | model | n | rv_crps | qlike | rv_cover80 | endpoint_crps |
|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 1500 | asymmetry | 263 | 0.026728 | 0.332049 | 0.806084 | 0.010889 |
| 5 | Gaussian_EGARCH | 1500 | future_scale | 263 | 0.026970 | 0.373105 | 0.828897 | 0.010900 |
| 5 | Gaussian_EGARCH | 1500 | implied_realized | 263 | 0.026423 | 0.341453 | 0.813688 | 0.010894 |
| 5 | Gaussian_EGARCH | 1500 | parent | 263 | 0.026742 | 0.331957 | 0.806084 | 0.010893 |
| 5 | Gaussian_EGARCH | 1500 | term_tilt | 263 | 0.027057 | 0.381128 | 0.825095 | 0.010900 |
| 5 | Gaussian_EGARCH | 1815 | asymmetry | 265 | 0.026743 | 0.337953 | 0.807547 | 0.010858 |
| 5 | Gaussian_EGARCH | 1815 | future_scale | 265 | 0.027071 | 0.387861 | 0.807547 | 0.010871 |
| 5 | Gaussian_EGARCH | 1815 | implied_realized | 265 | 0.026520 | 0.348820 | 0.811321 | 0.010859 |
| 5 | Gaussian_EGARCH | 1815 | parent | 265 | 0.026754 | 0.337879 | 0.803774 | 0.010859 |
| 5 | Gaussian_EGARCH | 1815 | term_tilt | 265 | 0.027187 | 0.398922 | 0.800000 | 0.010873 |
| 5 | raw_IV | 1500 | asymmetry | 263 | 0.026557 | 0.298168 | 0.809886 | 0.010786 |
| 5 | raw_IV | 1500 | future_scale | 263 | 0.027141 | 0.326589 | 0.783270 | 0.010794 |
| 5 | raw_IV | 1500 | implied_realized | 263 | 0.026915 | 0.317569 | 0.806084 | 0.010801 |
| 5 | raw_IV | 1500 | parent | 263 | 0.026553 | 0.298038 | 0.813688 | 0.010781 |
| 5 | raw_IV | 1500 | term_tilt | 263 | 0.027645 | 0.348215 | 0.768061 | 0.010801 |
| 5 | raw_IV | 1815 | asymmetry | 265 | 0.026517 | 0.298003 | 0.815094 | 0.010750 |
| 5 | raw_IV | 1815 | future_scale | 265 | 0.027122 | 0.329463 | 0.796226 | 0.010761 |
| 5 | raw_IV | 1815 | implied_realized | 265 | 0.026926 | 0.318682 | 0.803774 | 0.010764 |
| 5 | raw_IV | 1815 | parent | 265 | 0.026510 | 0.297860 | 0.815094 | 0.010746 |
| 5 | raw_IV | 1815 | term_tilt | 265 | 0.027622 | 0.352218 | 0.769811 | 0.010770 |
| 21 | Gaussian_EGARCH | 1500 | asymmetry | 217 | 0.022321 | 0.176464 | 0.801843 | 0.025077 |
| 21 | Gaussian_EGARCH | 1500 | future_scale | 217 | 0.023595 | 0.216866 | 0.797235 | 0.025080 |
| 21 | Gaussian_EGARCH | 1500 | implied_realized | 217 | 0.023439 | 0.204948 | 0.797235 | 0.025235 |
| 21 | Gaussian_EGARCH | 1500 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1500 | term_tilt | 217 | 0.023581 | 0.216693 | 0.801843 | 0.025072 |
| 21 | Gaussian_EGARCH | 1815 | asymmetry | 217 | 0.022358 | 0.176587 | 0.801843 | 0.025091 |
| 21 | Gaussian_EGARCH | 1815 | future_scale | 217 | 0.023806 | 0.222933 | 0.792627 | 0.025078 |
| 21 | Gaussian_EGARCH | 1815 | implied_realized | 217 | 0.023431 | 0.204319 | 0.792627 | 0.025233 |
| 21 | Gaussian_EGARCH | 1815 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1815 | term_tilt | 217 | 0.023797 | 0.222781 | 0.792627 | 0.025083 |
| 21 | raw_IV | 1500 | asymmetry | 217 | 0.030693 | 0.339793 | 0.493088 | 0.025629 |
| 21 | raw_IV | 1500 | future_scale | 217 | 0.031306 | 0.394312 | 0.497696 | 0.025623 |
| 21 | raw_IV | 1500 | implied_realized | 217 | 0.031225 | 0.368825 | 0.497696 | 0.025708 |
| 21 | raw_IV | 1500 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1500 | term_tilt | 217 | 0.031316 | 0.393931 | 0.497696 | 0.025620 |
| 21 | raw_IV | 1815 | asymmetry | 217 | 0.030692 | 0.339772 | 0.493088 | 0.025638 |
| 21 | raw_IV | 1815 | future_scale | 217 | 0.031471 | 0.397423 | 0.506912 | 0.025627 |
| 21 | raw_IV | 1815 | implied_realized | 217 | 0.031222 | 0.368786 | 0.511521 | 0.025707 |
| 21 | raw_IV | 1815 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1815 | term_tilt | 217 | 0.031473 | 0.396913 | 0.511521 | 0.025628 |

**Research status: no candidate qualifies under the frozen selection rule.** Some target-specific improvements merit further testing, but none authorizes deployment. [Full gate decisions](validation/fixed-rule-verdicts.csv), [conditional null ranks](validation/reselection-ranks.csv), [frozen candidate decision](prospective/frozen-candidate.json).

[Research index](README.md).
