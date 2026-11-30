# NIFTY V32 — distribution calibration

**NO CANDIDATE QUALIFIES.** Static calibration can approximate the favorable V31 marginal RV point result, but that does not reproduce a coherent joint-law improvement. Mean-preserving dispersion correction helps monthly raw IV relative to itself while it remains behind Gaussian. The largest marginal RV point gain is 0.001277 (raw_IV, 1815, C21, B2_monthly); 0/72 primary cells pass every requirement. All results are exposed retrospective research.

1. [Distribution calibration and future volatility uncertainty](V32_EXECUTIVE.md)
2. [Prior calibration experiments and novelty](V32_PRIOR.md)
3. [Exact protected-parent replay](V32_REPLAY.md)
4. [Systematic forecast error autopsy](V32_AUTOPSY.md)
5. [Frozen and periodically refitted static calibration](V32_STATIC.md)
6. [Can total-risk correction reproduce V31?](V32_ATTRIBUTION.md)
7. [Variance level versus predictive uncertainty](V32_DISPERSION.md)
8. [Parameter, state and donor uncertainty](V32_UNCERTAINTY.md)
9. [Does conditional information beat static calibration?](V32_CONDITIONAL.md)
10. [Joint scenario coherence and risk-only constraints](V32_COHERENCE.md)
11. [Scenario convergence and refitting sensitivity](V32_CONVERGENCE.md)
12. [Complete calibration leaderboard](V32_LEADERBOARD.md)
13. [Calibration nulls and falsification](V32_NULLS.md)
14. [Answers to the twelve research questions](V32_CONCLUSIONS.md)
15. [Read-only operational status](V32_OPERATIONS.md)

![Static calibration](figures/static.png)

[Mission](MISSION.md) · [registration](registration.json) · [side scales retained fromV31](../../../nifty_forecast_v31/2026-11-30/run-001/registration-frozen-scales.csv) · [source inventory](source-inventory.csv) · [exact1024atoms](parents/) · [nested8192atoms](highres/) · [exact marginal laws](marginal-laws/) · [marginal law index](models/marginal-law-index.csv.gz) · [static joint weights](laws-static/) · [conditional weights](laws-conditional/) · [candidate decision](candidate.json) · [completion](completion.json) · [SHA256 manifest](manifest.json).

Reproduce in a new output directory with Python3.14 and single BLAS/OMP threads. Module order: protocol; database; autopsy; database high; models; evaluate; models conditional; evaluate conditional; evaluate high; evaluate conditional high; attribution; uncertainty; verify guards/numerics/refit_resolution; streams; nulls disjoint0:33/33:66/66:99 then collect; joint_nulls; store_laws; summarize; verify high_audit; operations; decisions; reports; seal. Data and parent recipes are frozen retrospective sources; full OHLC can be regenerated using database.generate with original protected parameters/donors. Sealed writers reject mutations.
