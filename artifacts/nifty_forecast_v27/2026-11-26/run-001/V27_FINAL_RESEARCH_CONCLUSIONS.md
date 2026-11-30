# V27 — Final Research Conclusions

## Executive summary

**Measuring the underlying risk process more accurately with one-minute data did not improve forecasts of the protected weekly or monthly close-to-close volatility, return direction or return distributions.** The exposed V26 Gaussian-EGARCH family, a daily-return model, remains the strongest set of monthly volatility distributions (V26 Gaussian RV CRPS 0.021846, QLIKE 0.170057, 80% coverage 0.806). No V27 model is promoted.

What V27 did establish:

1. **Overnight gaps are about half of NIFTY close-to-close variance, they are tail-dominated and they are barely persistent.** Intraday variance is persistent. This single fact explains most V27 results.
2. **HF measurement beats daily squared returns inside HAR** (monthly CRPS 0.028684 vs 0.030879). The gain exceeds all 39 shuffled-intraday placebo worlds at both horizons (rank p = 0.025), so the intraday information is genuine. But the paired interval includes zero, and the family as a whole is uncompetitive at monthly horizon (biased low, too narrow).
3. **Accuracy paradox:** HF, Realized-EGARCH and GIFT states estimate the next session's variance better than the Gaussian-EGARCH state, yet substituting them makes monthly forecasts worse. Today's measured risk is dominated by components that do not persist.
4. **Realized GARCH/EGARCH lose to Gaussian EGARCH monthly.** A Realized EGARCH using the daily squared return as its measurement beats the HF-measured version monthly; HF helps only weekly.
5. **Gaussian-EGARCH mechanism:** its edge over Student EGARCH comes from fitted dynamics (high persistence, low long-run level) and the filtered state, not the innovation law. The V26 crossed Gaussian-fit/Student-noise result was a centering artifact; its consistent version is not better on the full metric set. The persistent recursion is what makes monthly distributions calibrated.
6. **Sub-horizon information that is real:** the 08:55 GIFT gap sharply improves next-session overnight-variance forecasts, and at 10:15 the first hour improves the remaining-session RV forecast. Neither carries to 5/21-session targets. Forcing them into a persistent volatility state damages monthly path forecasts.
7. **Asymmetric-risk direction:** none of the semivariance, overnight/intraday imbalance, RV-vs-IV surprise or finance-leadership features improves V23 direction or magnitude beyond controls and shuffled nulls.

## Answers to the central questions

| question | answer |
|---|---|
| Can HF realized-risk measurements improve future NIFTY volatility forecasts? | Not on the protected 5/21-session close-to-close targets; yes for same-session and next-session components |
| Can overnight and intraday volatility be forecast better as separate components? | The components have very different dynamics and different useful inputs (GIFT and offshore risk overnight), but recombining them does not beat the total at 5/21 sessions |
| Can realized GARCH/EGARCH beat standard daily models? | No (monthly); weekly they beat Student/GJR on some metrics but not raw IV |
| Why did Gaussian EGARCH produce stronger transition forecasts? | Persistent dynamics, lower long-run level and a smoother filtered state; not the Gaussian innovation law |
| Does downside variation contain information beyond total volatility? | One-day yes (signed split), multi-session no, direction no |
| Can better volatility estimation improve weekly and monthly return distributions? | Not shown: magnitude scaling and path ablations give no supported endpoint gains |
| New directional information via asymmetric risk? | No |

## Hypothesis verdicts

