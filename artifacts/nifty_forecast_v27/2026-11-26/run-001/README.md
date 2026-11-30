# NIFTY V27 — high-frequency realized-risk research

**Better measurement of today's intraday risk did not produce better forecasts of the protected future close-to-close volatility.** On the original monthly target, every high-frequency HAR and Realized GARCH/EGARCH candidate trails the exposed V26 Gaussian EGARCH. The useful new information is narrower: pre-open GIFT gap information for the next session's overnight variance, and first-hour variation for the same session's remaining variance. Retrospective evidence remains separate from genuine operational issuance.

1. [V27 — Operational Status](V27_OPERATIONAL_STATUS.md)
2. [V27 — Forward Research Ledger](V27_FORWARD_RESEARCH_LEDGER.md)
3. [V27 — Reproduction And Benchmarks](V27_REPRODUCTION_AND_BENCHMARKS.md)
4. [V27 — High Frequency Risk Database](V27_HIGH_FREQUENCY_RISK_DATABASE.md)
5. [V27 — Realized Volatility Measurement](V27_REALIZED_VOLATILITY_MEASUREMENT.md)
6. [V27 — Overnight And Intraday Risk Decomposition](V27_OVERNIGHT_AND_INTRADAY_RISK_DECOMPOSITION.md)
7. [V27 — Intraday Volatility Concentration](V27_INTRADAY_VOLATILITY_CONCENTRATION.md)
8. [V27 — Continuous And Jump Sensitive Risk](V27_CONTINUOUS_AND_JUMP_SENSITIVE_RISK.md)
9. [V27 — High Frequency Volatility Models](V27_HIGH_FREQUENCY_VOLATILITY_MODELS.md)
10. [V27 — Gaussian Egarch Forensics](V27_GAUSSIAN_EGARCH_FORENSICS.md)
11. [V27 — Realized Risk Distributions](V27_REALIZED_RISK_DISTRIBUTIONS.md)
12. [V27 — Asymmetric Risk And Directional Intelligence](V27_ASYMMETRIC_RISK_AND_DIRECTIONAL_INTELLIGENCE.md)
13. [V27 — High Frequency Informed Market Paths](V27_HIGH_FREQUENCY_INFORMED_MARKET_PATHS.md)
14. [V27 — Validation And Falsification](V27_VALIDATION_AND_FALSIFICATION.md)
15. [V27 — Complete Model Comparison](V27_COMPLETE_MODEL_COMPARISON.md)
16. [V27 — Final Research Conclusions](V27_FINAL_RESEARCH_CONCLUSIONS.md)
17. [V27 — Next Experiments](V27_NEXT_EXPERIMENTS.md)

[Registration (12 hypotheses, written before experiments)](registration.json) · [Realized-measure database](database/daily-realized-measures.csv) · [Risk leaderboard](validation/risk-leaderboard.csv) · [Paired intervals](validation/risk-paired-intervals.csv) · [Placebo ranks](validation/placebo-ranks.csv) · [Operational status](operations/status.json) · [Staged candidate spec](operations/staged-gaussian-egarch-candidate.json)

![Volatility signature and intraday profile](figures/signature-and-profile.png)

![Monthly risk leaderboard](figures/risk-leaderboard-h21.png)

![EGARCH factorial](figures/egarch-factorial.png)

[Code snapshot](code_snapshot/) · [SHA-256 manifest](manifest.json) · Data: 2025-01-01 to 2026-11-17 only; no pre-2025 data, no 2027 target, no orders.
