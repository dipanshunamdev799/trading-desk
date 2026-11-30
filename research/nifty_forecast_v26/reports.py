"""Answer-first V26 reports from the final inspectable casebooks."""
from .common import *
import re

def csv(name):return pd.read_csv(OUT/name)
def table(f,cols=None):
    f=f if cols is None else f[cols]
    def cell(v):
        if pd.isna(v):return '—'
        if isinstance(v,(float,np.floating)):return f'{v:.6f}'
        return str(v).replace('|','/')
    return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in f.itertuples(index=False,name=None))+'\n'

def main():
    e=csv('analysis/endpoint-summary.csv');end=e[e.scope.eq('combined')];p=csv('analysis/path-summary.csv');p=p[p.scope.eq('combined')]
    event=csv('analysis/event-summary.csv');event=event[event.scope.eq('combined')];trans=csv('transitions/summary.csv');trans=trans[trans.scope.eq('combined')]
    canonical=csv('transitions/canonical-summary.csv');canonical=canonical[canonical.scope.eq('combined')]
    original='The original evaluation population remains **265 weekly origins (173 earlier,92 later;53 disjoint windows)** and **217 monthly origins (141 earlier,76 later;11 disjoint windows)**. All history is research-exposed; no simulation,bootstrap or extra forecast row creates independent market evidence.'
    source='[Exact benchmark identities and custody](V26_REPRODUCTION_AND_BENCHMARKS.md) · [Registered ten hypotheses](registration.json)'
    footer='\n\nAll market observations used for historical fitting are from2025–17 November2026; additional completed observations belong to the separate operational lane. No pre2025 fitted state,2027 target,backdated issue or broker order is introduced.\n'
    def doc(n,body):
        def prose(v):
            v=re.sub(r'(?<=[a-z])(?=\d{1,3}\b|20(?:25|26|27)\b)',' ',v)
            v=re.sub(r'(?<=[A-Z])(?=0\.\d)',' ',v)
            v=re.sub(r'(?<=\d)(?=[A-Za-z]{3})',' ',v)
            return re.sub(r',(?=[A-Za-z])',', ',v)
        text=''.join(v if v.startswith('](') else prose(v) for v in re.split(r'(\]\([^\n)]*\))',body+footer));report(n,text)
    doc(5,f'''## Executive Summary

The database separates observed path outcomes from information available before the path. It retains **461 five-session and445 twenty-one-session official OHLC paths**, including early2025 paths whose volatility anchor is unavailable. The conditioning model's eligible geometry populations are441/424 after its stated origin-history requirement; earlier observed outcomes are not silently discarded or filled from2024.

Daily prices remain the466-session official NSE cash record frozen17 November2026. Every path is cumulative log OHLC relative to the previous official close. Its label matures18:00 IST after the last target session. Full support,origin indices,target sessions,cutoff,maturity and eligible past-donor indices are retained. The primary model predicts at09:10 using the archived08:55 input snapshot; historical acquisition/publication reconstruction is not actual past forecast issuance.

The geometry includes signed/absolute endpoints; upside/downside excursions; arithmetic high-low range and close-based maximum drawdown/recovery; positive/negative close-return fractions; longest nonzero-sign run; direction changes; cumulative signed/absolute log variation; unsigned/signed efficiency; realized variance and upside/downside semivariance; largest/top-two daily variance shares and variance HHI; separate overnight/regular squared variation and their cross term; sessions of maximum high/minimum low; session-level first passage with h+1 no-touch sentinel; closing-mark recovery duration/censor flag; closing-mark occupation above/below origin; and first-week contribution to the monthly endpoint. First-week endpoint fraction may exceed[0,1],reverse sign or be undefined near a zero monthly endpoint; it is not forced into a bounded percentage or used as a primary score.

Efficiency is |sum daily log returns|/sum absolute daily log returns, with zero denominator assigned0 and flagged. Scale-free range is (max log high−min log low)/sqrt(sum daily log return²); normalized drawdown uses maximum log close drawdown divided by the same horizon norm. Dividing an arithmetic excursion by annualized volatility without a horizon convention would not be equivalent. Legacy arithmetic range/drawdown definitions remain separately preserved for exact benchmark comparisons. Bounded overnight share uses sum gap²/(sum gap²+sum regular²); close-to-close squared variation also includes2×gap×regular, so these components do not falsely sum to total close variance.

The intraday companion adds authentic observed minute-close occupation rather than treating daily-close occupation as continuous market time:23 cached monthly files contain174,137 unique minute OHLC quotes,zero duplicates/conflicts;174,127 eligible index-session quotes are retained and10 after-hours bars excluded. All466 official dates have quotes;463 have complete expected coverage and three dates—25 March,4 April and23 April2025—each miss one minute. Complete-window coverage is446/461 weekly and407/445 monthly; minimum observed coverage is99.9467%/99.9619%,mean99.9983%/99.9982%. Every original evaluation window—265/265 weekly and217/217 monthly—has100% eligible minute coverage;partial windows are earlier diagnostic observations. Observed fractions are retained with coverage,while strict complete-minute fractions remain missing if any required bar is absent. Nothing is forward-filled. Official cash circulars verify the60-minute21 October2025 session and70-minute8 November2026 session,avoiding the incorrect assumption of375 observations every session. One-/five-minute QV sums and overnight squared gaps remain separate from close-return realized volatility. Twenty-five independent quote/QV checks matched within8.33e−17.

High/low ordering inside a daily or minute candle is not inferred. Recovery duration is finite-window/right-censored closing-mark duration,not eventual recovery time. The new actual minute outcomes never enter original forecasts as features.

[All observed labels](database/all-observed-geometry-labels.csv.gz) · [Model-aligned geometry](database/geometry-labels.csv.gz) · [Feature/eligibility contract](database/contract.json) · [All-outcome coverage](database/all-observed-geometry-contract.json) · [Intraday coverage](database/intraday-geometry-coverage-summary.csv) · [Minute source receipts](database/intraday-geometry-receipt.json)
''')
    focus=['unconditional_joint','volatility_joint','momentum_joint','positioning_joint','breadth_joint','joint_joint','geometry_tilt','independent_scale_shape','fixed_scale_shape','independent_days','temporally_shuffled','zero_gjr_control']
    doc(6,f'''## Executive Summary

The tested state-conditioned geometry models do not establish a reliable scale-independent forecasting advantage. Absolute range can improve while normalized range and efficiency deteriorate; this is why scale and shape cannot be treated as the same target. {original}

{table(p[p.model.isin(focus)].sort_values(['horizon','normalized_range_crps']),['horizon','model','range_crps','normalized_range_crps','efficiency_crps','variance_hhi_crps','rv_mae'])}

Six fixed information families compare unconditional history,volatility,momentum,positioning,breadth and a joint state. Inputs are origin-known past RMS/IV ratio,momentum5/21,past efficiency/variance concentration,financial rotation,equal-weight spread,FII positioning/HHI,corporate reaction,breadth and lagged guarded constituent-contribution concentration. Kernel transforms use only past mature donors,bandwidth1 and50% uniform shrinkage; duplicate features are canonicalized. The geometry-tilt model fits three standardized targets—efficiency,normalized range and variance HHI—with Ridge125 and tilt strength0.25,then conservatively combines the tilt with the historical conditional law. Realized future geometry is a label,never an origin predictor.

Joint sampling retains each donor's future-risk ratio together with its normalized shape. The independent scale-shape control deliberately breaks that pairing; fixed-scale shape uses an explicitly degenerate future-RV approximation. Equal normalized-geometry scores between joint/independent/fixed-scale arms are a useful invariance consequence because their shape donor support is the same,not three independent discoveries. Temporal shuffling preserves cumulative endpoint,close-return RV and efficiency while changing order-dependent excursions and persistence; it tests a distinct property.

{table(csv('analysis/scale-shape-associations.csv'))}

Those correlations are between realized outcomes,not forecasting or causal evidence. The additional realized-risk-stratified table is also an outcome-conditioned diagnostic; future risk never becomes a forecast-origin feature. Primary paired family intervals against unconditional,volatility-only and strongest protected path laws are retained. The39-world refit/reselection null does not support the small selected range gain; normalized range deteriorates. Generic path simulation,efficiency,Markov states and historical matching already appeared beforeV26; the incremental questions here are scale-shape dependence,matched component attribution and chronological geometry forecasting.

[Scale/shape scores](analysis/path-summary.csv) · [Matched family intervals](analysis/path-family-intervals.csv.gz) · [Realized-risk strata](analysis/realized-risk-conditioned-shape.csv) · [Falsification](V26_VALIDATION_AND_FALSIFICATION.md)
''')
    doc(8,f'''## Executive Summary

Gaussian-likelihood EGARCH is a favorable **historical risk candidate**,not a validated replacement. Its monthly volatility MAE is0.032533 versus protected GJR0.033179,and25% expansion Brier0.151577 versus protected Student-EGARCH0.172872. However,the seven-arm family intervals include zero: expansion gain0.021296 has21/42-block intervals[−0.029872,+0.072464]/[−0.028329,+0.070921],and volatility-MAE gain0.000646 has[−0.011310,+0.012603]/[−0.009856,+0.011149]. {original}

{table(trans,['horizon','model','rv_mae','rv_crps','variance_qlike','rv_cover80','rv_width80','expand25_brier','expand50_brier','contract20_brier'])}

Volatility levels,errors and widths are annualized decimal volatility:0.01 is one volatility percentage point. Endpoint/range scores use arithmetic-return units;normalized geometry is dimensionless. Gaussian EGARCH uses the same20 chronological monthly training windows and parameter bounds as the Student control,with the correct Gaussian likelihood/filter E|Z|=sqrt(2/pi). All20 fits succeeded. The Student6 control retains its own0.75 expected absolute innovation. Future simulation uses each fitted recurrence consistently; the Gaussian intercept adjustment compensates the frozen predecessor simulator's0.75 convention without editing predecessor source. Common1,024-scenario streams and full OHLC recipes preserve exact finite laws. Raw-IV and75%IV/25%past-RMS variance-mixture simulations are separately identified from protected point/Bernoulli risk systems.

{table(csv('transitions/factorial-summary.csv'),['horizon','model','rv_mae','rv_crps','variance_qlike','expand25_brier'])}

The2×2 diagnostic shows that simply putting Gaussian shocks into the Student-fitted recurrence does not reproduce the Gaussian-fit improvement. Monthly Gaussian-fit/Student-noise has RVMAE0.032178 and expansion Brier0.157150; Student-fit/Gaussian-noise has0.037366/0.169410,versus Student-native0.036720/0.166967. The fitted likelihood/filter state accounts for more of this point difference,while the driver distribution still matters. Crossed arms intentionally retain their fitted-family recurrence centering and are explicitly mismatched-calibration diagnostics,not newly optimized production candidates or pure tail-only causal effects.

Canonical comparisons preserve exact archived V14 trailing RMS,its210-origin matured risk-quantile pool,>= expansion and<= contraction boundaries,all-origin two-future-half high-volatility persistence,and low-initial-risk eligibility for high-state entry. V26's separate252-path high-state quantile and initially-high-gated persistence are different targets; their tables are labeled separately. Canonical entry is missing outside the initial risk set,not a rewarded known-false outcome. A preflight mistakenly treated missing eligibility as a true boolean; the failed check and corrected diagnosis are retained without changing any forecast law or fit.

{table(canonical[canonical.horizon.eq(21)&canonical.event.isin(['expand25','expand50','contract20','high_state','enter_high','persist_high'])],['model','event','n','event_rate','mean_probability','brier','log_loss'])}

The four protected identities remain distinct: weekly offshore/domestic volatility MAE0.036469;weekly fixed-IV/RV expansion Brier0.152707;monthly GJR volatility MAE0.033179;monthly Student-EGARCH expansion Brier0.172872. Point volatility,transition probability,RV distributions and endpoint direction can rank the same model differently. Risk improvement does not imply directional improvement or a complete joint law for a point-only reference.

[Canonical event definitions and checks](transitions/canonical-receipt.json) · [Canonical scores](transitions/canonical-summary.csv) · [Canonical intervals](transitions/canonical-paired-intervals.csv.gz) · [Strong-reference intervals](transitions/strong-reference-intervals.csv.gz) · [Gaussian fits](transitions/gaussian-monthly-fits.json)
''')
    marginal=event[(event.source=='marginal')];pivot=marginal.pivot(index=['horizon','event'],columns='model',values='brier').reset_index()
    counts=marginal[marginal.model.eq('frequency')][['horizon','event','n','event_rate']];pivot=pivot.merge(counts,on=['horizon','event'])
    doc(9,f'''## Executive Summary

V26 does not establish that directional persistence is generally easier to predict than endpoint direction. Several transition/risk events improve against an unconditional frequency point estimate,but many scale-free persistence targets fail their stronger controls,and rare-event Brier scores cannot be compared with balanced endpoint Brier. Monthly high efficiency occurs in7.834% of original origins;persistent upward/downward movement in2.765%/5.069%. These overlapping event counts are not independent episodes.

{table(pivot,['horizon','event','n','event_rate','frequency','volatility','momentum','joint'])}

Thresholds were fixed before evaluation: efficiency>=0.5 or<=0.2;persistent up/down additionally require the corresponding terminal sign;roughness requires at least65% sign changes;concentration means largest daily variance share>=0.5 or top-two>=0.7;round trip requires normalized range>=2 and efficiency<=0.2. There are **zero observed round-trip events** under the registered definition in both original panels. Its small numerical Brier is therefore not evidence of event discrimination,and the threshold was not loosened retrospectively to find successes. The same concentration cutoff also has very different weekly/monthly base rates,80.377% versus1.382%,so absolute scores across horizons are not comparable evidence of skill.

Marginal models use historical frequency,volatility-only,momentum and joint state families with the same fixed regularization,half-shrinkage and probability bounds. High-state entry/persistence have explicit eligible-risk-set counts. These marginal Bernoulli laws are not silently combined into a coherent OHLC law. The path generators' event probabilities are separate projections from their actual shared supports/weights.

The original recovery category is an any-window dip followed by a nonnegative endpoint. A separately registered late completeness control tests an explicitly initial move: first one session weekly or first five monthly crosses half the origin horizon-risk scale,followed by recovery/reversal at the endpoint. Its4,820 forecasts preserve the initial qualifier without relabeling the earlier category. It is outside the frozenH10 selector. Daily closing occupation and censored closing recovery duration remain proxies for those specific observations; the minute companion separately measures observed quote-close occupation.

[Marginal event scores](analysis/event-summary.csv) · [Increment beyond volatility](analysis/event-volatility-incremental-intervals.csv.gz) · [Risk-set counts](analysis/eligible-high-regime-events.csv) · [Initial recovery definitions](initial-recovery/registration-amendment.json) · [Initial recovery cases](initial-recovery/cases.csv.gz)
''')
    doc(10,f'''## Executive Summary

Coherent complete-law construction prevents incompatible endpoint/risk claims,but does not itself create forecasting gains. V26 produced7,230 original-horizon joint/endpoint laws across15 fixed arms and9,276 genuinely chronological first-stage geometry forecasts. The historical path models do not beat the strongest protected full-path references broadly. {original}

{table(p[p.model.isin(['historical_raw','unconditional_joint','geometry_tilt','independent_scale_shape','independent_days','temporally_shuffled','direct_sign_joint','conservative_path_mixture','zero_gjr_control'])],['horizon','model','range_crps','rv_mae','drawdown_crps','normalized_range_crps','efficiency_crps','joint_variogram'])}

Each conditional historical law retrieves at most252 fully matured path starts,with at least34 required. Six conditioning families,geometry tilting,independent scale/shape,fixed future scale,independent days and temporal shuffling retain exact specifications. Each sampled law has1,024 common-random scenarios. The direct-sign law reweights the same complete support to the protected parent's positive probability when feasible; its matching Brier is inherited mechanically,not new direction discovery. The conservative mixture combines75%zero-GJR and25%geometry-tilt full paths,retaining2,048 scenarios with their actual mixture weights. CRPS is computed from the mixed law,not averaged from component scores.

Complete OHLC supports are saved for unconditional joint,geometry tilt and independent scale/shape; every other support is reconstructible from dated donor indices,origin anchors,permutations,fits,seed and full-support hash. All endpoint,range,drawdown,volatility,efficiency and barrier outcomes of a joint claim use exactly that support and weights. H-specific historical retrievals are coherent within each horizon; separate5/21 retrievals are not falsely claimed toshare one21-session prefix. The V25 sequential controls retain their original shared-prefix construction.

The joint variogram score uses a fixed six-variable vector scaled by eligible origin risk. It is a proper but not strictly identifying dependence score; it is interpreted alongside marginal CRPS/calibration rather than as unique proof of the joint distribution. Future realized volatility is used only to normalize completed donor geometry and define outcome diagnostics. No recipient's future scale or actual future market-state path enters a forecast.

[Full-support contract](primary/contract.json) · [Every endpoint law](primary/laws.npz) · [Every path recipe](primary/path-recipes.json.gz) · [Chronological states](models/fitted-states.json.gz) · [Joint/path leaderboards](analysis/leaderboards/12-joint-market-paths.csv)
''')
    selected=end[end.model.isin(['V23_direction','V24_distribution','V25_direct75_VAR25','V23_sign','V24_rolling','V24_StudentGJR_sign_path','direct_sign_joint','stack_geometry','stack_geometry_magnitude','stack_risk_only'])]
    doc(11,f'''## Executive Summary

Chronologically predicted geometry does not establish an endpoint improvement over the protected parents or the risk-only stack. Small favorable weekly point estimates remain visible: risk-only stacking has Brier0.217366 versus parent0.218097,but its21/42-block family gain intervals[−0.007091,+0.008555]/[−0.005413,+0.006876] include zero. Monthly geometry stacks deteriorate. {original}

{table(selected.sort_values(['horizon','brier']),['horizon','model','brier','crps','auc','mae','rmse','coverage80','width80'])}

The second stage uses the saved geometry forecast made at each historical origin,not realized future efficiency,range,variance concentration or trend classes. Its first-stage inputs themselves use earlier fully matured donor windows and training-only transforms. Second-stage fits admit only the last126 matured parent forecasts,require34,and retain the identity parent during warm-up. Fixed Ridge125,half-shrinkage,sign correction bounded±0.05 and log-width factor bounded[0.8,1.2] prevent a retrospective weight/penalty search. Sign and magnitude are separate arms; a width map around a nonzero parent median can also affect positive probability,so it is not described as a pure sign-invariant transformation.

The risk-only stack uses predicted RV/range/drawdown. Geometry adds predicted efficiency,normalized range,variance HHI and excursion imbalance. Weekly geometry-sign Brier0.222578 is worse than parent;geometry-magnitude0.217856 is a small favorable point but CRPS0.010073 does not beat the V25 direct/VAR0.010063532. Monthly geometry-sign0.215965/0.023013 and geometry-magnitude0.213156/0.022941 remain worse than the protected sign parent0.210496/0.022751. Direct-sign path reweighting reproduces parent Brier by construction while worsening endpoint CRPS,weekly0.010717/monthly0.023359.

Endpoint-only stacks do not claim coherent new OHLC distributions. Their point gains are outside the four-armH10 geometry selector's null coverage; bounded V26 intervals do not remove accumulatedV1–V26 research exposure. The separate scheduled-structure track's monthly point gain is also retained,with its later-cohort reversal and wide intervals in report12.

[Stack definitions and causal features](stack/contract.json) · [Complete stack laws](stack/laws.npz) · [All dated second-stage fits](stack/fitted-states.json) · [Increment beyond risk-only](analysis/stack-risk-incremental-intervals.csv) · [All endpoint family intervals](analysis/endpoint-family-intervals.csv.gz)
''')
    doc(15,f'''## Executive Summary

No universalV26 champion is established. Gaussian EGARCH and some simple risk controls have favorable risk point estimates;protected direct endpoint models remain the reference for direction/distributions. The twelve leaderboards keep objectives,units,clocks and original populations separate. {original}

{table(end.sort_values(['horizon','brier']),['horizon','model','n','disjoint_n','brier','crps','auc','log_loss','mae','rmse','coverage80','width80'])}

The twelve boards cover weekly/monthly direction,weekly/monthly distributions,volatility levels,volatility transitions,ranges,directional persistence,drawdown/recovery,barriers,scale-independent geometry and joint paths. Full earlier/later and original-disjoint scopes,all calendar phases,leave-month-out and outcome-defined extreme-episode exclusions remain inspectable. Extreme exclusions remove every target overlapping the selected event;they do not leave partially exposed overlapping labels. Outcome-defined strata/exclusions are sensitivity diagnostics,not new independent samples.

The point-risk references do not define a complete OHLC law. Neutral08:55 laws are explicitly carried to09:10 with their source clock;unchanged inherited path information is also08:55,while original09:10 endpoint sign weights are identified separately. Every claimed same-clock comparison retains the precise source distinction. Models with no score for a target are not given invented metrics. Low rare-event Brier is not compared to endpoint Brier as though the target base rates were equal.

Canonical old volatility events,additionalV26 regime events,marginal probability regressions,complete joint paths and endpoint-only stacks retain separate casebooks. Source-level formulas for bounded versus unbounded overnight ratios and excursion imbalance are not merged under a shared label. Numerical simulation sensitivity is separate from dependent market-sample uncertainty. The completed39-world null covers its actual four geometry mechanisms,not all arms or cumulative research selection.

[Twelve leaderboards](analysis/leaderboards/01-weekly-direction.csv) · [Endpoint calibration](analysis/endpoint-reliability.csv) · [Mean/median forecasts](analysis/endpoint-return-moments.csv) · [Cohorts and disjoint scores](analysis/endpoint-summary.csv) · [All phase/month/episode checks](analysis/endpoint-stability.csv.gz) · [Path intervals](analysis/path-family-intervals.csv.gz) · [Canonical risk transitions](transitions/canonical-summary.csv)
''')
    doc(16,f'''## Executive Summary

**V26 does not establish that general market-path geometry is reliably easier to forecast than direction,or that geometry forecasts improve the strongest endpoint laws.** It does explain the V25 range result more precisely,identifies a promising Gaussian-EGARCH risk point candidate,attributes large probability uncertainty mainly to persistent daily drift,and puts a separate verified forecast-only workflow into operation subject to its documented clock/source/machine gates.

The key scientific distinction is raw range versus scale-free shape. V25 fitted-state VAR monthly range CRPS0.012909 beats the V24 sign-weighted independent-candle point0.013633,but the gain's21/42 family intervals[−0.000431,+0.001879]/[−0.000354,+0.001802] include zero. GJR variance is unchanged by the fitted state-location switch under matched innovations. Mean-reverting states0.012906,random transitions0.012777,independent state innovations0.012842,symmetrized returns0.012743 and fixed excursion scale0.012758 match or beat the fitted-VAR range point. Its normalized-range and efficiency scores are worse than zero-location joint-residual controls. A uniquely useful fitted external VAR transition mechanism is not demonstrated.

New historical geometry paths similarly fail a broad superiority claim. Monthly unconditional joint range CRPS0.018206 falls to0.017862 under geometry tilting,but remains behind protected path references. Its normalized range0.241452 and efficiency0.099498 do not establish a stable scale-free edge;the simple independent-day control has normalized range0.238974 and efficiency0.096421. Positive and negative component results remain visible rather than selecting one favorable statistic.

H10 reconstructed39 block-reordered daily-OHLC worlds plus the observed world,refitting actual geometry kernels/tilts and past-only selection. It preserved43,400 distinct joint laws and52,080 score rows,with reused selector laws explicitly distinguished. Selected monthly range CRPS0.017976544 versus unconditional0.018251374 gives gain0.000274830,but33/39 nulls match/exceed it,bounded rank0.850. Best-four range gain0.001003583 has rank0.750;selected normalized-range gain−0.000775898 and efficiency gain0.000137403 each have rank0.350. Selected endpoint Brier0.312936018 versus0.309639698 and CRPS0.027202467 versus0.027051171 deteriorate. This is a conditional exogenous/risk-nuisance alignment null,not a full economic-world simulation or cumulativeV1–V26 adjustment.

Gaussian-likelihood EGARCH monthly expansion Brier0.151577 and volatility MAE0.032533 improve protected point references0.172872/0.033179,but their family intervals include zero widely. The factorial controls indicate that changing the fitted likelihood/filter state accounts for more of the improvement than simply changing simulated innovation tails. A risk candidate is therefore worth freezing prospectively after exact production verification;there is no basis for silently replacing the established operational model on these exposed point estimates.

Chronological geometry stacking does not rescue direction. The weekly risk-only point Brier0.217366 is slightly below parent0.218097,but the family interval includes zero;monthly geometry stacks worsen. Scheduled positioning interactions achieve monthly0.210420398/0.022663472 versus parent0.210495797/0.022751327,but later-cohort performance reverses and intervals include zero. Six-origin uncertainty attribution finds monthly probability SD20.4993 percentage points from location-only variation versus1.7207 from volatility-only;shrinking location dispersion to5.4239 points does not guarantee better scores. These representative diagnostics are not population estimates.

Implementation evidence is strong within its scope:21,128 endpoint laws/22,956,032 atoms checked by independentCDF integration,maximum discrepancy4.71e−15;an additional3,374 H04 volatility laws separately verified;303,800 scalar projections of all43,400 null law records independently checked;8,680 selector choices/maturity checks;906 observed path formula checks;216 full future/duplicate tests;90 primary joint-law/risk replays;and separate forensic/H04 checks. These verify code and arithmetic,not future market skill. AllV1–V25 predecessors remain unchanged. Source/clock corrections,withdrawn scheduled first pass,canonical-entry missingness preflight,metadata amendments and unavailable evidence are preserved explicitly.

Operational status and the actual registered task are stated in reports1–3. Genuine issues remain separate from retrospective laws;today's missed cutoff is never backdated. The exact full weeklyV23 worst-environment correction remains blocked until its international/GIFT feature/error states reproduce. Verified location-only distribution is a separate model. No newV26 model is promoted automatically;no orders,capital deployment or2027 targets are authorized.

{source} · [Full model comparison](V26_COMPLETE_MODEL_COMPARISON.md) · [Null results](V26_VALIDATION_AND_FALSIFICATION.md) · [Operational verification](V26_OPERATIONAL_VERIFICATION.md)
''')
    doc(17,'''## Executive Summary

The next informative evidence is correctly timed forward performance of the small frozen verified panel. The forecast-only runner and its actual scheduler/clock/source tests are independent of research completion. Use its explicit live runtime directories and immutable issuance logs;do not count current-date late reconstruction as genuine native issuance. Settle the existing November26 endpoint forecasts only after18:00 IST from verified completed outcomes. Keep the17 original records and all December targets.

For research,the strongest specific follow-up is the Gaussian-versus-Student EGARCH risk comparison with fixed definitions,full-law calibration and exact production parity. Freeze a small declared risk experiment after implementation verification;retain the original Student/GJR and IV/RV controls. The crossed likelihood/innovation arms are explanation diagnostics with mismatched centering,not automatically deployable alternatives. More retrospective tail-family or penalty searches would not resolve the present uncertainty.

For geometry,require an incremental gain over volatility-only and simple zero-drift/independent-day controls in normalized geometry and calibration,before claiming a special state-transition mechanism. Keep joint future scale/shape dependence explicit. If a new geometry-to-endpoint mechanism is attempted,register it first,build its historical first-stage features chronologically,and run refit/reselection nulls that include that actual stacker;the currentH10 does not cover every downstream model. Never train it on realized future efficiency,range,volatility or category labels.

Rare-event research needs more authentic support,not loosened retrospective thresholds. The registered round-trip event has no original-panel occurrences;monthly high-efficiency and concentration events have few overlapping positives. More scenarios cannot supply independent episodes. Keep annual/quarterly scheduled-flow claims modest in a two-year sample,and obtain authentic announcement histories before modeling index changes or institutional flow sizes.

The uncertainty decomposition suggests controlling persistent daily-location exposure and treating risk distributions as task-specific. Reduced probability spread is not itself evidence of better forecasts;the six-origin shrinkage experiment worsens scores despite lower dispersion. Continue separating implementation verification,numerical precision,dependent historical uncertainty and prospective predictive evidence.

[Forecast-only manual/task instructions](V26_FORECAST_ONLY_RUNNER.md) · [Exact readiness/blockers](V26_OPERATIONAL_VERIFICATION.md) · [Forward ledger](V26_FORWARD_RESEARCH_LEDGER.md) · [Parameter attribution](V26_ROBUST_PATH_PARAMETER_ESTIMATION.md)
''')
    index='# NIFTY V26 — market-path geometry research\n\n**No general scale-free geometry or endpoint advantage is established.** Gaussian EGARCH is a favorable exposed risk point candidate; matched controls explain much of the V25 VAR range result. Retrospective evidence and genuine operational issuance are separate.\n\n'
    index+='\n'.join(f'{i}. [V26 — {name.replace("_"," ").title()}](V26_{name}.md)' for i,name in enumerate(REPORTS,1))+'\n\n'
    index+='[Registration](registration.json) · [Complete primary laws](primary/laws.npz) · [First-stage chronology](models/chronological-geometry-predictions.csv.gz) · [Original populations](analysis/endpoint-summary.csv) · [Independent review](validation/independent-review.json)\n\n'
    index+='![Matched range mechanism controls](figures/range-mechanism.png)\n\n![Parameter uncertainty attribution](figures/parameter-attribution.png)\n\n[Scale-free geometry comparisons](figures/geometry-comparison.png) · [Geometry refit nulls](figures/refit-null.png) · [Figure sources](figures/source-map.json)\n'
    (OUT/'README.md').write_text(index,encoding='utf-8')
    rel=OUT.relative_to(ROOT).as_posix();(ROOT/'NIFTY_V26_RESEARCH.md').write_text('# NIFTY V26 — executed research\n\n[Complete17-report V26 record]('+rel+'/README.md)\n\n[Final conclusions]('+rel+'/V26_FINAL_RESEARCH_CONCLUSIONS.md) · [Operational verification]('+rel+'/V26_OPERATIONAL_VERIFICATION.md) · [Full comparison]('+rel+'/V26_COMPLETE_MODEL_COMPARISON.md)\n\nAllV1–V25 artifacts remain unchanged. Research-exposed history;no validated new champion.\n',encoding='utf-8')
    print('Wrote9root-ownedreports,17-reportindex androotresearchentry.',flush=True)

if __name__=='__main__':main()