| hypothesis | name | verdict | evidence |
|---|---|---|---|
| H01 | HF measurement of current risk | PARTIAL | HAR_tqv5 vs HAR_dailysq: monthly CRPS +0.00219 [-0.00160,+0.00604], QLIKE +0.0275; weekly CRPS +0.00116 [-0.00125,+0.00340]; shuffled-HF null rank p=0.025, reselection p=0.125 |
| H02 | Overnight/intraday decomposition | NOT SUPPORTED | HAR_comp vs HAR_tqv5: monthly CRPS -0.00107 [-0.00272,+0.00041], QLIKE -0.0457; weekly CRPS -0.00060 [-0.00184,+0.00078]; COMP_two_equation vs HAR_tqv5: monthly CRPS -0.00193 [-0.00818,+0.00348], QLIKE -0.0967; weekly CRPS -0.00062 [-0.00374,+0.00240]; random-split null rank p=0.300 |
| H03 | HF HAR vs Gaussian EGARCH | NOT SUPPORTED | HAR_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00684 [-0.01386,-0.00064], QLIKE -0.1387; weekly CRPS -0.00273 [-0.01028,+0.00326] |
| H04 | Realized GARCH | NOT SUPPORTED | RealGARCH_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00894 [-0.02276,+0.00153], QLIKE -0.2257; weekly CRPS -0.00284 [-0.01206,+0.00377] |
| H05 | Realized EGARCH | NOT SUPPORTED | RealEGARCH_tqv5 vs Gaussian_EGARCH: monthly CRPS -0.00629 [-0.01906,+0.00224], QLIKE -0.1495; weekly CRPS -0.00177 [-0.00862,+0.00311] |
| H06 | IV-anchored realized risk | NOT SUPPORTED | HAR_tqv5_IV vs HAR_tqv5: monthly CRPS -0.00235 [-0.00583,+0.00020], QLIKE -0.0675; weekly CRPS +0.00146 [-0.00041,+0.00391]; HAR_tqv5_IV vs raw_IV_Student6: monthly CRPS -0.00169 [-0.00936,+0.00471], QLIKE -0.0593; weekly CRPS -0.00236 [-0.00556,+0.00003] |
| H07 | Simple fixed mixture | NOT SUPPORTED | POOL_GaussEGARCH_HARtqv5 vs Gaussian_EGARCH: monthly CRPS -0.00143 [-0.00439,+0.00137], QLIKE -0.0218; weekly CRPS +0.00024 [-0.00285,+0.00307] |
| H08 | Downside semivariance | PARTIAL | HAR_RS vs HAR_tqv5: monthly CRPS +0.00061 [-0.00051,+0.00195], QLIKE +0.0111; weekly CRPS +0.00014 [-0.00144,+0.00196] |
| H09 | Continuous vs jump-sensitive variation | NOT SUPPORTED | HAR_CJ vs HAR_tqv5: monthly CRPS -0.00102 [-0.00444,+0.00175], QLIKE -0.0564; weekly CRPS +0.00054 [-0.00089,+0.00256]; HAR_RQ vs HAR_tqv5: monthly CRPS -0.00041 [-0.00184,+0.00069], QLIKE -0.0063; weekly CRPS -0.00070 [-0.00206,+0.00062] |
| H10 | Gaussian-EGARCH mechanism | SUPPORTED (as attribution) | S→G state only 0.022765, params only 0.023255, both 0.021782/0.021846 vs Student 0.024021; noise-only swap 0.024566 |
| H11 | Intraday volatility concentration | NOT SUPPORTED (a); (b) SUPPORTED at sub-horizon | HAR_tqv5_conc vs HAR_tqv5: monthly CRPS -0.00163 [-0.00365,+0.00009], QLIKE -0.0345; weekly CRPS -0.00474 [-0.01515,+0.00122]; (b) same-clock 10:15 remaining-session QLIKE gain +0.0192 [+0.0063,+0.0326] (sub-horizon, not the protected target) |
| H12 | Asymmetric risk and direction | NOT SUPPORTED | h=21 best arm asym5_delayed5 Brier 0.216450 gain -0.00595 [-0.03842,+0.02078]; h=5 best arm bias_only Brier 0.220624 gain -0.00253 [-0.01281,+0.00712]; reselection null p=0.600 (h=5), 0.800 (h=21); magnitude scaling: all arms worse than parent CRPS (original and amended) |

## What this does not show

- It does not show that HF data are useless. They describe the present precisely, but the protected target is dominated by unpersistent overnight shocks and needs calibrated vol-of-vol.
- It is not an independent validation. Every 2025–2026 observation is research-exposed through V1–V27.
- It does not change operations. The V26 runner is untouched; Gaussian EGARCH is staged research-only and awaits explicit authorization and genuine prospective scoring.

## Operational summary

14/14 static checks on the V26 forecast-only task pass. Live scheduler readback was declined by this session's permission policy and is unverified here. The November 26 18:05 settlement had not yet run when checked, and V27 settled nothing. Zero issues, zero orders, zero new schedulers. All V1–V26 artifacts are unchanged (V26 re-hashed in full).
