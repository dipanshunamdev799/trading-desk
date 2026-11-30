# NIFTY V29 — Final conclusions

## Executive Summary

**V29 finds useful same-session risk updating, but no dependable new weekly/monthly directional edge. No model is promoted.** The 12:30 weekly sign update reduces matched Brier from 0.238756 to 0.231289, yet its 21-session block gain interval [−0.006475,+0.021620] includes zero and the valid later-clock native V23 reference is stronger at 0.219187. Monthly clock updates worsen Brier from 0.250000 to 0.269992–0.281625. The 15:00 weekly risk bridge improves RV CRPS 0.026930→0.024103; versus the stronger raw-IV reference, the gain 0.001719 has a 21-session interval [−0.002147,+0.005721]. Monthly 15:00 RV CRPS 0.021846→0.021524 is a 0.000323 gain, below the registered 0.0005 practical threshold. The bridge leaves future-session increments unchanged, so its gains reflect observing today's component. Reliability/abstention does not establish a stable way to identify better forecasts.

**1. Does advancing the information clock improve quality?** For observed-session risk, yes in this fixed prototype; for dependable 5/21 direction, no. It is not a monotonic directional improvement.

**2. Which clock is strongest?** 12:30 is the best registered full weekly sign update against its weaker 08:55 parent, but the gain is uncertain and below the stronger native forecast .15:00 gives the largest fixed-window risk improvement.

**3. Are revisions useful?** Some revisions repair earlier errors, but later does not reliably mean better. Common-event Brier/CRPS attribution and nulls are essential.

**4. How long does directional information last?** No stable half-life is identified. Gap effects partly reflect movement already inside the cumulative target; excludingfirst and incremental curves do not establish a strong transferable edge.

**5. Does direction decay differently from volatility?** The observed current session helps short-horizon risk more clearly than direction. The path update leaves future-session increments unchanged, so it cannot establish persistent new volatility information.

**6. Does confidence predict accuracy?** No qualified general confidence scale is established. Weekly loss-warning gains reverse later; intraday monthly warnings worsen. At 50% the monthly parent’s Brier loss is algebraically constant.

**7. Does disagreement identify unreliable forecasts?** No dependable improvement beyond confidence/width and simple controls is established. Diverse family names do not imply independent errors.

**8. Does selective forecasting find reliable subsets?** The registered chronological selector does not produce consistent improving risk–coverage curves. Nominal and actual retention differ substantially; many lower-coverage sets are worse.

**9. Are 5/21 forecasts coherent?** The saved common Gaussian paths are jointly coherent. Separate sign-projected protected parents and DesignB Gaussian marginals are not demonstrated to belong to that same joint law.

**10. Is there a genuinely new edge?** A carefully attributed exposed-history risk nowcast improvement is worth retaining as research. It is not a dependable directional edge or a qualified replacement for the strongest protected risk parents.

**11. What was disproven?** Within these fixed designs: later-clock directional superiority, confidence/disagreement as a dependable warning, and automatic quality improvement from informational abstention. This does not rule out every possible future method.

**12. What shouldV 30 test?** Use one locked native-parent update and one common-scenario risk bridge on genuinely new completed observations, with exact as-of source custody. Distinguish learning tomorrow from observing today; do not open another broad feature search.

[Registered gate decisions](validation/fixed-rule-verdicts.csv). No new scheduler, operational forecast, panel replacement, model promotion, trade, order or alert was created. Read-only operations is reported separately.

[Research index](README.md).
