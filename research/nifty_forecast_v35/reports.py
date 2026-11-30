"""Source-backed V35 archive in the repository's established Markdown research format."""
from .common import *

LIMIT='All 2025–2026 observations are research-exposed. The 2026 segment is a chronological comparison, not an independent prospective holdout. Lower Brier, CRPS and QLIKE are better. Repeated clocks, overlapping horizons and simulated atoms are not independent market dates. No result establishes trading profit.'
TITLES=[
('01-executive','Executive findings'),('02-novelty','Prior research and exact novelty'),('03-replay','Exact V34 risk-result reproduction'),('04-expansion','Future range expansion'),('05-contraction','Future range contraction'),('06-compression','Volatility compression and persistence'),('07-timing','Future-risk timing and first passage'),('08-behavior','Future market behavior'),('09-HAR','Bounded HAR enhancement'),('10-derivatives','Futures and options movement intelligence'),('11-contribution','Multi-factor contribution and memory'),('12-joint-law','Coherent future-price distributions'),('13-calibration','Target-specific range and variance calibration'),('14-conditional-direction','Predicted movement states and direction'),('15-option-movement','Option-relevant physical movement diagnostics'),('16-leaderboard','Complete model comparison and clock planes'),('17-falsification','Null worlds, falsification and uncertainty'),('18-findings-register','Cumulative V1–V35 findings'),('19-negative-register','Cumulative negative findings'),('20-model-inventory','Protected forecasting model inventory'),('21-candidates','Candidate specifications and evidence classes'),('22-reproducibility','Reproducibility, lineage and archive map')]

