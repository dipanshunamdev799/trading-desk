# NIFTY V30 — Risk transmission

## Executive Summary

Carrying a newly measured shock through the whole future window does not become useful merely because the target is now future-only. First-session and decaying controls are less damaging in some cells, but no precise shock half-life is identified.

| horizon | parent | clock | model | n | rv_crps | qlike | rv_cover80 | endpoint_crps |
|---|---|---|---|---|---|---|---|---|
| 5 | Gaussian_EGARCH | 1500 | first_only | 263 | 0.026682 | 0.336886 | 0.821293 | 0.010884 |
| 5 | Gaussian_EGARCH | 1500 | fixed_decay | 263 | 0.026675 | 0.343125 | 0.817490 | 0.010889 |
| 5 | Gaussian_EGARCH | 1500 | future_scale | 263 | 0.026970 | 0.373105 | 0.828897 | 0.010900 |
| 5 | Gaussian_EGARCH | 1500 | parent | 263 | 0.026742 | 0.331957 | 0.806084 | 0.010893 |
| 5 | Gaussian_EGARCH | 1500 | past_decay | 263 | 0.026820 | 0.350613 | 0.813688 | 0.010891 |
| 5 | Gaussian_EGARCH | 1815 | first_only | 265 | 0.026717 | 0.344189 | 0.815094 | 0.010853 |
| 5 | Gaussian_EGARCH | 1815 | fixed_decay | 265 | 0.026731 | 0.351978 | 0.822642 | 0.010858 |
| 5 | Gaussian_EGARCH | 1815 | future_scale | 265 | 0.027071 | 0.387861 | 0.807547 | 0.010871 |
| 5 | Gaussian_EGARCH | 1815 | parent | 265 | 0.026754 | 0.337879 | 0.803774 | 0.010859 |
| 5 | Gaussian_EGARCH | 1815 | past_decay | 265 | 0.026901 | 0.360816 | 0.818868 | 0.010861 |
| 5 | raw_IV | 1500 | first_only | 263 | 0.026626 | 0.302197 | 0.806084 | 0.010782 |
| 5 | raw_IV | 1500 | fixed_decay | 263 | 0.026719 | 0.306901 | 0.802281 | 0.010784 |
| 5 | raw_IV | 1500 | future_scale | 263 | 0.027141 | 0.326589 | 0.783270 | 0.010794 |
| 5 | raw_IV | 1500 | parent | 263 | 0.026553 | 0.298038 | 0.813688 | 0.010781 |
| 5 | raw_IV | 1500 | past_decay | 263 | 0.026758 | 0.307820 | 0.798479 | 0.010781 |
| 5 | raw_IV | 1815 | first_only | 265 | 0.026593 | 0.302601 | 0.811321 | 0.010748 |
| 5 | raw_IV | 1815 | fixed_decay | 265 | 0.026691 | 0.307826 | 0.800000 | 0.010751 |
| 5 | raw_IV | 1815 | future_scale | 265 | 0.027122 | 0.329463 | 0.796226 | 0.010761 |
| 5 | raw_IV | 1815 | parent | 265 | 0.026510 | 0.297860 | 0.815094 | 0.010746 |
| 5 | raw_IV | 1815 | past_decay | 265 | 0.026730 | 0.308905 | 0.800000 | 0.010751 |
| 21 | Gaussian_EGARCH | 1500 | first_only | 217 | 0.022496 | 0.179148 | 0.806452 | 0.025064 |
| 21 | Gaussian_EGARCH | 1500 | fixed_decay | 217 | 0.022499 | 0.179996 | 0.806452 | 0.025069 |
| 21 | Gaussian_EGARCH | 1500 | future_scale | 217 | 0.023595 | 0.216866 | 0.797235 | 0.025080 |
| 21 | Gaussian_EGARCH | 1500 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1500 | past_decay | 217 | 0.022498 | 0.179644 | 0.806452 | 0.025062 |
| 21 | Gaussian_EGARCH | 1815 | first_only | 217 | 0.022511 | 0.179325 | 0.801843 | 0.025065 |
| 21 | Gaussian_EGARCH | 1815 | fixed_decay | 217 | 0.022530 | 0.180391 | 0.806452 | 0.025067 |
| 21 | Gaussian_EGARCH | 1815 | future_scale | 217 | 0.023806 | 0.222933 | 0.792627 | 0.025078 |
| 21 | Gaussian_EGARCH | 1815 | parent | 217 | 0.022500 | 0.178417 | 0.797235 | 0.025079 |
| 21 | Gaussian_EGARCH | 1815 | past_decay | 217 | 0.022533 | 0.179839 | 0.806452 | 0.025070 |
| 21 | raw_IV | 1500 | first_only | 217 | 0.030702 | 0.341788 | 0.493088 | 0.025604 |
| 21 | raw_IV | 1500 | fixed_decay | 217 | 0.030715 | 0.343906 | 0.488479 | 0.025606 |
| 21 | raw_IV | 1500 | future_scale | 217 | 0.031306 | 0.394312 | 0.497696 | 0.025623 |
| 21 | raw_IV | 1500 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1500 | past_decay | 217 | 0.030669 | 0.342780 | 0.488479 | 0.025603 |
| 21 | raw_IV | 1815 | first_only | 217 | 0.030712 | 0.341917 | 0.493088 | 0.025604 |
| 21 | raw_IV | 1815 | fixed_decay | 217 | 0.030735 | 0.344179 | 0.488479 | 0.025607 |
| 21 | raw_IV | 1815 | future_scale | 217 | 0.031471 | 0.397423 | 0.506912 | 0.025627 |
| 21 | raw_IV | 1815 | parent | 217 | 0.030694 | 0.339795 | 0.493088 | 0.025610 |
| 21 | raw_IV | 1815 | past_decay | 217 | 0.030681 | 0.342626 | 0.488479 | 0.025605 |

The persistent latent parent process stays unchanged; the bounded new amplitude is separate. Comparisons include no update, persistent amplitude, first-future-session-only, fixed rho 0.5 and a past-only AR coefficient clipped to [0,0.9]. V28 already tested these decay ideas; novelty lies in C-only outcomes and stronger exact parents. Shock inputs distinguish price sign, squared observed move and prefix realized variance. Current breadth, volume or event consensus are not invented. [Fitted states](models/fitted-states.json), [all amplitudes/decays](models/parameters.csv), [overnight/regular covariance decomposition](comparison/overnight-regular-components.csv), [paired intervals](comparison/C-paired-intervals.csv).

[Research index](README.md).
