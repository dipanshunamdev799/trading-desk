# V27 — Next Experiments

Ranked by expected information per unit of exposure. Each should be registered before it is scored.

1. **Prospective GIFT overnight-variance forecast (daily, December 2026).** It is issued 08:55–09:10 and scored at the 09:15 open, with the opening law and the variance law kept separate. It is the only V27 signal with a large effect and a daily resolution, so about 20 genuine December outcomes are informative.
2. **Persistent-component EGARCH.** Add a realized measurement only to the persistent intraday component (e.g. a two-component log-variance with a fast overnight factor that decays within one to two sessions and a slow intraday/EGARCH factor). This directly tests the V27 mechanism: HF state is harmful when it carries transient gap shocks.
3. **Overnight-jump mixture for close-to-close laws.** Model gap variance as GIFT-conditioned with heavy tails, and regular-session variance via EGARCH/HAR. Simulate jointly with the observed negative cross-correlation (−0.10).
4. **HAR bias/overconfidence repair.** Use prequential (not in-sample) residual laws, a regime-robust intercept and a horizon-matched target (e.g. HAR on 21-session sums). Then retest the 50/50 Gaussian-EGARCH pool, the only HF-including family near the leader.
5. **Leverage ablation follow-up.** The no-leverage Gaussian EGARCH looked slightly better monthly. Register it against the staged candidate prospectively rather than tuning further on exposed history.
6. **Valid parameter-uncertainty representation.** Use a stationary bootstrap with long expected blocks (≥ 42 sessions) or a likelihood-based posterior, since the 5-session block bootstrap biases persistence down.
7. **Intraday same-session products.** Formalize the 10:15 remaining-session RV forecast as a separate prospective research target with its own same-clock parent.
8. **Operational repairs deferred from V27:** V23 worst-environment weekly state reproduction, V24 rolling-shape production, new-day GIFT continuation and VAR production. Do not substitute approximations under the original identifiers.

Constraints remain: 2025–2026 data only, no 2027 targets, no orders, and genuine prospective issues kept separate from retrospective scores.
