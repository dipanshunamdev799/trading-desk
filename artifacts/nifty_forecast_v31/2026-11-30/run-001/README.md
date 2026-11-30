# NIFTY V31 — pure risk asymmetry

**NO CANDIDATE QUALIFIES.** The best selected primary joint-score gain is 0.002896 against its own parent (Gaussian_EGARCH, 1500, C21, mean_sign), versus the pre-registered practical threshold 0.010000. 0 of 16 H1/H2 cells pass every requirement; 0 pass the conditional H3 transfer gate. V30 did change expected arithmetic returns, yet restoring those means retains and increases its Gaussian monthly point gain: the original gain was not solely an indirect mean shift. Fixing the total expected variance budget produces no positive primary joint-score cell. All results remain exposed retrospective research.

1. [Pure risk asymmetry](V31_EXECUTIVE.md)
2. [Prior research and novelty](V31_PRIOR_RESEARCH.md)
3. [Exact V30 asymmetry replay](V31_V30_REPLAY.md)
4. [Expected-return attribution](V31_RETURN_ATTRIBUTION.md)
5. [Mathematical constraint verification](V31_CONSTRAINTS.md)
6. [Fixed total-risk-budget comparison](V31_FIXED_BUDGET.md)
7. [Upside semivariance forecasts](V31_UPVAR.md)
8. [Downside semivariance forecasts](V31_DOWNVAR.md)
9. [Joint upside/downside distribution](V31_JOINT_RISK.md)
10. [Strong eligible parent comparisons](V31_REFRESHED_PARENT.md)
11. [Asymmetry information lifetime](V31_INFORMATION_LIFETIME.md)
12. [Tails and future excursions](V31_TAIL_TRANSFER.md)
13. [Complete model leaderboard](V31_COMPLETE_COMPARISON.md)
14. [Null worlds and robustness](V31_ROBUSTNESS.md)
15. [Prospective verification protocol](V31_PROSPECTIVE.md)
16. [Answers to the twelve research questions](V31_FINAL_CONCLUSIONS.md)
17. [Read-only operational status](V31_OPERATIONS.md)

![Joint-risk gains](figures/joint-gains.png)

## Reproducible evidence

[Mission](MISSION.md) · [registration](registration.json) · [engineering clarification](registration-engineering-clarification.json) · [frozen scales](registration-frozen-scales.csv) · [source inventory](source-inventory.csv) · [fit designs](models/designs.npz) · [all fitted states](models/fitted-states.json) · [scenario parents](parents/) · [all probability weights](laws/) · [law recipes](models/law-recipes.csv.gz) · [all scores](scores/C.csv.gz) · [null worlds](validation/conditional-nulls.csv) · [candidate decision](prospective/frozen-candidate.json) · [completion](completion.json) · [SHA256 manifest](manifest.json).

## Reproduction

Python3.14, numpy/pandas/SciPy; set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, PYTHONDONTWRITEBYTECODE=1. Execute modules under research.nifty_forecast_v31: protocol; parents_replay; fit; evaluate; nulls prepare then nulls; null_states; reflection; summarize; diagnostics; verify parents/guards/numerics/kernels/convergence/definitions; operations; decisions; reports; seal. Existing sealed output rejects writes; reproduce in a separately versioned directory. Code and transitive dependencies are snapshotted. Fixed-parent path hashes and full probability weights determine every law.
