# NIFTY V30 — conditional distributions and completely future risk

**V30 does not establish a qualified new forecast of completely future NIFTY risk.** V29’s large fixed-window gain is overwhelmingly explained by incorporating the already observed current-session return. Once today is removed, the main learned scale and term updates worsen the protected-parent forecasts. Small implied-risk and asymmetric-variation gains remain exploratory; the asymmetric update improves upside variation while worsening downside variation. No model is promoted and no operational forecast is issued.

1. [Executive research report](V30_EXECUTIVE.md)
2. [Prior research and novelty](V30_PRIOR_RESEARCH.md)
3. [V29 improvement decomposition](V30_V29_DECOMPOSITION.md)
4. [Fixed, remaining and completely future windows](V30_THREE_PROBLEMS.md)
5. [Protected-parent updates](V30_PROTECTED_PARENTS.md)
6. [Volatility term structure](V30_TERM_STRUCTURE.md)
7. [Risk transmission](V30_TRANSMISSION.md)
8. [Implied versus realized risk](V30_IMPLIED_REALIZED.md)
9. [Downside and upside risk](V30_ASYMMETRY.md)
10. [Conditional distribution shape](V30_SHAPE.md)
11. [Risk without direction](V30_DIRECTION_NEUTRAL.md)
12. [Complete model comparison](V30_COMPLETE_COMPARISON.md)
13. [Nulls and falsification](V30_NULL_AND_FALSIFICATION.md)
14. [New-origin verification protocol](V30_NEW_ORIGIN_PROTOCOL.md)
15. [Final research conclusions](V30_FINAL_CONCLUSIONS.md)
16. [Read-only operational status](V30_OPERATIONAL_STATUS.md)

![Future-risk comparison](figures/future-risk.png)

## Reproducible evidence

[Mission](MISSION.md) · [six-hypothesis registration](registration.json) · [shared-path training clarification](registration-clarification-before-fitting.json) · [source inventory](source-inventory.csv) · [original populations](database/original-populations.csv) · [clock snapshots](database/clock-snapshots.csv.gz) · [exact parent recipes](parents/receipts.csv) · [fitted states](models/fitted-states.json) · [all future laws/scores](scores/future-C.csv.gz) · [RV atoms and weights](laws/rv.npz) · [law index](laws/rv-index.csv.gz) · [all path reconstruction recipes](models/path-recipes.csv.gz) · [full parent paths](parents/) · [full H1 future paths](paths-H1/) · [null ranks](validation/reselection-ranks.csv) · [all gates](validation/fixed-rule-verdicts.csv) · [candidate decision](prospective/frozen-candidate.json) · [completion](completion.json) · [SHA256 manifest](manifest.json).

Primary data remain 2025-01-01–2026-11-17. No post-freeze observation enters a fit. All original 265/217 evaluation origins are preserved; clock eligibility is reported explicitly. Risk-only updates preserve primary parent sign probabilities; H6 also preserves arithmetic means. Intrabar ordering, genuine intraday options, volume/VWAP and contemporaneous receipt vintages are not fabricated.

## Execution

Use `C:\Python3\python.exe -X utf8 -W ignore -m research.nifty_forecast_v30.<module>` with OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and PYTHONDONTWRITEBYTECODE=1. Order: protocol; database; models; evaluate; suffix; fresh_control; summarize; nulls (disjoint world ranges, then collect); target_nulls (disjoint world ranges, then collect); verify numerics/guards; geometry; components; term_controls; legacy_controls; calibration; operations; decisions; reports; seal. Code and transitive dependencies are snapshotted. Writers reject a sealed run; reproduce in a separately versioned output directory.
