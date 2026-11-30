# NIFTY V33 — comprehensive daily market research

**NO NEW CANDIDATE QUALIFIES.** Opening information is useful; forecasting the unknown regular session remains difficult. All results are exposed historical research.

1. [Daily NIFTY research findings](V33_EXECUTIVE.md)
2. [V1–V32 inventory and V33 novelty](V33_PRIOR_NOVELTY.md)
3. [Daily source and feature database](V33_DATABASE.md)
4. [Availability, latency and clock integrity](V33_AVAILABILITY.md)
5. [Moving averages and technical indicators](V33_TECHNICAL.md)
6. [Seven-session GIFT weighting](V33_GIFT_SEVEN.md)
7. [Previous-session closing behavior](V33_PREVIOUS_SESSION.md)
8. [Domestic residual leadership](V33_DOMESTIC.md)
9. [Futures OI and contract volume](V33_FUTURES.md)
10. [Strike-level options intelligence](V33_OPTIONS.md)
11. [International equity information](V33_GLOBAL.md)
12. [Commodities and currencies](V33_COMMODITIES.md)
13. [Dated constituent weights and market breadth](V33_BREADTH.md)
14. [Participant and institutional positioning](V33_PARTICIPANTS.md)
15. [Corporate and event intelligence](V33_CORPORATE.md)
16. [Complementarity and multi-factor models](V33_MULTIFACTOR.md)
17. [D1 opening-gap prediction](V33_OPENING.md)
18. [D2 regular-session direction](V33_REGULAR.md)
19. [D3 full daily direction](V33_DAILY.md)
20. [Return magnitude and probability distributions](V33_DISTRIBUTIONS.md)
21. [D4 unknown remaining session and next full session](V33_REMAINING.md)
22. [D6 volatility and range](V33_RISK.md)
23. [D5 high/low and D7 barriers](V33_BARRIERS.md)
24. [Feature removal, redundancy and falsification](V33_ABLATION.md)
25. [Forecast-clock comparison](V33_CLOCKS.md)
26. [Conditional market states and D8 behavior](V33_STATES.md)
27. [Coherent joint daily scenarios](V33_COHERENCE.md)
28. [Complete model comparison](V33_LEADERBOARD.md)
29. [Selection nulls and falsification](V33_NULLS.md)
30. [Candidate decision and specifications](V33_CANDIDATES.md)
31. [Historical examples and forecast schema](V33_EXAMPLES.md)
32. [Answers to all 23 research questions](V33_CONCLUSIONS.md)

![Clock distinction](figures/clock-direction.png)

[Mission](MISSION.md) · [intakeprotocol](intake-registration.json) · [frozencandidatefamily](candidate-registration.json) · [sourcedatabase](database/) · [laws](laws/) · [jointlaws](scenarios/) · [nulls](nulls/) · [sourcehashes](source-lineage.csv) · [completion](completion.json) · [SHA256manifest](manifest.json).

Reproduction:Python 3.14,single BLAS/OMPthreads,exactpackageversionsinenvironment. json. Run in a NEW outputdirectory with `common.OUT` changed before imports: protocol; database; replay; risk_baselines; development; models core/clocks/groups; evaluate; extras; extras strikes; coverage; scenarios; metric_scope; examples; scope_aliases; evaluate joint; expiry_audit; gift_baselines; synthesis secondary; additional_verify; verify; verify scenario; nulls 0:1/1:34/34:67/67:100; nulls collect; verify null; figures; synthesis custody; synthesis decisions; reports; delivery protocol/schema/prose; readability; delivery links; seal. Preserve the existing root index on a replay. All writers reject a sealedmanifest. Incompletepacking/supportattempts and corrections are preserved and excluded from canonical scores. Do not run old operational modules.
