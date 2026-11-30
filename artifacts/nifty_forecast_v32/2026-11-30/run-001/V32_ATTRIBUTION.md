# NIFTY V32 — Can total-risk correction reproduce V31?

## Executive Summary

Simple static calibration approximates the V31 marginal RV score. Bounded coherent attribution controls do not automatically reproduce its joint semivariance score.

All attribution comparisons use the 217 original monthly origins, with five-session diagnostics on that same matched subset. Exposed attribution controls target the V31 restored law’s mean variance, second moment, both, four variance-CDF bucket probabilities or downside allocation, while preserving original joint sign cells and arithmetic means. Bounded weights may achieve only a partial match; requested/achieved moments and shrink factors are saved. A second-moment match is not necessarily a standard-deviation match when means differ. Full-history average moment ratios provide explicitly exposed unconditional controls, never prospective candidates. Actual mean-then-second-moment and reversed-order corrections report order sensitivity; no unique causal percentage is claimed. Initial mixture controls are preserved as development results.

| horizon | model | n | rv_crps | joint | bound_shrink | target_mean 21 | achieved_mean 21 |
|---|---|---|---|---|---|---|---|
| 5 | match_CDF_buckets | 217 | 0.025739634 | 1.387914192 | 1.000000000 | 0.024684485 | 0.024714771 |
| 5 | match_allocation | 217 | 0.025816418 | 1.390572594 | 0.996443301 | 0.024684485 | 0.024776558 |
| 5 | match_both | 217 | 0.025738761 | 1.387872816 | 1.000000000 | 0.024684485 | 0.024684485 |
| 5 | match_mean | 217 | 0.025755793 | 1.388450259 | 0.990374110 | 0.024684485 | 0.024686688 |
| 5 | match_second | 217 | 0.025799866 | 1.389757959 | 0.981552600 | 0.024684485 | 0.024739518 |
| 5 | mean_restored | 217 | 0.025795782 | 1.389841283 | 1.000000000 | 0.024684485 | 0.024684485 |
| 5 | mean_then_second | 217 | 0.025742518 | 1.388001835 | 0.975869599 | 0.024684485 | 0.024686688 |
| 5 | parent | 217 | 0.025825655 | 1.390440761 | 1.000000000 | 0.024684485 | 0.024817651 |
| 5 | second_then_mean | 217 | 0.025750759 | 1.388336890 | 0.926245784 | 0.024684485 | 0.024709362 |
| 5 | unconditional_both | 217 | 0.025800055 | 1.389522165 | 1.000000000 | 0.024684485 | 0.024689388 |
| 5 | unconditional_mean | 217 | 0.025805298 | 1.389688791 | 1.000000000 | 0.024684485 | 0.024689388 |
| 21 | match_CDF_buckets | 217 | 0.022273162 | 0.767764951 | 1.000000000 | 0.024684485 | 0.024714771 |
| 21 | match_allocation | 217 | 0.022482090 | 0.772315139 | 0.996443301 | 0.024684485 | 0.024776558 |
| 21 | match_both | 217 | 0.022272442 | 0.767345254 | 1.000000000 | 0.024684485 | 0.024684485 |
| 21 | match_mean | 217 | 0.022317951 | 0.768359984 | 0.990374110 | 0.024684485 | 0.024686688 |
| 21 | match_second | 217 | 0.022431668 | 0.771295430 | 0.981552600 | 0.024684485 | 0.024739518 |
| 21 | mean_restored | 217 | 0.022260126 | 0.767485223 | 1.000000000 | 0.024684485 | 0.024684485 |
| 21 | mean_then_second | 217 | 0.022275704 | 0.767480228 | 0.975869599 | 0.024684485 | 0.024686688 |
| 21 | parent | 217 | 0.022500341 | 0.773453728 | 1.000000000 | 0.024684485 | 0.024817651 |
| 21 | second_then_mean | 217 | 0.022293816 | 0.768062321 | 0.926245784 | 0.024684485 | 0.024709362 |
| 21 | unconditional_both | 217 | 0.022479914 | 0.772404664 | 1.000000000 | 0.024684485 | 0.024689388 |
| 21 | unconditional_mean | 217 | 0.022484488 | 0.772604150 | 1.000000000 | 0.024684485 | 0.024689388 |

[All attribution laws/scores](attribution/cases.csv.gz), [definitions](attribution/definition.json). Matching a marginal score does not establish equivalent endpoint, semivariance or dependence forecasts.

[Research index](README.md).
