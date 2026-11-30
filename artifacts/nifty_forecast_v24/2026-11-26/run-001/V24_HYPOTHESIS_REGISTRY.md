# V24 — Hypothesis Registry

Registered 10 materially distinct primary hypotheses at 2026-11-26T04:22:06.533173+00:00, before fitting the new law family. The overall number of primary hypotheses remains below 12. Nested representations, fallback controls and diagnostics are counted transparently; they are not represented as independent discoveries.

| id | mechanism | experiment | primary metric | negative controls | budget |
| --- | --- | --- | --- | --- | --- |
| H01 | Causal probability bias | Base rates, beta shrinkage and intercept/slope calibration | Original Brier; CRPS separate | Neutral, unchanged parent, fixed shrinkage; full-sample correction diagnostic only | 10 fixed controls; no hyperparameter optimization |
| H02 | Date-specific resolution | Low-dimensional conditional probability updates | Brier and discrimination | Intercept-only, delayed shape corrections, persistent random and blocked corrections | One family with at most 6 conditional inputs and three fixed controls |
| H03 | Conditional empirical shapes | Mature return/residual shapes under explicit moment or quantile mapping | CRPS; sign Brier separate | Symmetric, Gaussian, Student-t, unconditional, random donor and delayed donor | At most 12 shape mechanisms, two mapping constraints |
| H04 | Sign and magnitude | Separate causal sign mass and eligible magnitude shapes | CRPS and magnitude MAE | V23 sign mass, original conditional magnitudes, IV/GJR anchors | Six complete-law constructions per horizon |
| H05 | Minimum distortion | Sign KL projection and constrained exponential tilting | Brier/CRPS with constraint error | Original law, location shift, fixed mixtures; explicit infeasibility | Three reweighting mechanisms; no fabricated support |
| H06 | Threshold calibration | Monotone event probabilities on fixed and origin-scaled thresholds | Mean threshold Brier and CRPS | Parent and empirical bin-mass shrinkage; two tail/interpolation assumptions | Seven fixed thresholds per horizon; one regularized map |
| H07 | Probability uncertainty | Parameter averaging and conservative shrinkage | Brier and log loss | Fixed shrinkage and intercept-only calibration | 32 block-refitted calibrators at each eligible refit; one uncertainty rule |
| H08 | Horizon calibration | Independent versus shared horizon calibration | Brier on six marginal horizons | Separate horizon fits, neutral and fixed-shape path marginals | 1/3/5/10/15/21 sessions; original 5/21 primary; no independence claim |
| H09 | Complete path calibration | Reweight full OHLC paths by an eligible endpoint sign correction | Endpoint and range CRPS; RV/drawdown/touch separate | Original path weights, half correction and simple endpoint controls | Three fixed path generators; 1024 common-random draws; preserve full recipes and sampled paths |
| H10 | Shape-discovery falsification | Past-only shape selection and sign reweighting under blocked state nulls | Selected Brier gain against parent and causal calibrator | Earlier/later, favorable-block deletion, training-episode deletion, phases and equal complexity random corrections | 39 representative refit/reselection replicates; bounded family, not cumulative V1-V24 adjustment |

The executed primary endpoint family has59 named complete-law constructions on482 original origins, totaling28,438 laws. This includes unchanged/protected references and controls. There are24 conditional-shape/map branches, six sign/magnitude constructions, threshold/bin variants and fixed calibration/uncertainty controls; these counts are nested within the ten primary hypotheses.

The H10 null method and four-shape reselection family were registered in a separate timestamped receipt before null fitting. Its39 synthetic worlds include direct shape selection and coherent sign reweighting, unlike the earlier residual-only nulls. New evidence remained exposed from prior research, so registration means bounded execution discipline, not a pristine preregistered market experiment.

The first normalized-shape implementation and the early weekly-IV engineering mistake are retained explicitly. Numerical corrections were documented, not hidden as successful trials. The rank diagnostic later rounds probabilities at 12 decimals to preserve mathematical ties; this changes only AUC bookkeeping and does not refit forecasts or improve their proper scores.

Evidence: [registration.json](registration.json) · [shape-sign-null-registration.json](shape-sign-null-registration.json) · [shape_mapping_implementation_amendment.json](shape_mapping_implementation_amendment.json) · [implementation_first_pass/probability-cases.csv.gz](implementation_first_pass/probability-cases.csv.gz) · [pipeline/superseded-weekly-bracket-iv-dry-run.json](pipeline/superseded-weekly-bracket-iv-dry-run.json).

All historical results are research-exposed. No table constitutes independent validation or a trading instruction.

[Research index](NIFTY_V24_RESEARCH.md)
