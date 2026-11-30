# V25 — Multi Session Distribution Generation

For every original origin, each simulation draws 21 daily returns, generates that day's open/close and high/low excursions, updates conditional volatility/location/external states from simulated information, and repeats. Cumulative arithmetic return is exp(sum daily log returns)−1. The first five sessions of the exact same 21-session support produce the weekly law; session 21 produces the monthly law. A cumulative horizon sum and a separate target-horizon marginal fit are not substituted for this joint construction.

| model | location | scale | innovation | transition |
| --- | --- | --- | --- | --- |
| zero_fixed_gaussian | zero | fixed | normal | hold |
| zero_fixed_student | zero | fixed | student | hold |
| zero_garch_student | zero | garch | student | hold |
| zero_gjr_student | zero | gjr | student | hold |
| zero_egarch_student | zero | egarch | student | hold |
| zero_iv_student | zero | iv | student | hold |
| zero_iv_gjr_mix | zero | iv_gjr | student | hold |
| ridge_fixed_gaussian | ridge | fixed | normal | hold |
| ridge_gjr_student | ridge | gjr | student | hold |
| ridge_decay5_gjr | decay | gjr | student | hold |
| historical_drift_gjr | history | gjr | student | hold |
| filtered_location_gjr | filtered | gjr | student | hold |
| gas_location | gas_location | gas_location | student | hold |
| gas_scale_zero | zero | gas_scale | student | hold |
| gas_location_scale | gas_joint | gas_joint | student | hold |
| zero_gjr_empirical | zero | gjr | empirical | hold |
| ridge_gjr_empirical | ridge | gjr | empirical | hold |
| ridge_gjr_symmetric | ridge | gjr | symmetric | hold |
| ridge_gjr_skew_student | ridge | gjr | skew_student | hold |
| state_persistence_gjr | state | gjr | joint | hold |
| state_mean_revert_gjr | state | gjr | joint | zero |
| state_fitted_var_gjr | state | gjr | joint | estimated |
| state_reversed_gjr | state | gjr | joint | reversed |
| state_random_gjr | random | gjr | student | random |
| parameter_mixture_gjr | bootstrap | gjr | student | hold |


There are 25 recursive/static/control specifications: the 24 H06 mechanisms plus the H09 parameter-mixture experiment. Five direct heads and three fixed 75% direct/25% daily complete-law mixtures give 33 primary candidate laws per original origin, **15,906 endpoint laws**. There are 265 unique origins, each using 1,024 common scenarios per specification. Joint prefixes at 1/3/5/10/15/21 and six disjoint segments are scored on the 217 shared monthly origins (**32,550 marginal cases and 32,550 segment cases**). First-day GIFT information is excluded from the main six-input head and studied separately by the late initial-gap control; future GIFT/participant/corporate/global observations are never inserted.

The four saved generators retain all 265×1,024×21×4 float 32 cumulative-log OHLC marks. Every other generator has a deterministic full-support recipe with seed, origin, training indices, specification and SHA-256 of all path bytes, reconstructible from the saved preparation and source snapshot. Complete endpoint atoms/weights are retained for every primary law. Score calculations convert saved float 32 support to float 64. Daily log returns are bounded±0.5; variance-state bounds and every clipping hit are recorded, so extreme Monte Carlo outcomes are not silently discarded.

OHLC gaps and excursions use training-only official daily candle residual donors. Conditional opening-gap beta is bounded[−0.5,1.5]; high/low always enclose open and close. Residual gap donors are not forced to have zero finite-sample mean, so the construction is an approximation to conditional intraday shape. Daily OHLC cannot establish intrabar ordering. No scenario is labeled a realized future path.

[Registered hypotheses](registration.json) · [Complete laws](primary/laws.npz) · [Case keys and metrics](primary/cases.csv.gz) · [Fitted states](models/fitted-states.json.gz) · [Source database](database/daily-innovations.sqlite) · [Full-support contract](paths/contract.json) · [Every recipe](paths/recipes.json.gz) · [Path dates](paths/index.csv)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
