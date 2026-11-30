# V24 — Minimum Distortion Distribution Correction

The sign-only information projection rescales existing positive and negative atom weights to the desired unconditional sign masses while keeping zero mass and each conditional magnitude law unchanged. This is the minimum relative-entropy distortion on that support under the sign constraint. It generally changes the arithmetic mean and variance.

The second projection adds preservation of the original arithmetic mean. Within each sign it exponentially tilts weights by a common return multiplier and solves one root. A requested mean must lie in the sign-weighted convex hull. Missing signs, excessive positive mass with a zero atom, a degenerate donor or a failed finite bracket are explicit infeasibilities with a labelled unchanged fallback; no support is fabricated.

| horizon | status | n | maximum mean change | maximum sign error |
| --- | --- | --- | --- | --- |
| 5 | exact feasible sign plus arithmetic-mean I-projection | 265 | 0.000000 | 0.000000 |
| 21 | exact feasible sign plus arithmetic-mean I-projection | 217 | 0.000000 | 0.000000 |

| model | brier | crps | mae | magnitude mae | tail down brier | tail up brier |
| --- | --- | --- | --- | --- | --- | --- |
| parent | 0.223819 | 0.023184 | 0.029737 | 0.021243 | 0.124501 | 0.068095 |
| calibration_intercept | 0.223708 | 0.023086 | 0.029822 | 0.021281 | 0.123258 | 0.069648 |
| minimum_distortion_sign_mean | 0.223708 | 0.023282 | 0.029737 | 0.021194 | 0.125883 | 0.067966 |
| half_intercept_corrected_law | 0.221931 | 0.023083 | 0.029667 | 0.021258 | 0.123849 | 0.068824 |
| location_error_correction | 0.217693 | 0.022849 | 0.029492 | 0.021544 | 0.124732 | 0.069826 |

The full projection is compared with a fixed half-corrected law mixture and a bounded chronological location-error shift. No retrospective mixture share is fitted. The full per-case constraint table reports requested and achieved probabilities and actual mean changes; the summary counts include early unchanged calibration fallbacks and do not turn them into active learned fits.

Evidence: [constraint-feasibility.csv](constraint-feasibility.csv) · [contract-test-results.txt](contract-test-results.txt) · [probability-cases.csv.gz](probability-cases.csv.gz) · [probability-laws.npz](probability-laws.npz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
