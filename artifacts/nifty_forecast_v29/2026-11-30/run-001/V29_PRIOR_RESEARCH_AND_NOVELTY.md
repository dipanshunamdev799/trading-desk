# NIFTY V29 — Prior research and novelty

## Executive Summary

V29 audits clock/reliability experiments that already existed and adds targeted attribution. None of the original protected native 09:10 laws is relabeled as 08:55.

| id | question | novelty | parent |
|---|---|---|---|
| H01 | Does newly completed price information improve a fixed endpoint law? | V17 already tested 09:25/10:20; new attribution uses common price numeraire and exact no-update rebasing | Exact V23 preauction protected_direction law, never relabel native 09:10 as 08:55; native protected laws compared after 09:10 |
| H02 | Does the opening gap lead to continuation or reversal? | Gap models existedV 17/V19; new fixed incremental lifetime and chronological state audit | Identical price/SD-only baseline; exact 248 GIFT opening audit separately |
| H03 | Do direction and risk information have different lifetimes? | V25 daily aggregation/V28 risk curves are known; new direction curves and exclusion/clock contrasts | Matched controls using prior return, trailingSD, prior 5 return; no protected-parent victory inferred from auxiliary scores |
| H04 | Do adjacent-clock revisions contain incremental information? | Forecast overlays existed; V29 new adjacent-clock same-event revision attribution | Previousclock law carried unchanged in endpoint-price units and rebased to new mark |
| H05 | Can uncertainty predict errors beyond probability near 50%? | V9/V23/V24 error warnings and confidence tests are replay context; new clock-disagreement addition | Confidence/width-only error predictor |
| H06 | Does meaningful family diversity improve reliability or pooling? | Pooling itself is replayV 11–V14/V23; only interaction with revision/reliability is new | Exact preauction protected_direction; native stronger reference separately |
| H07 | Does chronological informational selection retain more reliable cases? | Earlier gating/selective warnings existed; new clock-conditional risk-coverage audit, no trading gate | Same-clock all forecasts and matched confidence-only selection; report actual coverage |
| H08 | Are updated multihorizon laws coherent and risk revisions useful? | V17 unknown-suffix paths andV 27 first-hour risk are known; new four-clock common-scenario coherence audit | Exact unchanged Gaussian EGARCH, weekly rawIV, monthly Student/GJR; no pooled independent endpoint law called a joint law |

## Exact clock-specific parent replay

| horizon | clock | model | n | brier | crps | max_replay_error |
|---|---|---|---|---|---|---|
| 5 | previous_1700 | V23 archived protected_direction | 263 | 0.239416 | 0.010698 | 0.000000 |
| 5 | preauction_0855 | V23 archived protected_direction | 265 | 0.238113 | 0.010309 | 0.000000 |
| 5 | native_0910 | V23 native direction winner | 265 | 0.218097 | 0.010116 | 0.000000 |
| 21 | previous_1700 | V23 archived protected_direction | 216 | 0.250000 | 0.025642 | 0.000000 |
| 21 | preauction_0855 | V23 archived protected_direction | 217 | 0.250000 | 0.025543 | 0.000000 |
| 21 | native_0910 | V23 native direction winner | 217 | 0.210496 | 0.022751 | 0.000000 |

The quoted weekly 0.218097/monthly 0.210496 winners are native 09:10. The archived 08:55 direction parents score 0.238113/0.250000 and have CRPS 0.010309/0.025543. The previous 17:00 parents score 0.239416/0.250000 on 263/216 dates. Their differences concern both architecture and clock; comparing them alone is not clean causal attribution to information arrival.

The opening-gap reference is reproduced on 248 origins, at 08:55, Brier 0.100841 and accuracy 88.7097%. Its target is that session’s official opening gap, not a 5/21-session return. [Exact opening rows](audit/opening-exact-replay.csv), [receipt](audit/opening-replay-receipt.json). V27’s first-hour 10:15 remaining-session QLIKE 0.172173→0.152977 on 268 cases is prior evidence; V29’s 10:20 exercise is not a first discovery of opening risk information.

Relevant sources: [V17 post-open code](../../../../research/nifty_forecast_v17/postrisk.py), [V19 source-clock audit](../../../nifty_forecast_v19/2026-11-25/run-001/V19_REPRODUCTION_AND_BASELINES.md), [V23 disagreement](../../../nifty_forecast_v23/2026-11-26/run-001/V23_MODEL_UNCERTAINTY_AND_DISAGREEMENT.md), [V24 calibration](../../../nifty_forecast_v24/2026-11-26/run-001/V24_CAUSAL_PROBABILITY_CALIBRATION.md), [V25 record](../../../nifty_forecast_v25/2026-11-26/run-001/README.md), [V26 record](../../../nifty_forecast_v26/2026-11-26/run-001/README.md), [V27 review](../../../nifty_forecast_v27/2026-11-30/run-001/README.md), [complete V28 record](../../../nifty_forecast_v28/2026-11-30/run-001/README.md).

The complete V28 record was read and structurally inspected:180 files including the manifest, with NPZ arrays and CSV/JSON contents parsed. All V28 negative results remain preserved. [V28 inventory](audit/v28-complete-artifact-inventory.csv), [all3544 predecessor entries](verification/predecessor-integrity.csv).

[Research index](README.md).
