# NIFTY V30 — Conditional distribution shape

## Executive Summary

Conditional shape is constrained to preserve both parent direction probabilities and expected arithmetic returns at five and 21 sessions. It does not establish a practical comprehensive forecast improvement.

| horizon | parent | clock | model | n | rv_crps | qlike | rv_cover80 | endpoint_crps |
|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 1500 | conditional_shape | 263 | 0.026738 | 0.333218 | 0.813688 | 0.010891 |
| 5 | Gaussian_EGARCH | 1500 | fixed_shape | 263 | 0.027299 | 0.332057 | 0.798479 | 0.010984 |
| 5 | Gaussian_EGARCH | 1500 | parent | 263 | 0.026742 | 0.331957 | 0.806084 | 0.010893 |
| 5 | Gaussian_EGARCH | 1500 | random_shape | 263 | 0.026729 | 0.332369 | 0.813688 | 0.010891 |
| 5 | Gaussian_EGARCH | 1815 | conditional_shape | 265 | 0.026753 | 0.339339 | 0.811321 | 0.010858 |
| 5 | Gaussian_EGARCH | 1815 | fixed_shape | 265 | 0.027315 | 0.337897 | 0.796226 | 0.010950 |
| 5 | Gaussian_EGARCH | 1815 | parent | 265 | 0.026754 | 0.337879 | 0.803774 | 0.010859 |
| 5 | Gaussian_EGARCH | 1815 | random_shape | 265 | 0.026736 | 0.338310 | 0.811321 | 0.010858 |
| 5 | raw_IV | 1500 | conditional_shape | 263 | 0.026565 | 0.298911 | 0.809886 | 0.010782 |
| 5 | raw_IV | 1500 | fixed_shape | 263 | 0.026387 | 0.283964 | 0.844106 | 0.010813 |
| 5 | raw_IV | 1500 | parent | 263 | 0.026553 | 0.298038 | 0.813688 | 0.010781 |
| 5 | raw_IV | 1500 | random_shape | 263 | 0.026564 | 0.298654 | 0.809886 | 0.010782 |
| 5 | raw_IV | 1815 | conditional_shape | 265 | 0.026524 | 0.298821 | 0.811321 | 0.010748 |
| 5 | raw_IV | 1815 | fixed_shape | 265 | 0.026355 | 0.284131 | 0.845283 | 0.010779 |
| 5 | raw_IV | 1815 | parent | 265 | 0.026510 | 0.297860 | 0.815094 | 0.010746 |
| 5 | raw_IV | 1815 | random_shape | 265 | 0.026518 | 0.298399 | 0.811321 | 0.010747 |
| 21 | Gaussian_EGARCH | 1500 | conditional_shape | 217 | 0.022536 | 0.180423 | 0.792627 | 0.025049 |
| 21 | Gaussian_EGARCH | 1500 | fixed_shape | 217 | 0.022741 | 0.168296 | 0.824885 | 0.026207 |
| 21 | Gaussian_EGARCH | 1500 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1500 | random_shape | 217 | 0.022490 | 0.179028 | 0.797235 | 0.025095 |
| 21 | Gaussian_EGARCH | 1815 | conditional_shape | 217 | 0.022542 | 0.180680 | 0.797235 | 0.025045 |
| 21 | Gaussian_EGARCH | 1815 | fixed_shape | 217 | 0.022741 | 0.168296 | 0.824885 | 0.026207 |
| 21 | Gaussian_EGARCH | 1815 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1815 | random_shape | 217 | 0.022477 | 0.178732 | 0.792627 | 0.025066 |
| 21 | raw_IV | 1500 | conditional_shape | 217 | 0.030720 | 0.341942 | 0.493088 | 0.025618 |
| 21 | raw_IV | 1500 | fixed_shape | 217 | 0.030432 | 0.302671 | 0.539171 | 0.026227 |
| 21 | raw_IV | 1500 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1500 | random_shape | 217 | 0.030703 | 0.340827 | 0.488479 | 0.025630 |
| 21 | raw_IV | 1815 | conditional_shape | 217 | 0.030727 | 0.342012 | 0.493088 | 0.025620 |
| 21 | raw_IV | 1815 | fixed_shape | 217 | 0.030432 | 0.302671 | 0.539171 | 0.026227 |
| 21 | raw_IV | 1815 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1815 | random_shape | 217 | 0.030697 | 0.340581 | 0.493088 | 0.025618 |

One bounded tail-weight tilt is projected onto four parent constraints: positive mass and arithmetic mean at each primary horizon. It uses the same scenario support, with fixed and randomized tilt controls. This separates shape from changing the expected return. [Constraint errors](verification/sign-and-mean-constraints.csv), [conditional fitted states](models/fitted-states.json), [RV and endpoint null ranks](validation/reselection-ranks.csv), [endpoint intervals](comparison/target-specific-intervals.csv). Prior V24–26 shape searches remain known; this is a future-only audit with strong-parent constraints.

[Research index](README.md).
