# V24 — Reproduction And Benchmark Audit

Independently recomputed positive mass, arithmetic mean, Brier and exact weighted CRPS for all 49,062 V23 laws and 27,911 matched-expert laws. The largest proper-score difference is below 2e-16. Recovered5,832 complete benchmark laws with original target dates and clocks; no predecessor research writer was invoked.

The primary historical vintage is January 2025–November 17,2026. All new acquisition after that freeze is stored separately and enters current-data dry-runs or forward settlement only. Primary forecasts are five and 21 cash sessions at the original native09:10 IST clock, with inputs available by 08:55. The 217 monthly and 265 weekly outcomes have already been studied repeatedly.

The custody audit checked480 predecessor file/code records. Fifty-two text records differ only by Git LF/CRLF transport; the normalized text was checked, while binaries remain byte exact. The later verification rechecks the checkout hashes recorded at the start of V24. V1–V2 remain archive provenance where their pre2025 fitted-state boundary is unresolved; their models are not imported into the eligible experiment.

## Correct weekly references

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V22/exact_v14 | 265 | 53 | 0.228529 | 0.010457 | 0.648943 | 0.626415 | 0.636001 | 0.685609 |
| V22/v18_corporate_native | 265 | 53 | 0.223481 | 0.010318 | 0.637789 | 0.641509 | 0.636983 | 0.682952 |
| V22/omit_latest_21_training_origins | 265 | 53 | 0.221693 | 0.010274 | 0.634612 | 0.660377 | 0.660141 | 0.694589 |
| V22/anchor_asymmetry | 265 | 53 | 0.222129 | 0.010167 | 0.635730 | 0.656604 | 0.654972 | 0.689218 |
| V22/secondary_location_beyond_gift | 265 | 53 | 0.220133 | 0.010180 | 0.630806 | 0.652830 | 0.656965 | 0.710037 |
| V23/residual_worst_environment | 265 | 53 | 0.218097 | 0.010116 | 0.626754 | 0.649057 | 0.650006 | 0.703540 |
| parent | 265 | 53 | 0.220248 | 0.010090 | 0.631442 | 0.641509 | 0.640564 | 0.701923 |

V23/protected_direction is the inherited V22 direction reference. The actual best V23 retrospective weekly Brier is residual_worst_environment0.218097; the actual V23 distribution lead is component_location_only CRPS0.010090. Both are retained when assessing new work.

## Correct monthly references

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V22/exact_v14 | 217 | 11 | 0.245042 | 0.024989 | 0.683095 | 0.511521 | 0.502675 | 0.569154 |
| V22/v19_position_native | 217 | 11 | 0.228199 | 0.024010 | 0.647076 | 0.543779 | 0.568637 | 0.683046 |
| V22/smooth5 | 217 | 11 | 0.228602 | 0.023786 | 0.648584 | 0.571429 | 0.603710 | 0.719025 |
| V22/anchor_aggregate_position | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| V22/parent_mixture_foreign_tail | 217 | 11 | 0.223431 | 0.023174 | 0.642855 | 0.580645 | 0.620060 | 0.758326 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.605351 | 0.709677 | 0.732485 | 0.790035 |
| v23_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.790035 |

The protected08:55 IV/GJR and high-budget path references retain their original clocks in copied V23 evidence. New09:10 path comparisons use a separately labelled carried-forward input lane; their native sign adjustment is never represented as available at 08:55.

Evidence: [reproduction-receipt.json](reproduction-receipt.json) · [predecessor-custody.csv](predecessor-custody.csv) · [benchmark-leaderboard.csv](benchmark-leaderboard.csv) · [benchmark-cases.csv.gz](benchmark-cases.csv.gz) · [benchmark-laws.npz](benchmark-laws.npz) · [reproduced-v23-larger-simulation-path-summary.csv](reproduced-v23-larger-simulation-path-summary.csv).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
