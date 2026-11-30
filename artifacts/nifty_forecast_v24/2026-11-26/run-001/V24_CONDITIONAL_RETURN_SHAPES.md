# V24 — Conditional Return Shapes

Rolling historical shape replacement gives monthly Brier0.212337 and CRPS0.022705. The latter is a slightly better retrospective CRPS point estimate than the V23 sign-reweighted law0.022751. Its gain0.0000467 has a paired and family interval spanning zero; it is not a confirmed improvement.

| model | n | disjoint n | brier | crps | log loss | accuracy | balanced accuracy | auc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parent | 217 | 11 | 0.223819 | 0.023184 | 0.646636 | 0.576037 | 0.615962 | 0.759965 |
| v23_shape | 217 | 11 | 0.210496 | 0.022911 | 0.605351 | 0.709677 | 0.732485 | 0.790035 |
| v23_sign_mass | 217 | 11 | 0.210496 | 0.022751 | 0.605351 | 0.695853 | 0.721355 | 0.790035 |
| shape_expanding_median_idr | 217 | 11 | 0.214079 | 0.023014 | 0.616527 | 0.599078 | 0.635289 | 0.772994 |
| shape_rolling_median_idr | 217 | 11 | 0.212337 | 0.022705 | 0.610079 | 0.622120 | 0.655781 | 0.779034 |
| shape_volatility_normalized_median_idr | 217 | 11 | 0.214424 | 0.022905 | 0.616501 | 0.603687 | 0.639387 | 0.769068 |
| shape_symmetric_median_idr | 217 | 11 | 0.218015 | 0.023202 | 0.629666 | 0.603687 | 0.639387 | 0.769456 |
| shape_gaussian_median_idr | 217 | 11 | 0.220338 | 0.023257 | 0.635094 | 0.603687 | 0.639387 | 0.770233 |
| shape_student_t_median_idr | 217 | 11 | 0.219950 | 0.023151 | 0.634732 | 0.603687 | 0.639387 | 0.769672 |
| shape_random_donors_median_idr | 217 | 11 | 0.217836 | 0.023081 | 0.627226 | 0.603687 | 0.639387 | 0.756342 |
| shape_chronological_residual_median_idr | 217 | 11 | 0.220968 | 0.022721 | 0.631415 | 0.603687 | 0.639387 | 0.761303 |
| shape_state_volatility_median_idr | 217 | 11 | 0.212212 | 0.023008 | 0.611091 | 0.603687 | 0.639387 | 0.775928 |
| shape_state_trend_median_idr | 217 | 11 | 0.214428 | 0.023150 | 0.617047 | 0.603687 | 0.639387 | 0.766091 |
| shape_state_position_median_idr | 217 | 11 | 0.215156 | 0.023080 | 0.620605 | 0.603687 | 0.639387 | 0.764797 |
| shape_state_breadth_median_idr | 217 | 11 | 0.213550 | 0.022991 | 0.614924 | 0.603687 | 0.639387 | 0.772994 |

Twelve fixed mechanisms were evaluated under two constraints: expanding returns, last 126 matured returns, volatility-normalized arithmetic returns, chronological standardized residuals, symmetric returns, Gaussian log shape, Student-t 6 log shape, seeded random85-donor subsets, and one binary conditioning gate each for volatility, trend, positioning and breadth. Conditional donors receive35% mass mixed with 65% unconditional history when at least 30 eligible donors exist. There is no learned gate or combinatorial state partition.

The median/interdecile map is affine in log returns and retains the protected parent’s log median and 10–90 width. The arithmetic mean/variance map retains its first two arithmetic moments. The latter does not preserve median, sign mass or log skew. Mean preservation and quantile preservation answer different questions and must not be pooled as equivalent evidence.

Normalized arithmetic donors use the fixed 1% unit before any log transformation. Its arbitrary unit cancels under the arithmetic affine moment map; it does not cancel exactly under the log-quantile map. That branch is a declared heuristic sensitivity, not a unit-invariant standardized-log-return claim. Degenerate donor support is explicitly rejected when it cannot meet a requested nonzero width/variance.

An initial implementation exponentiated unit-scale standardized values before arithmetic moment mapping and produced artificial skew. The entire first pass, outputs and code snapshot are preserved in implementation_first_pass, excluded from primary ranking, with the numerical amendment recorded before the corrected run. No penalty was retuned after this correction.

| model | gain | paired lower | paired upper | simultaneous lower | simultaneous upper |
| --- | --- | --- | --- | --- | --- |
| shape_rolling_median_idr | 0.000047 | -0.000643 | 0.000628 | -0.000958 | 0.001051 |

Evidence: [shape_mapping_implementation_amendment.json](shape_mapping_implementation_amendment.json) · [probability-laws.npz](probability-laws.npz) · [training-receipts.jsonl.gz](training-receipts.jsonl.gz) · [new-model-ranks.csv](new-model-ranks.csv) · [complete-law-shape-forensics.csv.gz](complete-law-shape-forensics.csv.gz).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
