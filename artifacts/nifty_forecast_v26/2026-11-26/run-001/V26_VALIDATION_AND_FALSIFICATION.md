# V26 — Validation And Falsification

**Finding.** The actual geometry refit/reselection null does not establish incremental path intelligence. The causal range selector improves rangeCRPS by0.000274830 over unconditional joint donors,but33of39null worlds match or exceed that gain,rank0.850. Its normalized-range score worsens by0.000775898,rank0.350; endpoint Brier worsens by0.003296320,rank0.700. The best retrospectively chosen candidate gains0.001003583 on rangeCRPS,rank0.750,and the best normalized-range/efficiency gains each have rank0.200. Volatility-only conditioning achieves the lowest observed candidate rangeCRPS0.017247791,consistent with scale information explaining more than the additional geometry mechanism. These are conditional exposed-history tests,not independent market validation or coverage of every V26 track.

H10 ran the actual conditional historical-path/geometry estimators in the observed world and39 fixed null worlds, on all217 original monthly origins, with512 common scenarios per law. The four candidates are volatility-conditioned joint donors,joint-state donors,Ridge-geometry tilted donors,and independent scale/shape donors. The comparator is unconditional joint donors. A causal selector chooses the lowest past rangeCRPS from at most126 fully matured earlier original forecasts,requires34,and otherwise uses the predefined volatility-conditioned fallback. Original targets,09:10 issue clocks and08:55 feature cutoffs are preserved; a selected law remains a complete already generated path law.

| model | brier | crps | range_crps | normalized_range_crps | efficiency_crps | expansion_brier |
| --- | --- | --- | --- | --- | --- | --- |
| causal_range_selector | 0.312936018 | 0.027202467 | 0.017976544 | 0.245493866 | 0.100643437 | 0.276253924 |
| geometry_tilt | 0.308417694 | 0.026825532 | 0.017905994 | 0.240990571 | 0.099609984 | 0.274265518 |
| independent_scale_shape | 0.308606987 | 0.026746258 | 0.018063243 | 0.244102797 | 0.100452737 | 0.275982975 |
| joint_joint | 0.308606987 | 0.026854346 | 0.018008425 | 0.244102797 | 0.100452737 | 0.275341596 |
| unconditional_joint | 0.309639698 | 0.027051171 | 0.018251374 | 0.244717968 | 0.100780839 | 0.280402434 |
| volatility_joint | 0.314600000 | 0.027297622 | 0.017247791 | 0.245014701 | 0.100635608 | 0.276184873 |

| statistic | observed | null_count_at_least_observed | rank_fraction |
| --- | --- | --- | --- |
| selected_brier_gain | -0.003296320 | 27 | 0.700000000 |
| best_brier_gain | 0.001222004 | 24 | 0.625000000 |
| selected_crps_gain | -0.000151296 | 29 | 0.750000000 |
| best_crps_gain | 0.000304913 | 26 | 0.675000000 |
| selected_range_crps_gain | 0.000274830 | 33 | 0.850000000 |
| best_range_crps_gain | 0.001003583 | 29 | 0.750000000 |
| selected_normalized_range_crps_gain | -0.000775898 | 13 | 0.350000000 |
| best_normalized_range_crps_gain | 0.003727397 | 7 | 0.200000000 |
| selected_efficiency_crps_gain | 0.000137403 | 13 | 0.350000000 |
| best_efficiency_crps_gain | 0.001170855 | 7 | 0.200000000 |
| selected_rv_crps_gain | 0.000695779 | 35 | 0.900000000 |
| best_rv_crps_gain | 0.002117434 | 28 | 0.725000000 |
| selected_drawdown_crps_gain | -0.000030845 | 36 | 0.925000000 |
| best_drawdown_crps_gain | 0.000379892 | 29 | 0.750000000 |
| selected_expansion_brier_gain | 0.004148510 | 32 | 0.825000000 |
| best_expansion_brier_gain | 0.006136916 | 32 | 0.825000000 |

The null reorders complete daily localized OHLC increments in contiguous21-session blocks after the first21 sessions, then rebuilds a globally consistent price tape and every overlapping horizon label. Intraday high/low geometry stays attached to its own daily return; no unavailable intrabar ordering is inferred. Each world recomputes its own prior momentum5/21,directional efficiency21,variance concentration21,trailingRMS andIV/RMS ratio. All origin-only kernel transformations and Ridge geometry targets/coefficients are refitted. The observed world uses the untouched original dataset,avoiding false differences from counterfactual reconstruction rounding. The original exogenous positioning,corporate,breadth,IV anddatedcontribution tapes remain conditioning variables,so this tests timing/alignment and bounded geometry selection conditional on those tapes,not a fully simulated economic market or every parameter family. Blocks preserve local within-block daily dependence; block boundaries deliberately disrupt longer alignment. Thirty-nine nulls provide rank resolution0.025,and separate metric ranks are not a joint correction across all objectives or cumulativeV1–V26 research.

The archive retains43,400 distinct complete joint laws and52,080 score rows including the selector. Seven exact finite512-atom scalar projections are stored per law; uniform weights and full-OHLC hash recipes retain the joint coupling. The selector does not create a new independent forecast episode. 30 unmatured-label/future-state poisoning and exact-copy path tests passed,and60 complete supports were reconstructed with byte-identical OHLC hashes and scalar arrays. Original state-volatility corrections fromV25 remain intact; these donor geometry laws do not revert to the withdrawn GJR-sigma feature substitution.

The geometry-informed endpoint stackers,scheduled interactions,VAR mechanism ablations andparameter uncertainty models are outside this four-family null. Their paired exposed-history scores do not acquire H10 coverage by association. Main research comparisons separately preserve all265 weekly/217monthly origins,the173/92 and141/76 cohorts,all5/21 disjoint phases,proper scores,calibration and21/42-block family intervals. Independent arithmetic/formula checks are in the reviewer receipt. More simulation draws or null worlds do not supply new independent market history.

[Registration](falsification/registration.json) · [Observed scores](falsification/observed-summary.csv) · [Null ranks](falsification/ranks.csv) · [All world summaries](falsification/world-statistics.csv) · [Future/copy sentinels](falsification/invariance-tests.json) · [Full-support replays](falsification/replay-tests.json) · [Custody](falsification/receipt.json).

Independent review checked21,128complete endpoint laws and22,956,032atoms across the primary,stack,scheduled,ablation andparameter books,maximum independentCDF/mass/score discrepancy4.71×10⁻¹⁵. It separately checked all43,400H10joint laws through303,800scalar CRPS projections,maximum discrepancy1.11×10⁻¹⁵,and all8,680causal selector identities/maturity gates. All906finite official paths passed separate loop-based geometry calculations;216complete-path future/copy tests cover both horizons andall12donor controls;90primary joint supports andtheir nonuniform weighted risk projections were independently reconstructed. These checks establish implementation consistency,not forecast skill. [Independent review](validation/independent-review.json) · [All-observed geometry coverage](database/all-observed-geometry-contract.json).
