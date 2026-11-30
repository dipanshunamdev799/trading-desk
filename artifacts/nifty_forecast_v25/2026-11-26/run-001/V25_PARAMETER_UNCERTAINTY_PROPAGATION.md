# V25 — Parameter Uncertainty Propagation

Innovation uncertainty is the conditional distribution of future shocks; latent/external-state uncertainty is simulated state evolution; parameter uncertainty is uncertainty about persistent fitted coefficients; future-feature uncertainty concerns unobserved releases; specification uncertainty compares plausible families; numerical uncertainty comes from a finite scenario sample. None of these terms is interchangeable with independent market validation.

Six origins were fixed at original monthly indices 0,43,86,130,173,216:2025-12-02,2026-02-03,04-09,06-15,08-14,10-16. Four generators use 1,024/4,096/16,384 draws and two seeds, giving 288 horizon laws. Common random numbers pair mechanisms, while separate seeds diagnose numerical sensitivity. More draws improve numerical integration only.

| horizon | model | draws | n | brier | crps | rv_mae | range_crps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | gas_location_scale | 1024 | 12 | 0.254498 | 0.010235 | 0.047144 | 0.006562 |
| 5 | gas_location_scale | 4096 | 12 | 0.250302 | 0.010225 | 0.047206 | 0.006570 |
| 5 | gas_location_scale | 16384 | 12 | 0.249472 | 0.010170 | 0.047056 | 0.006592 |
| 5 | ridge_gjr_student | 1024 | 12 | 0.208569 | 0.009675 | 0.018890 | 0.003801 |
| 5 | ridge_gjr_student | 4096 | 12 | 0.208151 | 0.009699 | 0.018761 | 0.003826 |
| 5 | ridge_gjr_student | 16384 | 12 | 0.205743 | 0.009602 | 0.019061 | 0.003843 |
| 5 | state_fitted_var_gjr | 1024 | 12 | 0.223362 | 0.009842 | 0.020227 | 0.003926 |
| 5 | state_fitted_var_gjr | 4096 | 12 | 0.220646 | 0.009750 | 0.020057 | 0.003902 |
| 5 | state_fitted_var_gjr | 16384 | 12 | 0.220833 | 0.009714 | 0.019838 | 0.003922 |
| 5 | zero_gjr_student | 1024 | 12 | 0.250472 | 0.009501 | 0.019875 | 0.003753 |
| 5 | zero_gjr_student | 4096 | 12 | 0.246643 | 0.009442 | 0.019703 | 0.003777 |
| 5 | zero_gjr_student | 16384 | 12 | 0.246090 | 0.009397 | 0.019917 | 0.003784 |
| 21 | gas_location_scale | 1024 | 12 | 0.244762 | 0.024596 | 0.037453 | 0.023863 |
| 21 | gas_location_scale | 4096 | 12 | 0.250501 | 0.024794 | 0.037479 | 0.023926 |
| 21 | gas_location_scale | 16384 | 12 | 0.250624 | 0.024817 | 0.037173 | 0.023973 |
| 21 | ridge_gjr_student | 1024 | 12 | 0.299014 | 0.026848 | 0.024095 | 0.024290 |
| 21 | ridge_gjr_student | 4096 | 12 | 0.305706 | 0.027015 | 0.023797 | 0.024423 |
| 21 | ridge_gjr_student | 16384 | 12 | 0.305562 | 0.026952 | 0.023838 | 0.024342 |
| 21 | state_fitted_var_gjr | 1024 | 12 | 0.332722 | 0.026370 | 0.022123 | 0.020578 |
| 21 | state_fitted_var_gjr | 4096 | 12 | 0.329607 | 0.026596 | 0.022356 | 0.020761 |
| 21 | state_fitted_var_gjr | 16384 | 12 | 0.333714 | 0.026703 | 0.022237 | 0.020789 |
| 21 | zero_gjr_student | 1024 | 12 | 0.258459 | 0.024771 | 0.025082 | 0.019837 |
| 21 | zero_gjr_student | 4096 | 12 | 0.263492 | 0.024917 | 0.024835 | 0.019826 |
| 21 | zero_gjr_student | 16384 | 12 | 0.264108 | 0.024943 | 0.024947 | 0.019812 |


The primary parameter-mixture arm uses 16 coefficient fits from five-session circular blocks, one coefficient draw held for the entire 21-session path. A separate six-origin experiment refits both coefficients and GJR parameters, filters the current variance through actual past returns only, and uses 1,024 common innovations per parameter vector. Its 16 conditional laws plus their complete-law mixture yield 204 horizon laws. Parameter probability SD across 16 fits is:

| horizon | origins | mean_parameter_probability_sd | maximum_parameter_probability_sd |
| --- | --- | --- | --- |
| 5 | 6 | 0.121148 | 0.218124 |
| 21 | 6 | 0.195189 | 0.361184 |


These six-origin SDs are sensitivity summaries, not estimates of population parameter uncertainty, and should not be equated directly to V24's mean weekly 5.09/monthly 6.04 percentage-point correction uncertainty. Bootstrap draws may be unstable in this short record, but hiding that spread would overstate certainty. Conditional laws, block indices and parameter fits remain available. Mixture weights average distributions; they do not average CRPS values.

[Precision cases/laws](precision/cases.csv.gz) · [Precision recipes](precision/path-recipes.json) · [Parameter states](precision/parameter-states.json) · [Complete parameter laws](precision/parameter-laws.npz) · [Experiment contract](precision/contract.json)

All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.
