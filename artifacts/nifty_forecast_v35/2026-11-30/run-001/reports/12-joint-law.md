# NIFTY V35 — Coherent future-price distributions

A joint law is a collection of valid future price paths from which close, high, low, range, variance and drawdown are all derived. V35 retains each HAR donor's cash endpoint and its separate official-close reconciliation, then changes the bridge around the cash endpoint. Five predeclared bridge factors are **0.8, 0.9, 1.0, 1.1, 1.2**. High/low envelopes are projected around adjacent closes. Nonnegative QV is calculated from the resulting increments, never assigned inconsistently to a path.

The registered H3 predicts a bounded factor from past-known volatility, compression, technical and context inputs. It scores arithmetic-range CRPS **0.000947329**, worse than original HAR **0.000929189** and the strongest eligible static bridge 1.2 **0.000894924**. Its strongest-parent gain **−0.000052405** fails the frozen minimum **0.000013720**. The observed static bridge improvement can reflect path construction/calibration, and must not be called new source information.

| model | target | crps | mean_ae | cover80 | cover90 | width90 | qlike |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V34_HAR | drawdown | 0.000799 | 0.001093 | 0.825810 | 0.920718 | 0.004476 | — |
| V34_HAR | high | 0.000871 | 0.001210 | 0.769676 | 0.882812 | 0.004481 | — |
| V34_HAR | low | 0.000893 | 0.001251 | 0.771412 | 0.871238 | 0.004560 | — |
| V34_HAR | range | 0.000929 | 0.001208 | 0.853299 | 0.932581 | 0.005252 | — |
| V34_HAR | true_upward | 0.000871 | 0.001210 | 0.769676 | 0.882812 | 0.004481 | — |
| V34_HAR | variance | 2.8383e-06 | 3.47133e-06 | 0.895833 | 0.961227 | 0.000019 | 0.219560 |
| bridge_0.8 | drawdown | 0.000869 | 0.001098 | 0.807870 | 0.901620 | 0.004072 | — |
| bridge_0.8 | high | 0.000905 | 0.001201 | 0.760417 | 0.886574 | 0.004139 | — |
| bridge_0.8 | low | 0.000918 | 0.001237 | 0.766782 | 0.871817 | 0.004244 | — |
| bridge_0.8 | range | 0.001044 | 0.001272 | 0.806713 | 0.910012 | 0.004779 | — |
| bridge_0.8 | true_upward | 0.000905 | 0.001201 | 0.760417 | 0.886574 | 0.004139 | — |
| bridge_0.8 | variance | 3.68741e-06 | 4.04883e-06 | 0.732350 | 0.879340 | 0.000012 | 0.386128 |
| bridge_1.2 | drawdown | 0.000796 | 0.001180 | 0.797743 | 0.906829 | 0.004905 | — |
| bridge_1.2 | high | 0.000860 | 0.001246 | 0.763600 | 0.872975 | 0.004835 | — |
| bridge_1.2 | low | 0.000890 | 0.001292 | 0.769387 | 0.872685 | 0.004931 | — |
| bridge_1.2 | range | 0.000895 | 0.001276 | 0.849537 | 0.932292 | 0.005825 | — |
| bridge_1.2 | true_upward | 0.000860 | 0.001246 | 0.763600 | 0.872975 | 0.004835 | — |
| bridge_1.2 | variance | 2.85539e-06 | 4.95168e-06 | 0.899306 | 0.961227 | 0.000027 | 0.242900 |
| conditional_shape | drawdown | 0.000812 | 0.001092 | 0.822917 | 0.918403 | 0.004400 | — |
| conditional_shape | high | 0.000874 | 0.001205 | 0.765336 | 0.887442 | 0.004408 | — |
| conditional_shape | low | 0.000900 | 0.001249 | 0.767650 | 0.870370 | 0.004504 | — |
| conditional_shape | range | 0.000947 | 0.001214 | 0.848380 | 0.932002 | 0.005170 | — |
| conditional_shape | true_upward | 0.000874 | 0.001205 | 0.765336 | 0.887442 | 0.004408 | — |
| conditional_shape | variance | 3.01363e-06 | 3.55542e-06 | 0.874421 | 0.946759 | 0.000017 | 0.222605 |

`true_upward` is max future high/initial−1, which equals the initial-relative high functional because the initial reference is included. It is not trough-to-peak `runup_log`. Close-grid drawdown is scored in arithmetic drawdown units; both log DD and OHLC lower/upper envelopes are separately saved. The envelopes include the fact that the final close follows every cash high. Within a minute the high/low order is unknown and remains bounded rather than invented.

Every bridge factor preserves each endpoint, hence parent p(up) and **E arithmetic return** exactly. Every timing allocation also preserves each scenario's total cash QV. The sign-neutral diagnostic instead mixes original paths with arithmetic price reflection, intentionally making E arithmetic return zero; it is a separate diagnostic and not mislabeled parent-preserving. The secondary enhanced-risk bridge and coherent variance-spread controls retain endpoints but may change individual scenario variance; spread controls preserve the mean variance.

All profiles, recipes, atoms, examples and geometry checks are inspectable. Resolution 64/128/256 is a genuine past-donor sensitivity check on 32 cases, not a claim that every tail has converged. No static or conditional transform has demonstrated qualification across all range, high, low, drawdown, variance, calibration and selection gates.

[bridge-curves.npz](../laws/bridge-curves.npz) · [bridge-recipes.json](../laws/bridge-recipes.json) · [selected-shape-functionals.npz](../laws/selected-shape-functionals.npz) · [timing-functionals.npz](../laws/timing-functionals.npz) · [timing-recipes.json](../laws/timing-recipes.json) · [bridge-coherence.csv.gz](../audit/bridge-coherence.csv.gz) · [timing-path-coherence.csv.gz](../audit/timing-path-coherence.csv.gz) · [convergence-differences.csv](../evidence/convergence-differences.csv) · [drawdown-envelope-clarification.json](../audit/drawdown-envelope-clarification.json)

All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.

[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)
