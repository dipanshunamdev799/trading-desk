# NIFTY V30 — Fixed, remaining and completely future windows

## Executive Summary

A, B and C are different forecasting problems and have separate leaderboards. Only C establishes predictability of entirely future full sessions.

**A:** original sessions i…i+h−1, including the partly observed current session, with the original close-to-close RV target. **B:** the withheld current mark-to-close interval plus i+1…i+h−1; its first squared return is the unknown segment, not total daily square minus observed square. B retains the original h denominator. The 15:00 source cutoff is 14:59, so B includes one withheld latency minute; C avoids this issue completely. **C:** exactly h full sessions i+1…i+h, with no current-session returns or excursions in the label. The current close reference is unknown intraday but the future return increment is a forecast random variable.

[Complete A/B table](comparison/A-B-complete.csv), [complete C table](comparison/C-complete.csv), [source/target definitions](decomposition/target-definitions.json). B excursion metrics are not fabricated from daily high/low; genuine minute-suffix barriers are evaluated separately on surviving dates. [Survival-conditioned barrier table](comparison/survival-barriers.csv).

[Research index](README.md).