def run():
    cache={}
    def table(fn,cols=None,where=None,n=100):
      if fn not in cache:cache[fn]=read(OUT/fn)
      a=cache[fn].copy();a=a.loc[where(a)] if where else a;a=a[cols] if cols else a;return md(a.head(n))
    def refs(*names):return ' · '.join(f'[{Path(s).name}](../{s})' for s in names)
    def priorlink(path,label):return f'[{label}]({os.path.relpath(path,OUT/"reports").replace(chr(92),"/")})'
    reports={}
    def report(key,body):reports[key]=body
    pf=read(OUT/'evidence/primary-final.csv');hs=read(OUT/'evidence/HAR-extension-summary.csv').set_index('model');hp=read(OUT/'evidence/HAR-extension-paired.csv');hr=hp[hp.control.eq('HAR')&hp.metric.eq('qlike')].iloc[0];influence=json.loads((OUT/'evidence/HAR-influence-summary.json').read_text());kr=json.loads((OUT/'knowledge/receipt.json').read_text());val=json.loads((OUT/'audit/validation.json').read_text());cust=json.loads((OUT/'audit/custody.json').read_text());replay=json.loads((OUT/'replay/full-path-receipt.json').read_text());d=read(OUT/'database/additions.csv.gz');band=read(OUT/'scores/first-passage-scored.csv.gz');absolute=read(OUT/'database/first-passage.csv.gz');influenceday=read(OUT/'evidence/HAR-date-influence.csv').iloc[0].day
    report('01-executive',f'''V35 completed six registered primary hypotheses. **Zero qualify.** H1 expansion retains a small uncertain improvement; the other five lose to their strongest eligible controls. This preserves the useful risk references from earlier research without inventing a replacement.

The central result is a stronger benchmark. Directly deriving expansion probability from V34's HAR-scaled empirical range law gives Brier **0.152889976**, better than V34 base **0.158886471** and rich **0.156404561**. A small static spread adjustment reaches **0.151677538**. The new conditional model reaches **0.150405488**, a gain of **0.001272050** against the strongest registered control, below **0.002500000**. Its six-family adjusted conditional rank is **0.21**, and both long-block intervals cross zero. This demonstrates that beating historical frequency alone overstated the incremental value of the V34 classifiers; it does not establish that volatility causes all predictive information.

{table('evidence/primary-final.csv',['hypothesis','candidate','parent','candidate_loss','parent_loss','gain','practical_threshold','adjusted_rank','classification'])}

The development-nominated realized-range HAR extension improves direct future QV1 QLIKE from **{hs.loc['HAR','qlike']:.9f}** to **{hs.loc['realized_range','qlike']:.9f}**, but its 21-session interval is **[{hr.low21:.6f}, {hr.high21:.6f}]**, its 42-session interval is **[{hr.low42:.6f}, {hr.high42:.6f}]**, and variance-distribution CRPS is slightly worse. One date, **{influenceday}**, contributes **{influence['maximum_date_positive_contribution_share']*100:.2f}%** of the net gain; the minimum leave-one-date-out gain is **{influence['minimum_leave_one_date_out_gain']:.6f}**. All dates are retained. A secondary 199-world follow-up repeats seven-model development selection and yields a raw conditional rank of 0.005, conservative sevenfold 0.035; it began after inspecting secondary actual means and cannot supply primary qualification or repair the failed paired uncertainty checks.

Compression more often persists than predicts a breakout. In known compressed states, future expansion occurs in **9.46%** and contraction in **37.50%** of cases; already expanded states show **35.12%** expansion and **8.72%** contraction. The new fixed-budget timing allocation scores **0.040306715**, worse than HAR **0.040019820**. Conditional direction scores **0.253877500**, worse than neutral **0.250000000**. F&O magnitude scores **0.063524357**, worse than non-OI conditional **0.063419139**.

Static coherent variance-spread calibration is a separate exploratory lead: spread 0.8 preserves expected variance and endpoint law while reducing remaining-session arithmetic-range CRPS by **0.0000392471**; drawdown and low-price uncertainty still cross zero and no primary rank applies. The calibrated joint paths are not promoted.

The archive covers 466 authentic sessions, 32,914 interval cases, 3,456 primary confirmation forecasts on **216 dates**, and 864 remaining-session timing cases on those same dates. The current/next full-cash-session study is separate: 463 complete sessions generate 2,304 cases; its 08:55 current-session confirmation has 217 dates and each next-session clock has 215 target dates. All **{cust['predecessors_checked']:,}** predecessor records remain byte-identical. The V1–V35 register retains **{kr['findings']}** findings, including **{kr['specific_model_records']}** specific model/target records, **31** source-authored family records and the six V35 primary decisions, plus **{kr['negative_and_caution_records']}** negative/limitation records.

![Expansion comparison](../figures/expansion-benchmarks.png)

{refs('evidence/primary-final.csv','evidence/HAR-extension-paired.csv','evidence/HAR-date-influence.csv','knowledge/findings-register.csv','knowledge/negative-findings-register.csv')}''')
    report('02-novelty',f'''The complete V34 sealed payload was read and hashed before fitting: 1,827 payload files plus its manifest and recorded external references. All original Markdown narratives are preserved in the intake audit. The relevant V12/V20 family registries, V23 recovered registrations, V25/V26 conclusions, V27 statistical addendum, V31 asymmetry, V32 calibration and V33/V34 clock/target distinctions inform this matrix.

{table('evidence/prior-novelty-matrix.csv')}

V35's main novelty is the stronger matched HAR-derived event benchmark and a bounded six-hypothesis test around it. New classifiers are assessed against the distribution that already encodes volatility, static calibration, historical/rolling/pooled/gap controls, current volatility state and protected V34 classifiers. Conditional shape and timing are separated from endpoint direction and expected arithmetic return. Calibration is explicitly tested on range and variance separately. A cumulative findings register is now durable rather than relying on the newest summary.

V34's old "upward" statistic is trough-to-peak log runup. V35 adds the requested maximum high divided by initial price minus one, while preserving the original runup replay. Arithmetic range and log range remain separately scored. These are definition corrections/extensions, not a retrospective substitution that improves a historical score.

No new raw market feed was added. Native sector bars remain 25-minute observations, constituent snapshots retain their genuine roster/timing restrictions, and prior-EOD chains remain prior-EOD chains. Missing current SENSEX, intraday chains, bid/ask, Greeks, signed dealer flow and unavailable market openings are data-blocked, not failed predictive mechanisms.

{refs('evidence/prior-novelty-matrix.csv','audit/V34-complete-narratives.json','audit/V34-full-structure.csv','source-lineage.csv','audit/implementation-notes.json')}''')
    report('03-replay',f'''Before testing extensions, V35 independently refit V34 HAR and the participant/event context risk model from their original chronological training sets. Saved coefficients, normalizers, forecast means and empirical residual quantiles reproduce within 1e−10. The V34 base/rich classifiers reproduce every probability for expansion, contraction and magnitude 0.5%; their original Brier calculations were also independently reconstructed across 138,240 classifier rows.

All **{replay['laws']:,}** original historical, HAR and return-plus-HAR path laws were rebuilt from the authentic cash profiles, the original 128 donor choices, scale and drift recipes. This checks **{replay['atoms_checked']:,}** atoms and all nine original functionals, with maximum atom error **{replay['maximum_error']:.3g}**. It preserves source clocks, same-clock/horizon support, buffered mark lag, closing reconciliation, donor eligibility and the original runup definition.

Original log-range CRPS improves from **0.001120022** for historical paths to **0.000923198** for HAR paths; future QV1 path QLIKE improves from **0.431349** to **0.219560134**. These remain useful historical volatility-scaling results. New V35 arithmetic-range CRPS for the identical HAR law is **0.000929189**, a distinct target and unit. Direct HAR variance-law QLIKE **0.219027895** and path-law QLIKE **0.219560134** differ because finite donor selection and scale clipping do not exactly reproduce the direct residual law.

The direct HAR 80%/90% variance coverage is **80.6134%/90.2199%**; the coherent path variance coverage is **89.5833%/96.1227%**; the range coverage is **85.3299%/93.2581%**. The broad path variance intervals do not imply identical range miscalibration.

The original context point QLIKE **0.217710** versus HAR **0.219028** is retained as a small uncertain V34 finding, not promoted. Exact score, law and fit receipts below make replay separate from the new empirical tests.

{refs('replay/HAR-context-fit-reconstruction.csv','replay/HAR-path-reconstruction.csv','replay/classifier-reconstruction.csv','replay/classifier-score-receipt.json','replay/all-V34-path-laws.csv.gz','replay/full-path-receipt.json')}

{priorlink(V34/'paths/scores.csv.gz','Original V34 path scores')} · {priorlink(V34/'secondary/classifications.csv.gz','Original V34 classifications')}''')
    eventcols=['model','event_frequency','mean_probability','brier','logloss','auc','precision','recall','false_positive_frequency']
    report('04-expansion',f'''H1 retains V34's future log-range >1.5 times the shifted preceding-21 same-clock/horizon median, with at least ten prior ranges. The threshold is known at issue time. It is not the realized current session's total range and contains no observed-prefix outcome credit. There are **748 expansion events /3,456 forecasts (21.6435%)** on 216 dates.

The registered conditional model adds eight compression features and eligible context to the volatility state and the HAR probability offset. It uses date-weighted nested ridge with a fixed penalty family. At probability threshold 0.5 it predicts 160 positives, with 94 true positives, 66 false positives, precision **58.75%**, recall **12.5668%**, false-positive frequency **1.9097%**, AUC **0.723976** and log loss **0.480068**. Its log loss is worse than the strongest static HAR control **0.468787**, despite its small Brier improvement. These are probability diagnostics; low recall at a fixed high threshold does not imply that all sub-0.5 probabilities contain no information.

{table('evidence/event-leaderboard.csv',eventcols,lambda a:a.event.eq('expansion')&a.threshold.eq(.5)&a.model.isin(['V34_history','V34_logit_base','V34_logit_rich','HAR_empirical','HAR_disp1.2','conditional','derivatives']))}

Against HAR static spread 1.2, H1 gain is **0.001272050**, below the 0.0025 practical minimum. The 21-session interval is **[−0.000943706, 0.003439564]** and the 42-session interval **[−0.000468043, 0.003017165]**. Early/later gains are **0.00133910/0.00118823**; three of four quarters are positive. Raw conditional rank **0.035**, six-family adjusted rank **0.21**. Classification: **small uncertain improvement**.

The F&O model's expansion Brier **0.148364349** is a secondary readout of a model whose registered H5 target was magnitude 0.5%. Its gain over the non-OI conditional expansion model is **0.002041139**, and it receives no new primary significance by changing the target after inspection. The full source table retains it.

All thresholds 0.25/0.5/0.75, reliability bins, clock/horizon results and all genuinely supported 5/15/30/60/90/120/remaining horizons are saved; no threshold is selected on 2026 outcomes.

{refs('evidence/event-leaderboard.csv','evidence/event-calibration.csv','evidence/event-clock-horizons.csv','evidence/all-clock-horizon-events.csv','evidence/primary-periods.csv','scores/event-primary.csv.gz')}''')
    report('05-contraction',f'''H2 retains future log-range below 0.75 times the preceding-21 same-clock/horizon median. There are **775 contraction events /3,456 forecasts (22.4248%)**. Expansion and contraction are disjoint, but do not exhaust all outcomes.

{table('evidence/event-leaderboard.csv',eventcols,lambda a:a.event.eq('contraction')&a.threshold.eq(.5)&a.model.isin(['V34_history','V34_logit_base','V34_logit_rich','HAR_empirical','HAR_static','conditional','direction']))}

The conditional model scores **0.159317605**, worse than static HAR probability calibration **0.153472453** and the bounded eight-feature price/state calibration **0.151807683**. The latter model's code name is `direction`, but its jointly fitted contraction output is a contraction forecast; its direction output remains a different target. The strongest-parent loss difference is **−0.007509923**, later-cohort gain is negative, none of four quarters is positive and adjusted rank is 1. H2 fails.

The raw HAR probability **0.165923384** underperforms the best calibrated controls even though it improves on V34 historical frequency **0.176180**. This is why volatility scaling, calibration and genuinely additional predictors are compared separately. The new conditional expansion/contraction probabilities have no sum-above-one violations on the confirmation population; a saved audit checks all selected actual event models.

{refs('evidence/primary-final.csv','audit/event-disjointness.csv','evidence/event-calibration.csv','scores/event-primary.csv.gz')}''')
    report('06-compression',f'''Recent quiet trading does not imply an imminent breakout in this sample. Known-prefix 15-minute QV rate is divided by its shifted preceding-21 same-clock median. A ratio ≤0.75 is compressed; ≥1.5 is expanded; the rest is middle. These fixed descriptive states are available at issue time and are distinct from future T6/T7 outcomes. They are not selected using the future realized range.

{table('evidence/compression-states.csv')}

Compressed cases have **9.4595%** future expansion and **37.5000%** contraction; already expanded cases have **35.1151%** expansion and **8.7171%** contraction. Mean future arithmetic ranges are **0.3273%**, **0.4513%** and **0.3670%** for compressed, expanded and middle states respectively. These are overlapping clock/horizon cases across 146/143/162 distinct dates, not three disjoint date cohorts or causal effects.

The model uses time-normalized rates over 15/60 minutes, their ratio, Bollinger width, Donchian width, dwell within an ATR-scaled band, distance from extrema and opening-range/ATR. Prefix positive/negative variation and jump proxies are separately retained. There is no assumption that every statistical jump proxy identifies an actual economic jump.

Removing the compression block worsens expansion Brier from **0.150405** to **0.154324**, while removing context improves it to **0.149935**. Compression therefore contributes to this fitted historical expansion model, but H1 still fails the strongest-control, practical and uncertainty gates. In compressed cases the full conditional expansion Brier **0.085802** is slightly worse than HAR **0.083713**. State dependence is not an automatically reliable trading rule.

{refs('database/clock-additions.csv.gz','database/definitions.json','evidence/compression-states.csv','evidence/movement-source-summary.csv','audit/future-prefix-poison.csv')}''')
    report('07-timing',f'''H4 tests timing with the **same original HAR expected total remaining cash QV**, rather than benefiting from a different risk total. Future bands are nonoverlapping 0–5, 5–15, 15–30, 30–60, 60–120 and 120–session-end minutes, truncated at the actual end; inactive bands have zero contribution. Their raw QV sums exactly to the future QV1 label.

{table('evidence/timing-allocation-summary.csv')}

The conditional allocation score is **0.040306715** versus HAR **0.040019820**: gain **−0.000286895** versus required **+0.001**. The later gain is **−0.00134547**, two of four quarters are positive, both long-block intervals cross zero, adjusted rank 1. No qualified improvement in "when" is established. Seasonal/flat/recent-five/current-state allocations remain explicit controls.

Every allocation scenario preserves its cash endpoint, official endpoint, parent p(up), expected arithmetic endpoint return and **its own total cash QV**, not merely the expected total. Band innovation allocations respect a constant-drift feasibility floor; desired allocations are projected, with original unprojected HAR kept as a comparator. The archive records no fallback, no negative variance and maximum allocation variance error below 1e−10.

A dedicated secondary table measures actual band ranges and their own shifted past-21 same-clock/band/minutes medians. It includes both expansion and continued-contraction probabilities. This proper band target is separate from the explicitly labeled duration-scaled whole-range proxy retained in the earlier path diagnostic.

{table('evidence/nonoverlap-band-summary.csv',where=lambda a:a.model.isin(['HAR_original','allocation_conditional']),n=12)}

First-passage probabilities use the first authentic future cash minute that touches either ±0.25%, ±0.5% or ±0.75% from the issue-time initial price. No-hit cases are right-censored at H+1; same-minute opposite-side touches remain unresolved rather than receiving an invented order. Censored mass plus all first-hit band masses equals one. Band and cumulative Brier tables preserve all event/date counts; 864 forecasts share 216 dates. They do not establish exact subminute move timing or an execution strategy.

![Fixed-budget timing comparison](../figures/timing-fixed-budget.png)

{refs('scores/timing-allocation.csv.gz','database/nonoverlap-band-labels.csv.gz','scores/nonoverlap-band-range.csv.gz','evidence/first-passage-summary.csv','evidence/first-passage-cumulative-summary.csv','database/first-passage.csv.gz','secondary/band-receipt.json','audit/timing-path-coherence.csv.gz')}''')
    report('08-behavior',f'''Future trend, range-bound behavior and reversal retain the exact V34 definitions. Trend requires absolute endpoint log return/log-range ≥0.65 and absolute arithmetic return ≥0.25%. Range-bound means efficiency ≤0.25. Reversal means the path midpoint move and subsequent midpoint-to-end move have opposite signs, with midpoint absolute arithmetic displacement ≥0.25%; it does not require the final sign to oppose the first-half sign. The exact actual labels are asserted before comparison. These events overlap and are not an exclusive regime partition.

{table('evidence/behavior-summary.csv')}

HAR-derived behavior probabilities give trend Brier **0.121725**, better than history **0.122896** and rich logistic **0.124576**; reversal **0.058078**, better than history **0.059021** and rich logistic **0.062017**. For range-bound behavior HAR **0.195404** loses to the shallow base tree **0.193688**. Differences are small secondary comparisons with no new primary rank. Predicting that a large trend is possible does not identify its sign.

Opening-range diagnostics begin only once the first 15 cash minutes are actually available and the current buffered mark is already strictly outside that known high/low. The future endpoint must remain beyond the same boundary for continuation; failure is its complement. Known-prefix movement is used as a condition, never scored as a future success. The mean HAR Brier is **0.128556** for downside breaks (740 forecasts/100 dates) and **0.134185** for upside breaks (792 forecasts/95 dates). These are differently selected populations and cannot establish a directional advantage by comparison with each other. The exact future buffered-mark law includes the unreported minute separately.

{refs('scores/behavior.csv.gz','evidence/behavior-summary.csv','scores/opening-range-continuation.csv.gz','evidence/opening-range-summary.csv','secondary/behavior-definitions.json')}''')
    report('09-HAR',f'''Seven predetermined extensions predict the protected HAR's future log-QV error: seasonality, overnight decomposition, positive/negative variation, statistical jump proxies, realized range, eligible IV context and participant/event context. All retain the fixed nested penalty family and past-only monthly training. Development-only 2025 nomination selects `realized_range` at QLIKE **0.199940987** before the new 2026 secondary fit. The target is future cash-minute QV1, not daily RV5 or V27 total QV.

{table('evidence/HAR-extension-summary.csv',['model','qlike','crps','cover80','cover90','width90','n_dates'])}

Realized-range features are Donchian width, Bollinger width, opening-range/ATR, prior-session range and lagged Parkinson. Direct QLIKE improves by **0.012779346** versus HAR and **0.01146163** versus V34 context, exceeding a 0.01 point-gain floor, with a positive later mean and three of four positive quarters. However, paired 21/42-session lower bounds are negative for both strong parents. Its CRPS is worse than HAR by **9.39716e−8**, and its nominal 80%/90% coverage is **79.1377%/89.0625%**, compared with HAR **80.6134%/90.2199%**.

{table('evidence/HAR-extension-paired.csv',['control','metric','gain','early_gain','late_gain','positive_quarter_fraction','low21','high21','low42','high42'])}

The most influential date is **{influenceday}**; its gain **{influence['maximum_date_gain']:.6f}** represents **{influence['maximum_date_positive_contribution_share']*100:.2f}%** of the total net gain across dates. The mean gain would be **{influence['minimum_leave_one_date_out_gain']:.6f}** if that one date were omitted. This is an influence diagnostic, not an excuse to omit it. All dates, including adverse dates, remain in every headline score.

An explicitly post-hoc secondary follow-up repeats all seven nested fits and development nomination in 199 conditional variance-PIT date-block worlds. Selected-model rank is **0.005** versus direct HAR, static 60 and static all-history point calibration; a conservative sevenfold maximum-family diagnostic is **0.035**. Parents and raw source covariates are fixed; this does not recreate raw-market histories, prove prospective performance, or overturn failed paired intervals and CRPS.

Risk point gains also fail to transfer automatically to the joint remaining-session path law: scaling coherent cash variance with the nominated mean gives QLIKE **0.213362** versus original path **0.184987** on the distinct remaining-only population, with worse range/drawdown/low CRPS. The direct all-horizon and remaining-path scores must not be pooled.

![HAR extensions](../figures/HAR-extensions.png)

{refs('secondary/specifications.json','secondary/HAR-nomination.json','secondary/HAR-followup-registration.json','evidence/HAR-followup-ranks.csv','evidence/HAR-date-influence.csv','evidence/timing-joint-summary.csv','laws/protected-HAR-direct-variance.npz')}''')
    report('10-derivatives',f'''The registered H5 asks whether corrected prior-EOD next-live-expiry OI/volume information adds to magnitude ≥0.5% prediction after volatility/compression controls. It scores **0.063524357** versus the stronger non-OI conditional **0.063419139**: gain **−0.000105218**, with negative later performance and adjusted rank 1. It fails. HAR-derived magnitude discrimination remains stronger than the old V34 rich classifier (Brier **0.063886** versus **0.076503**).

Secondary derivative readouts reach expansion **0.148364**, contraction **0.161049**, magnitude **0.063524** and direction **0.255684**. These differ by target and are not four newly qualified findings. In particular, the expansion readout cannot inherit H5's magnitude rank.

Outward strike tests add exact HAR-derived touch probability before testing OI. Strong controls include strike distance and its square, distance relative to HAR risk, prior-EOD IV, IV/HAR ratio, remaining time, expiry, round-number proximity, gap and known prefix. Genuine chain strikes and round-number levels are retained as placebos/alternative barriers.

{table('evidence/barrier-summary.csv')}

The simple coherent HAR touch law scores **0.0125966** at OI peaks, much better than HAR/distance/IV/OI logistic **0.0231200**. Adding OI to the latter yields only a small point gain, while its paired case-then-date OI increment is **0.000119391** with 21/42-session lower bounds below zero. The source summary first averages all eligible strike rows within date; the paired test first averages the matched sides within case and then date. Both weighting definitions are saved and must not be numerically interchanged. No OI-support/resistance mechanism is established.

{table('evidence/barrier-paired.csv',['kind','gain','late_gain','low21','high21','low42','high42'])}

A separate sensitivity rebuilds the threshold-attainment target from only the physically future cash-minute highs/lows, excluding the issue-price point, the unpublished interval and official-close reconciliation. No inherited actual labels change in this dataset. It refits both logistic controls with the strict HAR cash-touch probability and preserves all old targets/results; the separate scores below prevent elapsed-only movement from being credited as new future intelligence. Threshold attainment is not an invented first-crossing side order.

{table('evidence/strict-cash-barrier-summary.csv')}

{refs('scores/strict-cash-barriers.csv.gz','evidence/strict-cash-barrier-paired.csv','secondary/strict-cash-barrier-receipt.json')}

The source remains an authentic prior-EOD next-live chain with expiry eligibility, rather than a fabricated current intraday chain. Historical Greeks, dealer positions, signed order flow, bid/ask and unavailable intraday volatility surfaces are data-blocked. Current front-futures columns retain their original lagged context meaning; no fresh observation is inferred.

{refs('scores/barrier-increments.csv.gz','database/barrier-features.csv.gz','evidence/barrier-summary.csv','evidence/barrier-paired.csv','secondary/options-receipt.json')}''')
    report('11-contribution',f'''The bounded movement-only additions use the same volatility offset with technical compression, context, domestic leads, global factors, GIFT residuals, internals or one of five fixed seven-session memory schemes. The experiment does not reopen an unrestricted search over arbitrary interactions. Source removal and duplicate-feature invariance distinguish a useful block in a particular fitted model from unique new information.

{table('evidence/movement-source-summary.csv',['event','model','brier','n_dates'],lambda a:a.model.isin(['conditional','volstate','remove_context','remove_compression','technical','domestic','global','GIFT','internals','memory_equal','memory_linear','memory_exponential','memory_volnorm','memory_reliability']))}

For expansion, technical **0.149068**, GIFT **0.149426**, domestic **0.149521**, internals **0.149569**, global **0.149997**, and seven-session memory **0.149433–0.150192** are secondary point scores. The full conditional model is **0.150405**. Removing context gives **0.149935**, while removing compression gives **0.154324**. These differences support a bounded volatility-state role, not a reliable independent directional edge.

The best seven-session memory expansion score is exponential **0.149433**, while magnitude's best memory score is volatility-normalized **0.063433**; the non-memory conditional magnitude control is still better at **0.063419**. Memory contraction scores **0.161796–0.162614** lose to the stronger price/state calibration **0.151808**. Selecting the best memory per target after viewing outcomes is exploratory. No new memory primary rank applies.

Exact per-model/target date-block comparisons against the conditional model are saved. Native sectors retain 25-minute granularity; nonexistent 5/15-minute leads are not synthesized. Constituent breadth has original roster/availability restrictions. Global, commodity, currency and GIFT variables retain their source clocks; an unavailable current European or Indian market observation is not substituted with a future close.

{refs('evidence/movement-source-summary.csv','evidence/movement-source-paired.csv','scores/movement-source-ablations.csv.gz','secondary/specifications.json','audit/checks.csv','source-lineage-notes.json')}''')
    report('12-joint-law',f'''A joint law is a collection of valid future price paths from which close, high, low, range, variance and drawdown are all derived. V35 retains each HAR donor's cash endpoint and its separate official-close reconciliation, then changes the bridge around the cash endpoint. Five predeclared bridge factors are **0.8, 0.9, 1.0, 1.1, 1.2**. High/low envelopes are projected around adjacent closes. Nonnegative QV is calculated from the resulting increments, never assigned inconsistently to a path.

The registered H3 predicts a bounded factor from past-known volatility, compression, technical and context inputs. It scores arithmetic-range CRPS **0.000947329**, worse than original HAR **0.000929189** and the strongest eligible static bridge 1.2 **0.000894924**. Its strongest-parent gain **−0.000052405** fails the frozen minimum **0.000013720**. The observed static bridge improvement can reflect path construction/calibration, and must not be called new source information.

{table('evidence/joint-summary.csv',['model','target','crps','mean_ae','cover80','cover90','width90','qlike'],lambda a:a.target.isin(['range','drawdown','true_upward','high','low','variance']),n=30)}

`true_upward` is max future high/initial−1, which equals the initial-relative high functional because the initial reference is included. It is not trough-to-peak `runup_log`. Close-grid drawdown is scored in arithmetic drawdown units; both log DD and OHLC lower/upper envelopes are separately saved. The envelopes include the fact that the final close follows every cash high. Within a minute the high/low order is unknown and remains bounded rather than invented.

Every bridge factor preserves each endpoint, hence parent p(up) and **E arithmetic return** exactly. Every timing allocation also preserves each scenario's total cash QV. The sign-neutral diagnostic instead mixes original paths with arithmetic price reflection, intentionally making E arithmetic return zero; it is a separate diagnostic and not mislabeled parent-preserving. The secondary enhanced-risk bridge and coherent variance-spread controls retain endpoints but may change individual scenario variance; spread controls preserve the mean variance.

All profiles, recipes, atoms, examples and geometry checks are inspectable. Resolution 64/128/256 is a genuine past-donor sensitivity check on 32 cases, not a claim that every tail has converged. No static or conditional transform has demonstrated qualification across all range, high, low, drawdown, variance, calibration and selection gates.

{refs('laws/bridge-curves.npz','laws/bridge-recipes.json','laws/selected-shape-functionals.npz','laws/timing-functionals.npz','laws/timing-recipes.json','audit/bridge-coherence.csv.gz','audit/timing-path-coherence.csv.gz','evidence/convergence-differences.csv','audit/drawdown-envelope-clarification.json')}''')
    report('13-calibration',f'''Range calibration and variance calibration are different questions. The exact HAR path law covers nominal 80%/90% range intervals **85.3299%/93.2581%**, and variance intervals **89.5833%/96.1227%**. The direct HAR variance residual law instead covers **80.6134%/90.2199%**. A defect in one law/target cannot be transferred to another by analogy.

The limited marginal family transforms log spread by **0.8/1.0/1.2**, with and without preserving the arithmetic mean. Proper CRPS and both 80%/90% interval scores are saved alongside coverage and widths.

{table('evidence/calibration-summary.csv',['target','factor','mean_preserved','crps','cover80','cover90','width90','interval_score80','interval_score90','qlike'])}

Mean-preserving variance spread 0.8 lowers marginal CRPS from **2.83830e−6** to **2.67463e−6**, coverage to **84.4039%/92.8530%**, and keeps QLIKE **0.219560134** because the mean is unchanged. Without mean preservation it has QLIKE **0.248981**, showing why sharper intervals alone are insufficient. Mean-preserving range spread 0.8 lowers marginal CRPS from **0.000929189** to **0.000909948**, but covers only **77.2280%/87.4132%**, below nominal coverage. Broadening range spread to 1.2 worsens the proper score.

A secondary coherent QV-spread construction maps the desired variance distribution back into endpoint-fixed cash paths. On remaining-only cases, spread 0.8 reduces arithmetic-range CRPS by **0.0000392471**, with positive 21/42-session lower bounds **0.0000125470/0.0000082837**. True-upward/high CRPS improves **0.0000091843**. Drawdown and low-price intervals still cross zero, expected QV and QLIKE are unchanged, and this late coherent diagnostic has no registered primary qualification. It is a useful path-calibration lead, not proof of new risk information or an improved whole joint law.

![Calibration by target](../figures/calibration-by-target.png)

{refs('scores/static-calibration.csv.gz','laws/static-calibration-recipes.json','evidence/timing-joint-summary.csv','evidence/timing-joint-paired.csv','laws/timing-receipt.json')}''')
    report('14-conditional-direction',f'''H6 asks whether a movement state predicted before the outcome improves direction. The gate is HAR predicted expansion probability above the same-cell development 75th percentile, frozen for 2026; development uses a shifted past-60 quantile. It never uses realized future expansion as an input. The candidate preserves the parent direction probability outside the gate. The full-population test includes those outside-gate cases and compares neutral, history, raw direction and the same fitted correction without gating.

{table('evidence/conditional-direction-states.csv',['state','model','n_cases','n_dates','population_coverage','brier','accuracy'],lambda a:a.state.isin(['all','predicted_expansion_high','seeded_random_matched_count'])&a.model.isin(['neutral','HAR','direction','unconditional_direction']))}

Full-population gated Brier is **0.253877500**, versus neutral **0.25**, raw direction **0.253299368** and ungated **0.253752716**. The frozen practical threshold remains the stricter development value **0.002510462** even after adding neutral as a strong control. H6 gain is **−0.003877500**, with negative later gain, no positive quarter, adjusted rank 1 and negative 21/42-session upper bounds.

The predicted gate selects **789/3,456 cases (22.8299%)** on 132 dates. Within precisely those rows the candidate Brier is **0.258230**, versus neutral **0.25**; accuracy **50.0634%** is not a useful qualified advantage. A seeded random diagnostic matches the 789 row count within each clock/horizon but spans 210 dates, so it does not mimic serial dependence. A realized-expansion oracle selects 748 cases and is explicitly infeasible; its full diagnostic table is retained and it never enters fitting, primary selection or a feasible forecast claim.

{refs('candidate-registration.json','evidence/primary-final.csv','evidence/conditional-direction-states.csv','secondary/state-diagnostic-definitions.json','audit/ungated-direction-reconstruction.csv')}''')
    report('15-option-movement',f'''This track compares the physical expected magnitude/range from HAR scenarios with movements implied by explicitly assumed IV time conversions. The input is prior-EOD annual **decimal IV**, not a current option premium. A value 0.13 means 13%. Two assumptions are retained: trading time sigma=IV×sqrt(minutes/(252×375)), and calendar time sigma=IV×sqrt(minutes/(365×1440)). Neither is silently declared the true intraday option clock.

For comparison only, Gaussian expected absolute return is sqrt(2/pi)×sigma, and Brownian expected high-low range is sqrt(8/pi)×sigma. These are model assumptions with distinct quantities and units, not observed straddles. The archive stores physical E|return|, E range, sqrt(E QV), physical/implied variance ratio and probability/actual event |return|≥assumed sigma at every primary clock/horizon.

{table('evidence/option-movement-summary.csv',['IV_clock_assumption','clock','horizon','prior_EOD_annual_decimal_IV','implied_sd','physical_QV_sd','physical_E_abs','physical_E_range','physical_to_implied_variance','brier','n_dates'],n=32)}

Threshold-event probabilities are assessed against their actual frequencies under each assumption. A high or low physical/implied ratio can reflect the clock, IV risk premia, target mismatch, source staleness or model error; it is not evidence that a specific option is cheap or expensive. No bid/ask, Greeks, tradable premium, transaction cost or execution history was fabricated, and no option trade, capital allocation or profit claim follows.

{refs('scores/option-movement-diagnostics.csv.gz','evidence/option-movement-summary.csv','secondary/options-receipt.json','scores/absolute-return-HAR.csv.gz','evidence/extreme-absolute-summary.csv','evidence/extreme-range-summary.csv')}''')
    report('16-leaderboard',f'''The complete comparison is keyed by target and forecast plane. There is no meaningful single leaderboard combining Brier, QLIKE and CRPS, or current-session, next-session and monthly outcomes. Every table retains its clock, target definition, independent date count and appropriate eligibility. Primary loss means first average clock/horizon rows within date; additional missing-strike tables state their own weighting.

{refs('evidence/complete-model-leaderboard.csv.gz','evidence/event-clock-horizons.csv','evidence/all-clock-horizon-events.csv','evidence/movement-source-summary.csv','evidence/joint-summary.csv','evidence/HAR-extension-summary.csv','evidence/behavior-summary.csv','evidence/barrier-summary.csv')}

The complete interval grid has 32,914 authentic supported cases. Only 09:25/10:20/12:30/14:00 and 15/30/60/remaining regular-session horizons enter the six primary comparisons. Next 5/90/120-minute and additional clock results are secondary and never extend beyond actual session end. Two special sessions retain their observed schedules; no evening bars or missing-minute interpolation are invented.

The full-cash-session secondary study uses 08:55 information for the current session and current intraday information for the **next full cash session's open-to-close/range/QV1**. It is not next-close return measured from today's mark and excludes the intervening overnight gap from its cash QV. Next-session open is a label reference only, never an input. Its outcome matures next date 18:00 before reuse in outer/inner training.

{table('evidence/full-session-summary.csv',['plane','clock','target','model','qlike','crps','cover80','cover90','n_dates'],lambda a:a.target.isin(['arithmetic_range','logvar']),n=20)}

The newly fitted three-HF-input 08:55 cash-QV1 HAR has QLIKE **0.159901**, versus IV/GIFT-rich **0.197803**, while arithmetic-range CRPS is **0.002495708/0.002420389**. On 215 next-session dates, QV1 HAR is **0.180128** versus rich **0.181891–0.184755**. These are different targets and specifications from protected V33 daily **RTH RV5 HAR 0.178833**, so cross-target point comparisons cannot establish a replacement. The historical V27 total-QV GIFT model likewise remains separate.

{refs('database/full-session-cases.csv.gz','database/full-session-receipt.json','scores/full-session-complete.csv.gz','evidence/full-session-summary.csv','audit/full-session-maturity.csv')}''')
    report('17-falsification',f'''The six primary hypotheses and practical formulas were registered before new confirmation scoring. Development-only thresholds were then frozen. The range-PIT refinement generates expansion and contraction from the same protected range law, preserving disjointness; this refinement was recorded before new confirmation candidate scoring. The H6 threshold remains 0.002510462 rather than being relaxed after adding neutral.

There are **199 conditional null worlds plus actual world 0**, sharing whole-date mappings across the clock/horizon surface. Mappings preserve development/confirmation strata and exact parent-availability/support patterns. Rotated 21/42-date chunks preserve local dependence approximately. All new event/shape/timing nested fits and simple controls are repeated. The strongest eligible control is selected by the same conservative rule in each world. The six-family Bonferroni minimum possible adjusted rank is **0.03**, so the null resolution does not force every candidate to fail.

{table('evidence/primary-final.csv',['hypothesis','n_dates','gain','raw_rank','adjusted_rank','ESS','low5','high5','low10','high10','low21','high21','low42','high42'])}

The primary conditional ranks are **0.21, 1, 1, 1, 1, 1** after adjustment for H1–H6. The generators hold authentic raw source covariates, protected V34 transforms and parent states fixed. They are approximate conditional falsification tests, not exact stationary permutation inference, a raw-market data-generating process or prospective validation. The separate seven-HAR follow-up is labeled post-hoc and cannot borrow primary ranks.

Paired uncertainty uses date averages and 1,000 circular block draws at 5/10/21/42 sessions, along with early/later, month, quarter and ESS diagnostics. Practical gain, positive later performance, ≥60% positive quarters, both long-block positive lower bounds, calibration/width preservation, selection evidence, numerics, no leakage and reproducibility are conjunctive gates. All six primary practical gates fail.

Independent validation passed **{val['checks']}** substantive checks: 128 raw-minute target reconstructions, 128 future-prefix poison checks, shifted compression denominators, coefficient reconstruction, duplicate invariance, future-row poison, nested sample sizes and embargo, next-session outcome maturity, pairwise empirical CRPS, geometry, risk-budget reconciliation, null world-0 replay, 200 distinct support-valid mappings and censored first-passage mass. Resolution sensitivity genuinely rebuilds 64/128/256 donor laws on 32 cases. Full predecessor custody checked **{cust['predecessors_checked']:,}** files with zero changes. This establishes reproducibility within reviewed scope; exposed history and finite-tail/source assumptions remain limitations.

![Primary evidence](../figures/primary-evidence.png)

{refs('registration.json','candidate-registration.json','timing-registration.json','nulls/primary-world-results.csv.gz','nulls/receipt.json','audit/validation.json','audit/checks.csv','audit/all-fit-counts.csv','audit/custody.json','evidence/primary-periods.csv','evidence/convergence-differences.csv')}''')
    report('18-findings-register',f'''The cumulative V1–V35 findings register contains **{kr['findings']}** records: **{kr['specific_model_records']}** specific model/target records, **31** source-authored family records and **6** V35 primary decisions. It explicitly separates an exact fitted model from a family-level historical summary. Every retained finding has its ID, original version, objective, model/inputs/clock/target, evaluation population, performance, strongest comparator, statistical/data limits, reproduction status, current status and exact artifact references.

{refs('knowledge/findings-register.csv','knowledge/findings-register.json','knowledge/version-coverage-V1-V35.csv','knowledge/receipt.json')}

The 35-version coverage table preserves the historical trail. The V23 catalogs also retain **777 reported leaders** and **479 recovered registrations**. These are recovery catalogs, not 777 qualified findings or independent tests. Original V12/V20 family classifications are transcribed without upgrading them. Recent failed searches cannot erase earlier useful references.

Retained anchors include V16/V17 GIFT opening intelligence; V33 price/GIFT daily direction; V34 predicted-gap/historical-session direction; V33 daily RTH RV5 HAR; V27 GIFT total QV; V34 HAR future-range paths; distinct weekly/monthly V23/V26 endpoint laws; V25 weekly return-distribution mixture; raw-IV risk; Gaussian EGARCH and ordinary refreshed Gaussian future-risk references. V35 adds stronger HAR event benchmarks and two uncertain secondary leads while recording all six failed-to-qualify primary decisions.

The cumulative lesson is target- and clock-specific: opening intelligence can be useful before the cash open; intraday direction remains hard; volatility/movement scale is more persistent; static calibration can improve distribution scores without adding market information; source timing, stronger parents, independent outcome counts and exposed-history selection determine what we can honestly claim. None of these 35 versions is an independent prospective validation of the others.

{refs('knowledge/legacy-cumulative-reported-leaders.csv.gz','knowledge/legacy-cumulative-recovered-registrations.csv.gz','knowledge/source-cumulative-hypothesis-registry.csv','knowledge/source-cumulative-information-registry.csv')}''')
    report('19-negative-register',f'''The separate cumulative negative/limitation register contains **{kr['negative_and_caution_records']}** records. Version-level caution rows are coverage records, not claims that every idea in that version failed. Source-authored family failures retain their original reason. Specific V35 failures identify practical size, stronger benchmark, dependence uncertainty, calibration and selection limits.

The main V35 negative findings are: conditional expansion gains are too small and uncertain; contraction loses to better calibration; conditional bridge shape loses to a static bridge; timing adds no robust allocation value at a common risk budget; OI adds no qualified magnitude/barrier advantage; predicted range states do not fix direction; direct realized-range HAR's point gain is concentrated and does not pass full-law/path guards; no qualified new memory model appears.

Older limitations remain precise. The V27 November 30 addendum identifies a full-sample closing-component scaling leak in one old H02 component recipe; its causal training-only correction is retained and does not reverse the failed conclusion or invalidate all V27 models. V26's fully corrected weekly worst-environment pipeline remains blocked by missing original international/GIFT feature/error states; a location-only replay is a different estimator. V31's 0/16 and V32's 0/72 new primary nonqualifications remain separate historical facts, not evidence that all forms of asymmetry/calibration are impossible.

Data-blocked ideas include intraday chain/Greeks/dealer data, original historical delivery receipts not recovered, unavailable sector granularity/current SENSEX and unavailable source markets. Failure to recover a valid input is not "no predictive information." Small samples and selection instability are not proof of a zero economic effect.

{refs('knowledge/negative-findings-register.csv','audit/implementation-notes.json')}

{priorlink(ROOT/'artifacts/nifty_forecast_v27/2026-11-30/run-001/V27_STATISTICAL_REVIEW_ADDENDUM.md','Exact V27 correction and scope')}''')
    report('20-model-inventory',f'''The model inventory contains **{kr['specific_model_records']}** exact model/target anchors. Clock, horizon, target and population are part of model identity; the lowest number from each row cannot be combined into a fictional best model.

Daily opening: V16 `gift_raw` at 08:55 has 220/248 correct (**88.7097%**) and Brier **0.100841453** on its own opening population; V17 `raw_overnight` Brier **0.100795** is a distinct law. V33 daily price/GIFT direction has **160/217 correct (73.7327%)**, Brier **0.188501044**. V34 predicted-gap/historical-RTH A4 has **156/217 (71.8894%)**, Brier **0.192157952**, retaining **94.0537%** of V33's specified Brier skill relative to neutral. This is descriptive retention, not causal attribution. V34's A7 **0.189841873** does not replace V33.

Daily risk: V33 RTH subsampled RV5 HAR QLIKE **0.178833** on 217 dates, V27 GIFT-informed total QV **0.265910** on 265 origins, and V34 intraday future QV1 HAR **0.219028** on the primary 216-date plane remain separate. V34 coherent log-range CRPS **0.000923198** is not arithmetic-range CRPS. V35's HAR-derived expansion probability is a stronger threshold benchmark from the old law.

Weekly endpoint reference: native 09:10 V23 direction Brier **0.218097385**, CRPS **0.010115620** on 265 origins; premarket 08:55 reference **0.238112885/0.010308547** on 265; previous-day 17:00 **0.239416318/0.010697647** on 263. V25's protected 75/25 VAR return mixture has CRPS **0.010063532** versus V24 **0.010071630**, a small uncertain distribution gain, not a stronger directional claim. Raw-IV risk remains separately identified.

Monthly endpoint reference: native 09:10 V23/V26 sign Brier **0.210495797**, CRPS **0.022751327** on 217 origins; premarket 08:55 **0.250000000/0.025542840** on 217; previous-day 17:00 **0.250000000/0.025641868** on 216. The distinct `V24_StudentGJR_sign_path` preserved by V26 has endpoint CRPS **0.022693259**, not the V23 sign-law CRPS. Gaussian EGARCH and ordinary refreshed Gaussian future-risk references retain their original monthly populations/planes; V26's monthly expansion Brier **0.151577** and volatility MAE **0.032533** have wide uncertainty and only 11 disjoint monthly outcomes in that diagnostic. The exact V30 `completed_Gaussian_filter` at **18:15**, C21, keeps parameters/donors fixed while consuming the completed current return; its future-volatility CRPS is **0.021963**, QLIKE **0.170502**, on 217 origins. This control is not available at 15:00. V30's protected raw-IV C5 parent at 18:15 retains future-volatility CRPS **0.026510**, QLIKE **0.297860**, on 265 origins; these C-window values do not replace the original fixed-window target scores.

No protected reference is labeled independently prospective or automatically tradable. The source-specific inventory provides exact inputs, artifacts and limits rather than one pooled best score.

{refs('knowledge/protected-model-inventory.csv','knowledge/findings-register.json','knowledge/version-coverage-V1-V35.csv')}''')
    report('21-candidates',f'''**No V35 primary candidate is accepted. No production, scheduler, operational forecast, order or capital change is made.** The exact six specifications, feature columns, frozen practical thresholds, gate definitions and full decisions are retained even when they fail.

{table('evidence/primary-final.csv',['hypothesis','candidate','parent','gain','practical_threshold','calibration_preserved','passes_all_registered_gates','classification'])}

The evidence classes are kept explicit. Strong retrospective evidence requires every registered gate; no new primary qualifies. Promising retrospective evidence cannot be manufactured from post-hoc secondary selection. Small uncertain improvement describes H1 and the direct realized-range HAR point lead, with their exact failures retained. Failed hypothesis describes H2–H6 in their registered forms. Data/pipeline-blocked describes unavailable valid inputs or missing exact estimator states, distinct from a negative predictive result.

The realized-range HAR and coherent mean-preserving variance-spread 0.8 remain **secondary research leads**. The former needs a stable gain beyond influential dates, uncertainty and distribution/path guards; the latter needs a predeclared coherent all-target calibration test. Neither is an operational candidate. An appropriate genuinely new step is a frozen prospective issue-time evaluation of these limited mechanisms on later untouched dates, with original delivery receipts and richer native data only when authentic. The 516 retained post-freeze observations were not used to quietly turn this into validation.

{refs('candidate-specifications.json','registration.json','candidate-registration.json','timing-registration.json','secondary/HAR-nomination.json','evidence/primary-final.csv')}''')
    report('22-reproducibility',f'''The archive contains the user mission, intake registration, exact V34 replay, frozen development decisions, authentic feature/target additions, source lineage and availability references, every new fitted state/normalizer/nested choice, exact empirical laws or reconstructable recipes, forecasts, primary and secondary scores, failed experiments, 199 primary and 199 secondary conditional worlds, block uncertainty, coherent path examples, cumulative knowledge records and five exportable figures.

The frozen window is 2025-01-01 through 2026-11-17, with 466 authentic sessions. No pre-2025 warm-up/fit, post-freeze observation or 2027 label enters a new fit. The preserved post-freeze inventory has 90 series/516 observations, zero used. The original 25-minute sector and constituent-source restrictions remain. Missing minute intervals are excluded, not interpolated; missing past covariates are imputed using training-only statistics. Both special sessions use actual schedules.

New code uses Python, NumPy/pandas/SciPy/scikit-learn and Matplotlib with deterministic seeds. It reuses hashed pure fit/math routines from V34 while keeping every old write path untouched. Code is snapshotted inside this archive. `reproduce.py` runs the dependency order into a **new directory within the repository**, using the frozen predecessors; it refuses an existing output directory. The sealed canonical path rejects further writes. Reproduction preserves conditional-parent scope rather than pretending old transformed sources were refitted in every raw-market world.

Run `C:/Python3/python.exe -X utf8 -W ignore -m research.nifty_forecast_v35.reproduce --output artifacts/nifty_forecast_v35/reproduction-001` from the repository, with OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and PYTHONDONTWRITEBYTECODE=1. A `--dry-run` checks the plan without fitting. The full program runs development before actual scoring, every engine/timing world before control augmentation, secondary risk preparation before its worlds and summaries, and validation/custody/figures/reports before sealing. It never updates operational root summaries from a reproduction output.

Independent substantive validation passed **{val['checks']}** checks; all **{cust['predecessors_checked']:,}** predecessor file records are unchanged. Markdown links, structured payloads, array schemas, source dependencies, figure render review, required 22 categories and 18 answers are checked before the final manifest. SHA256 sealing excludes its own circular hash and includes new code snapshot, external code references and frozen source hashes. Figure review checks exported PNGs, with SVG counterparts provided. A separate full rerun has not been performed for V35; its dependency plan is dry-run checked, while exact saved-state and independent score reconstructions supply the reported numerical reproduction evidence.

{refs('source-lineage.csv','source-dependencies.csv','source-lineage-notes.json','environment.json','audit/validation.json','audit/custody.json','audit/final-QA.json','manifest.json','code/research/nifty_forecast_v35/reproduce.py')}

The metadata and manifest describe the final observed archive, rather than promising tests that have not run. Completion is valid only alongside successful final-QA and manifest verification.''')
    for key,title in TITLES:
      target('reports/'+key+'.md').write_text('# NIFTY V35 — '+title+'\n\n'+reports[key]+'\n\n'+LIMIT+'\n\n[Archive index](../README.md) · [All 18 research answers](../V35_CONCLUSIONS.md)\n',encoding='utf-8')
    questions=[
      ('Can we predict future range expansion?','There is useful historical probability discrimination, largely already available from HAR-scaled range distributions. HAR Brier0.152890 beats V34 rich0.156405; the new registered conditional0.150405 improves only0.001272 versus the stronger static-HAR0.151678, below0.0025 and with long-block intervals crossing0. No new qualified expansion model.'),
      ('Can we predict future range contraction?','Volatility-state and static probability calibration help, but H2 conditional0.159318 loses to HAR-static0.153472 and the bounded price/state0.151808. It fails; improved historical-frequency comparison alone is insufficient.'),
      ('Do these forecasts outperform HAR-derived probabilities?','Some secondary point scores do, but none of the six primary candidates satisfies all gates against the strongest eligible controls. H1 adjusted conditional rank0.21 and practical gain below0.0025 prevent qualification.'),
      ('Can we forecast when the next large movement is likely?','We can produce coherent band-risk and censored touch probabilities; the new fixed-budget allocation has error0.040307 versus HAR0.040020, so no reliable additional timing intelligence is established. There are864 forecasts but216 dates, not864 independent events.'),
      ('Does volatility compression provide incremental predictive information?','It contributes to the fitted expansion model: removing it worsens Brier0.150405 to0.154324. But quiet states show only9.46% expansion and37.50% contraction; the strongest HAR benchmark and uncertainty gates still defeat a qualified new claim.'),
      ('Can we identify future trending or range-bound behavior?','HAR-derived trend/reversal Brier0.121725/0.058078 beats history0.122896/0.059021. Range-bound HAR0.195404 loses to shallow-tree0.193688. These are small secondary comparisons; trend magnitude does not identify direction.'),
      ('Can we outperform the existing HAR future-risk models?','The development-nominated realized-range extension gives direct QV1 QLIKE0.206249 versus exact HAR0.219028 and old context0.217710. Both21/42-session paired intervals cross0; full-law CRPS is worse; one date contributes152.56% of net gain; the coherent remaining-path transfer loses. It is an uncertain secondary point lead.'),
      ('Does F&O data improve magnitude forecasts?','Registered H5 fails: magnitude0.063524 versus non-OI0.063419. Secondary expansion0.148364 is retained without a new primary claim. OI barrier logistic0.023120 loses to HAR touch0.012597 at OI peaks; small OI increments lack robust paired evidence.'),
      ('Do technical indicators provide better risk information than directional information?','There is more evidence for scale/state relevance than a dependable sign advantage: technical expansion Brier0.149068 and realized-range HAR improve some point metrics, while gated direction0.253877 loses to neutral0.25. This is target-specific retrospective evidence, not a universal claim about all indicators.'),
      ('Do seven-session memory features help future movement prediction?','They show small secondary expansion scores0.149433–0.150192, while the best memory magnitude0.063433 still loses to non-memory conditional0.063419. Contraction memory0.161796–0.162614 loses to strong price/state0.151808. No qualified new memory finding.'),
      ('Can we improve future high and low distributions?','The registered conditional shape generally worsens them: high CRPS about0.000874 versus HAR0.000871; low about0.000900 versus0.000893. Static bridge1.2 and coherent spread0.8 improve selected margins, but no predeclared all-target qualified joint replacement is established.'),
      ('Can we improve future drawdown and excursion forecasts?','HAR scaling from V34 remains useful and is exactly reproduced. V35 conditional drawdown/excursion underperforms its strong controls. Mean-fixed coherent QV-spread0.8 yields remaining-session high/excursion CRPS gain0.000009184, while drawdown/low intervals cross0; secondary only. Initial-to-high and trough-to-peak runup stay distinct.'),
      ('Can we calibrate future range probabilities reliably?','A small static family improves selected proper scores, but calibration is target-specific. Mean-fixed range spread0.8 lowers CRPS0.000929189 to0.000909948 while nominal80%/90% coverage falls to77.23%/87.41%. Mean-fixed variance spread0.8 improves CRPS and overcoverage without changing QLIKE. No universally reliable joint calibration is established.'),
      ('Do predicted movement states improve directional forecasting?','No. The predicted high-expansion gate selects789/3456 cases22.83%; inside it direction Brier0.258230 loses to neutral0.25, and full-population Brier0.253877 also loses. Matched-count random controls and the infeasible realized-state oracle remain diagnostics only.'),
      ('Which findings survive the strongest comparators?','No new V35 primary hypothesis qualifies. The strongest retained historical references remain opening GIFT/price intelligence, target-specific HAR/IV/risk laws and exact weekly/monthly laws. HAR-derived expansion probabilities improve the benchmark versus old classifiers. Secondary mean gains do not constitute qualified replacements.'),
      ('Which findings remain merely exploratory?','Realized-range HAR direct-QV gain, F&O/technical/GIFT source expansion readouts, small memory effects, behavior/OR continuation comparisons, static/coherent calibration and full-session IV/GIFT diagnostics. The seven-HAR null follow-up is explicitly post-hoc; raw rank0.005 does not repair long-block or distribution failures.'),
      ('What have we learned cumulatively across all35versions?','Forecast objective, information clock and strong parent matter more than a high selected accuracy. V16 opening 220/248 (88.71%) and V33 daily 160/217 (73.73%) are not general intraday sign accuracy. V34 gap baseline 156/217 (71.89%) explains much retained daily skill; post-open direction remains unqualified. Risk persistence/calibration are more useful historical leads. The62-record findings register,74negative/caution records and35version coverage preserve this distinction.'),
      ('What genuinely new research opportunity remains?','Freeze a small coherent range/variance calibration design and the realized-range HAR mechanism before untouched future issue dates, retain authentic publication receipts, collect richer native inputs only when available, and score direct risk, path margins and direction separately under whole-date uncertainty. The current post-freeze inventory was left unused. Repeating broad searches on the same2025–2026 history cannot create independent validation.')]
    # Make prose spacing readable while keeping exact source model identifiers in data tables.
    import re
    def readable(text):
      text=re.sub(r'(?<=[A-Za-z%])(?=\d)', ' ',text);text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text);text=re.sub(r'\b(V|H|QV|RV)\s+(\d+)',r'\1\2',text);text=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',text);return text
    conclusions='# NIFTY V35 — All 18 final research answers\n\n**Zero of six new primary hypotheses qualifies.** The stronger HAR benchmark is retained, with uncertain secondary leads labeled separately.\n\n'
    for i,(q,a) in enumerate(questions,1):conclusions+=f'## {i}. {readable(q)}\n\n{readable(a)}\n\n'
    conclusions+=LIMIT+'\n\n[Archive index](README.md) · [Executive findings](reports/01-executive.md) · [Primary decisions](evidence/primary-final.csv) · [Cumulative findings](knowledge/findings-register.csv)\n';target('V35_CONCLUSIONS.md').write_text(conclusions,encoding='utf-8');save('final-questions.json',[dict(number=i+1,question=readable(q),answer=readable(a)) for i,(q,a) in enumerate(questions)])
    index='# NIFTY V35 — Movement magnitude, range, timing and market behavior\n\nCompleted frozen-window research; **0/6 new primary hypotheses qualify**. Stronger HAR-derived probabilities explain why old frequency-only comparisons were insufficient. Realized-range HAR and coherent static calibration remain uncertain secondary leads.\n\nStart with [the executive findings](reports/01-executive.md) or [all 18 answers](V35_CONCLUSIONS.md).\n\n| Required category | Report |\n| --- | --- |\n'
    for i,(key,title) in enumerate(TITLES,1):index+=f'| {i} | [{title}](reports/{key}.md) |\n'
    index+='\n'+LIMIT+'\n\n[User mission](MISSION.md) · [Primary decisions](evidence/primary-final.csv) · [Findings register](knowledge/findings-register.csv) · [Negative register](knowledge/negative-findings-register.csv) · [Reproducibility manifest](manifest.json)\n';target('README.md').write_text(index,encoding='utf-8')
    if OUT==CANONICAL.resolve():
      path=OUT.relative_to(ROOT).as_posix();(ROOT/'NIFTY_V35_RESEARCH.md').write_text(f'''# NIFTY V35 research

Completed frozen 2025-01-01–2026-11-17 study: **0/6 new primary hypotheses qualify**. HAR-derived expansion probability Brier 0.152890 beats V34 rich 0.156405; the new conditional 0.150405 gains too little versus stronger HAR control 0.151678. The realized-range HAR point QLIKE gain 0.219028→0.206249 remains uncertain: long-block intervals cross zero, CRPS is worse and the gain is concentrated in one date. No operational change.

[Complete archive]({path}/README.md) · [Executive findings]({path}/reports/01-executive.md) · [All 18 answers]({path}/V35_CONCLUSIONS.md) · [V1–V35 findings]({path}/knowledge/findings-register.csv) · [Negative findings]({path}/knowledge/negative-findings-register.csv)

All observations are research-exposed; no prospective validation or trading-profit claim.
''',encoding='utf-8');(ROOT/'NIFTY_RESEARCH_KNOWLEDGE_BASE.md').write_text(f'''# NIFTY research knowledge base — V1 through V35

The cumulative register preserves exact model, clock, target, inputs, evaluation population, measured performance, strongest comparator, limitations, reproduction status and evidence references. It distinguishes specific estimators from family-level findings and recovered leader catalogs.

- [Findings register: {kr['findings']} records]({path}/knowledge/findings-register.csv)
- [Findings as JSON]({path}/knowledge/findings-register.json)
- [Negative findings and limitations: {kr['negative_and_caution_records']} records]({path}/knowledge/negative-findings-register.csv)
- [All 35 versions]({path}/knowledge/version-coverage-V1-V35.csv)
- [Protected model inventory: {kr['specific_model_records']} model/target anchors]({path}/knowledge/protected-model-inventory.csv)
- [777 historical leaders, a recovery catalog]({path}/knowledge/legacy-cumulative-reported-leaders.csv.gz)
- [479 recovered registrations]({path}/knowledge/legacy-cumulative-recovered-registrations.csv.gz)
- [V35 executive findings]({path}/reports/01-executive.md)

Opening GIFT intelligence, daily price/GIFT direction, daily RV5 HAR, V27 total QV, V34 future-path risk, weekly/monthly endpoint laws, raw-IV and Gaussian EGARCH references remain separate. No cross-clock best scores are assembled into a fictional model. Prior findings are not erased by later failed searches. All 2025–2026 history is exposed, and no retrospective record is automatically prospective or tradable.
''',encoding='utf-8')
    kb='''# Cumulative NIFTY knowledge — frozen V35 snapshot

[Findings](findings-register.csv) · [Negative findings](negative-findings-register.csv) · [All 35 versions](version-coverage-V1-V35.csv) · [Exact model inventory](protected-model-inventory.csv) · [V35 executive report](../reports/01-executive.md)

This archive snapshot remains immutable. The repository-level NIFTY_RESEARCH_KNOWLEDGE_BASE.md is a navigation pointer that may advance to a later research version; it is excluded from V35 external immutable hashes. All model records and original evidence remain preserved here.
''';target('knowledge/README.md').write_text(kb,encoding='utf-8')
    save('navigation-pointers.json',dict(repository_index='NIFTY_RESEARCH_KNOWLEDGE_BASE.md',immutable_snapshot='knowledge/README.md',policy='Root cumulative index is a mutable navigation pointer; all V35 model/findings records and the archive snapshot are immutable.'))
    save('report-inventory.json',dict(required_categories=22,files=[dict(category=i+1,title=title,path='reports/'+key+'.md') for i,(key,title) in enumerate(TITLES)],final_questions=18,format='Established repository Markdown with source CSV/JSON/NPZ and standalone PNG/SVG scientific figures',publication='Local research archive only; no external publication or operational update'))
    print('22 source-backed reports,18answers and archive indices written',flush=True)

if __name__=='__main__':run()
