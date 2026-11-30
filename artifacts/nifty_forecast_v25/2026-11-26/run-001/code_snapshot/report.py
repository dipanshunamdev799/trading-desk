"""Generate the requested V25 narrative reports directly from final evidence."""
import joblib,re
from .common import *
from .generate import SPECS

def csv(name):return pd.read_csv(OUT/name,keep_default_na=False,na_values=[''])
def table(frame,columns=None,digits=6):
    f=frame if columns is None else frame[columns]
    def cell(v):
        if pd.isna(v):return '—'
        if isinstance(v,(float,np.floating)):return f'{v:.{digits}f}'
        return str(v).replace('|','/')
    return '| '+' | '.join(f.columns)+' |\n| '+' | '.join(['---']*len(f.columns))+' |\n'+'\n'.join('| '+' | '.join(cell(v) for v in row)+' |' for row in f.itertuples(index=False,name=None))+'\n'

def document(number,body):
    name='V25_'+REPORTS[number-1]+'.md'
    text='# V25 — '+REPORTS[number-1].replace('_',' ').title()+'\n\n'+body.strip()+'\n\n'
    text+='All real-market comparisons use repeatedly research-exposed 2025–2026 outcomes. Simulation draws, overlapping origins and extra fitted labels do not create independent validation.\n'
    def prose(value):
        value=re.sub(r'(?<=[a-z])(?=\d{1,3}\b)',' ',value)
        value=re.sub(r'(?<=[a-z])(?=20(?:25|26|27)\b)',' ',value)
        value=re.sub(r'(?<=[A-Z])(?=0\.\d)',' ',value)
        value=re.sub(r'(?<=\d)(?=[A-Za-z]{3})',' ',value)
        return re.sub(r',(?=[A-Za-z])',', ',value)
    text=''.join(v if v.startswith('](') else prose(v) for v in re.split(r'(\]\([^\n)]*\))',text))
    (OUT/name).write_text(text,encoding='utf-8')

def main():
    orig=csv('analysis/original-horizon-comparison.csv');c=orig[orig.scope.eq('combined')]
    daily=csv('analysis/daily-comparison.csv');d=daily[daily.scope.eq('combined')]
    paths=csv('analysis/full-path-matched-comparison.csv');component=csv('analysis/component-comparison.csv')
    acf=csv('daily/serial-structure.csv');innov=csv('analysis/innovation-comparison.csv');magnitude=csv('analysis/innovation-magnitude-comparison.csv')
    state=csv('analysis/state-forecast-comparison.csv');gap=csv('analysis/known-gap-comparison.csv')
    syn=csv('synthetic/summary.csv');precision=csv('analysis/precision-summary.csv');params=csv('analysis/parameter-propagation-summary.csv')
    stability=csv('models/coefficient-stability.csv.gz');pop=csv('analysis/label-learning-populations.csv')
    choices=['V14_direct','V18_corporate','V21_position','V22_foreign_tail','V23_direction','V23_distribution','V23_shape','V23_sign','V24_distribution','V24_rolling','zero_gjr_student','ridge_gjr_student','ridge_decay5_gjr','gas_location_scale','state_persistence_gjr','state_fitted_var_gjr','parameter_mixture_gjr','direct75_gas_location_scale25']
    selected=c[c.model.isin(choices)].sort_values(['horizon','brier'])
    base='The historical freeze remains **17 November 2026**. The daily official cash database contains **466 sessions**, 1 January 2025–17 November 2026. A missing previous close on the first date is retained; no pre-2025 warm-up is imported. The original evaluation panels remain **265 weekly origins (173 earlier,92 later;53 disjoint outcomes)** and **217 monthly origins (141 earlier,76 later;11 disjoint outcomes)**. All are research-exposed. '
    commonlinks='[Registered hypotheses](registration.json) · [Complete laws](primary/laws.npz) · [Case keys and metrics](primary/cases.csv.gz) · [Fitted states](models/fitted-states.json.gz) · [Source database](database/daily-innovations.sqlite)'
    document(2,f'''{base}

The database preserves official previous close/open/high/low/close, overnight log(open/previous close), regular-session log(close/open), total log(close/previous close), authentic1/5-minute realized-volatility outcomes, range, prior implied volatility and the available guarded domestic/global/GIFT/corporate/positioning/breadth fields. Overnight+regular exactly reconstructs total log return. Same-day realized volatility, constituent returns and opening prices are outcomes, never09:10 inputs. Source receipts retain hashes, missingness and timestamp limitations; historical reconstruction is not proof of actual old receipt.

Five clock records per usable daily target give **2,325 clock rows**: previous close15:30, previous evening17:00, pre-auction08:55, native09:10 and post-open09:20. The first two clocks prohibit same-morning inputs; pre-auction/native forecasts share the archived08:55 source snapshot. These records describe eligibility; they do not represent five independently fitted forecasts. Exact09:20 prices are the09:19 minute-start candle close, available on464 sessions;388 post-open scored cases have sufficient prior labels. The main native daily lane has390 causal states after at least60 matured labels and volatility warm-up.

For each date the six-input structural Gaussian law is fitted only on earlier outcomes matured at18:00 IST before the08:55 snapshot. Its **expected arithmetic return**, rather than log-location, defines innovation=realized arithmetic return−previously predicted arithmetic mean. Its own predictive arithmetic SD defines standardized innovation. Separate log residuals and normalized log residuals are retained explicitly; none is a full-sample fitted residual. The resulting390 dated records retain exact training indices and latest maturity. Four external inputs are financial rotation, equal-weight participation spread, FII futures positioning and corporate count9; previous return and log trailing21-session sample SD complete the six. Missing early external data remain missing and are imputed from each training window only.

The contribution companion has**21,999 stock-date rows across438 sessions**, using authentic dated monthly weights delayed five sessions times observed adjusted stock returns, without missing-weight renormalization. It is a snapshot-weight contribution proxy, not official daily free-float/divisor attribution. The source chain contains6,673 dated-weight rows in22 vintages/seven index families, including2,213 official CSV and4,460 PDF rows; all4,447 reconciled PDF cash prices match their dated ISIN quotes within tick tolerance. The original frozen six-input CSV is unchanged by this outcome-only companion. Missing official daily divisor/float/action contributions remain explicit.

[Daily observations](database/daily-observations.csv) · [Source custody/missingness](database/source-manifest.json) · [Information clocks](database/information-clocks.csv.gz) · [Prequential innovations](database/prequential-innovations.csv) · [Contribution provenance](database/contribution-source.json) · [Contribution coverage](database/constituent-contribution-coverage.csv)
''')
    document(3,f'''The principal directional result is negative: the structural, AR and residual regression models do not establish a useful daily sign mechanism against the zero-drift GJR control. Magnitude, variance and opening-gap predictability must be assessed separately.

{table(d.sort_values('brier'),['model','n','brier','crps','auc','log_loss','coverage80','width80'])}

The513-point symmetric daily grid includes a zero-return atom, so a nominal zero-location sign probability can be256/513 instead of exactly0.5; Brier0.250016 is a quadrature artifact, not evidence of directional skill. Tiny rankings of nearly tied probabilities likewise are not meaningful directional discrimination. The continuous-density score is retained separately from directional log loss.

Descriptive correlations use dated prequential residuals, without an iid significance claim:

{table(acf[acf.scope.eq('all')&acf.lag_sessions.isin([1,5,21])],['series','lag_sessions','n_pairs','correlation'])}

The same-morning information attribution is decisive:

{table(component,['clock','target_type','model','n','brier','crps','auc'])}

The overnight model has useful historical opening-gap information, while the regular-session and completed09:20 remaining-return regressions fail against zero-location controls. The original six-input gap-adjusted diagnostic merely subtracts the predicted gap from an uninformed total-day head; its deterioration cannot establish that all information is in the gap. Therefore a separately registered **late attribution control** refits no new penalty: it uses the sum of the already causal nine-input gap and regular-session locations, algebraically equivalent to the same-penalty total-day linear head. Its total-day Brier/CRPS and the residual after subtracting the previously predicted gap are:

{table(gap[gap.population.eq('daily')],['model','n','brier','crps','auc'])}

This is exposed attribution work outside the original33-law family, not independent confirmation or a newly invented gap/session architecture. The regular-session target and total-minus-predicted-gap target are distinct: the latter still includes unpredictable gap error. V16/V17 already studied session decomposition.

{table(innov.sort_values('innovation_crps'),['model','innovation_mae','innovation_crps','innovation_sign_brier','extreme_brier'])}

Every innovation law and its target are translated by the same known baseline arithmetic mean. CRPS and MAE are translation-invariant, so the corresponding innovation CRPS/MAE equal the original-return scores algebraically; they are not independent corroborating evidence. Innovation sign and extreme-event Brier,standardized serial structure and magnitude prediction address distinct questions.

{table(magnitude,['target','model','mae','square','qlike'])}

[All residual diagnostics](daily/serial-structure.csv) · [Innovation targets](daily/innovation-target-cases.csv.gz) · [Magnitude cases](daily/innovation-magnitude-cases.csv.gz) · [Late initial-gap registration](gap-controls/registration-amendment.json)
''')
    document(4,f'''Daily log return is modeled as μ+σZ, and arithmetic return as exp(log return)−1. Gaussian and variance-standardized Student-t6 innovations, empirical prequential residuals, a mirrored symmetric empirical pool and a regularized two-piece Student transform are explicit finite laws. The skew transform is centered/scaled using a fixed2,049-point reference; its asymmetry ratio is half-shrunk and bounded, not selected on evaluation scores. The empirical pool uses only earlier prequential errors; early insufficient libraries use the declared Student fallback.

Trailing-volatility, implied-volatility, GARCH, GJR, EGARCH and a fixed50/50 IV/GJR variance combination are controls. V14 already fitted these volatility processes. Monthly refits use only available2025–2026 daily returns with fixedStudent6 likelihood. Three GAS fits update location, scale or both. Student6 scores are7z/(4+z²) for scaled location and7z²/(4+z²)−1 for log scale; persistence is fixed0.97, location gain bounded[0,0.10], scale gain[0,0.15], with at most two estimated dynamic gains. Location-only GAS uses its fitted fixed scale consistently. Finite optimizer terminal iterates and all convergence flags/messages are retained rather than quietly tuned away. Daily/recursive state bounds remain explicit.

The mechanism follows the likelihood-score construction in [Creal,Koopman and Lucas,Generalized Autoregressive Score Models](https://doi.org/10.1002/jae.1279). A hand-triggered shock update is not called a likelihood-score model. This research fits dynamic location/scale; conditional shape alternatives are training-only fixed shape rules, with no claim of a fitted time-varying tail parameter.

{table(d[d.model.str.contains('zero_g|egarch|gas_|structural|empirical')],['model','brier','crps','negative_log_density','coverage80','width80'])}

The full daily volatility comparison separately scores squared close-return second moments and an intraday-plus-gap quadratic-variation proxy. They are different outcomes and neither converts volatility predictability into sign predictability.

{table(csv('analysis/daily-volatility-comparison.csv'),['model','n','n_intraday','second_moment_qlike','intraday_qv_proxy_mae','intraday_qv_proxy_qlike'])}

[Exact definitions](models/feature-definitions.json) · [All chronological parameters](models/fitted-states.json.gz) · [Daily distributions](daily/laws.npz) · [Independent likelihood derivatives](validation/independent-review-stable.json)
''')
    document(5,f'''Four external states—financial leadership, equal-weight participation, FII positioning and corporate count—use training-only median/SD transforms and a Ridge25 VAR shrunk toward0.8I, with spectral radius capped0.98. Joint empirical residuals pair return innovations with next-state errors only when both are already observed. The simulation compares unchanged external states, fixed0.5 mean reversion, fitted VAR, reversed VAR and an unrelated randomized state process. Missing future reports are never read from subsequent actual feature rows. States are filtered/observed as of origin, not retrospectively smoothed latent states.

State forecasting error and return forecasting are separate tests:

{table(state,['method','field','squared_error','absolute_error'])}

{table(c[c.model.str.contains('state_|ridge_gjr_student|zero_gjr_student')],['horizon','model','brier','crps','auc','coverage80'])}

The audit detected a material first-pass implementation error: the state Ridge had been trained in units of trailing21-session sample SD, but recursive μ was multiplied by conditional GJR SD and the trailing-SD feature was replaced by GJR SD. The corrected implementation maintains a scenario-specific21-return buffer, recomputes its sample SD, scales Ridge μ in the fitted units and uses GJR solely for innovation noise. Every state's first-session μ must equal the original chronological fitted daily μ to1e−13. Raw current external fields are preserved at session1; the persistence control holds them raw, and dynamic alternatives update only after that first session. This gives a meaningful matched state comparison. The full original results, code and null archives remain preserved; corrected primary/precision/H11 runs use the same seeds and candidate family.

V9 already tested EW Ridge/Kalman/adaptive regimes and V14 already simulated states. The incremental question here is whether daily-supervised fitted state transitions add to matched zero/held controls. No persistent economic return component is established merely by low state-variable forecast error or a retrospective state-model point lead.

[State predictions](models/state-forecast-cases.csv.gz) · [Correction receipt](engineering-amendments/recursive-correction.json) · [First-pass custody](engineering-amendments/recursive-first-pass/manifest.json) · [Corrected refit nulls](V25_VALIDATION_AND_FALSIFICATION.md)
''')
    head=c[c.model.str.startswith('head_')]
    counts=pop.groupby('horizon',as_index=False).agg(origins=('day','size'),minimum_labels=('labels','min'),maximum_labels=('labels','max'),minimum_dates=('distinct_dates','min'),maximum_dates=('distinct_dates','max'))
    document(6,f'''Daily,three-,five-,21-session and pooled labels train equivalent six-input linear models with the same Ridge125 feature penalty and25 intercept penalty, origin-only standardization and clipping. Targets are h-session log return divided by h×the origin's trailing daily SD. Predictions are expressed in per-day units. Each h-label must finish before the snapshot; rolling memory is252 eligible start dates. Pooled fits give total weight one to each start date, preventing dates with four labels from counting four times. They are not four independent observations.

{table(counts)}

{table(head,['horizon','model','n','disjoint_n','brier','crps','auc','rmse','coverage80','width80'])}

These heads produce direct endpoint laws using their own earlier prequential horizon errors, with a fixed half-shrink of residual bias. This is a matched label-efficiency test, not an identity between direct and recursive laws. Recursive daily models separately evolve future variance/states. Daily labels mature sooner, but state persistence, overlapping multi-session labels, nonstationarity and the unchanged53/11 disjoint target windows limit effective information. Earlier/later, all calendar phases and leave-month/most-favorable-episode deletions are retained. No resampling of simulation draws is counted as a larger market sample.

[Training populations by date](analysis/label-learning-populations.csv) · [Every head coefficient](models/coefficient-stability.csv.gz) · [Original-horizon sensitivity](analysis/original-stability.csv.gz) · [Outcome-defined extreme episodes](analysis/extreme-episode-sensitivity.csv.gz) · [Paired family bounds](analysis/paired-family-intervals.csv.gz)
''')
    specframe=pd.DataFrame([dict(model=k,location=v[0],scale=v[1],innovation=v[2],transition=v[3]) for k,v in SPECS.items()])
    document(7,f'''For every original origin, each simulation draws21 daily returns, generates that day's open/close and high/low excursions, updates conditional volatility/location/external states from simulated information, and repeats. Cumulative arithmetic return is exp(sum daily log returns)−1. The first five sessions of the exact same21-session support produce the weekly law; session21 produces the monthly law. A cumulative horizon sum and a separate target-horizon marginal fit are not substituted for this joint construction.

{table(specframe)}

There are25 recursive/static/control specifications: the24 H06 mechanisms plus the H09 parameter-mixture experiment. Five direct heads and three fixed75% direct/25% daily complete-law mixtures give33 primary candidate laws per original origin, **15,906 endpoint laws**. There are265 unique origins, each using1,024 common scenarios per specification. Joint prefixes at1/3/5/10/15/21 and six disjoint segments are scored on the217 shared monthly origins (**32,550 marginal cases and32,550 segment cases**). First-day GIFT information is excluded from the main six-input head and studied separately by the late initial-gap control; future GIFT/participant/corporate/global observations are never inserted.

The four saved generators retain all265×1,024×21×4 float32 cumulative-log OHLC marks. Every other generator has a deterministic full-support recipe with seed, origin, training indices, specification and SHA-256 of all path bytes, reconstructible from the saved preparation and source snapshot. Complete endpoint atoms/weights are retained for every primary law. Score calculations convert saved float32 support to float64. Daily log returns are bounded±0.5; variance-state bounds and every clipping hit are recorded, so extreme Monte Carlo outcomes are not silently discarded.

OHLC gaps and excursions use training-only official daily candle residual donors. Conditional opening-gap beta is bounded[−0.5,1.5]; high/low always enclose open and close. Residual gap donors are not forced to have zero finite-sample mean, so the construction is an approximation to conditional intraday shape. Daily OHLC cannot establish intrabar ordering. No scenario is labeled a realized future path.

{commonlinks} · [Full-support contract](paths/contract.json) · [Every recipe](paths/recipes.json.gz) · [Path dates](paths/index.csv)
''')
    document(8,f'''The strongest protected direct parents remain the comparison standard. A zero-log-drift GJR path law is the directional mechanism control. Fixed75/25 mixtures combine complete laws and weights, rather than blending reported scores or selecting a mixture weight on the full cohort.

{table(selected,['horizon','model','n','brier','crps','auc','log_loss','coverage80','width80'])}

Point changes in mixtures can reflect probability shrinkage, width, asymmetry or tails; they do not by themselves prove daily conditional-mean learning. The matched zero/ridge/decay, Gaussian/Student/empirical, GJR/EGARCH/GAS, held/evolving-state and coefficient-mixture comparisons are retained in the complete table. Thirty-three-model family uncertainty is calculated separately by metric/horizon/reference using999 shared circular21/42-session block bootstrap draws. Such intervals are conditional sensitivity summaries on exposed history and do not adjust cumulative V1–V25 selection.

The late known-first-gap controls preserve the same original endpoint populations:

{table(gap[gap.population.eq('original')],['horizon','model','n','brier','crps','auc'])}

The neutral benchmark is the exact older08:55 law carried unchanged to09:10; source clock remains explicit. It is not represented as an independently reconstructed09:10 neutral fit. The V24 Student/GJR sign-weighted path endpoint CRPS**0.022693258513155** is kept separate from the direct V23 sign law0.022751 and V24 rolling-shape0.022705. These are different full distributions.

[All models and cohorts](analysis/original-horizon-comparison.csv) · [All paired intervals](analysis/paired-family-intervals.csv.gz) · [All late-control intervals](gap-controls/paired-intervals.csv) · [Protected direct law identities](reproduction/benchmark-cases.csv.gz)
''')
    prefix=csv('analysis/joint-prefix-comparison.csv');seg=csv('analysis/segment-comparison.csv');focus=['zero_gjr_student','ridge_gjr_student','ridge_decay5_gjr','gas_location_scale','state_fitted_var_gjr']
    pooledprefix=prefix[prefix.model.isin(focus)].groupby(['horizon','model'],as_index=False).apply(lambda g:pd.Series({k:np.average(g[k],weights=g.n) for k in ['brier','crps','coverage80','width80']}),include_groups=False)
    pooledseg=seg[seg.model.isin(focus)].groupby(['first_session','last_session','model'],as_index=False).apply(lambda g:pd.Series({k:np.average(g[k],weights=g.n) for k in ['brier','crps']}),include_groups=False)
    document(9,f'''The same217 monthly-origin joint laws provide every cumulative and disjoint-segment comparison, avoiding different-origin explanations for horizon decay. Session1,2–3,4–5,6–10,11–15 and16–21 segment returns use endpoint log differences from the same scenario. Later segments are forecasts at the original issue time; they are not updated with subsequently observed returns.

{table(pooledprefix,['horizon','model','brier','crps','coverage80','width80'])}

{table(pooledseg,['first_session','last_session','model','brier','crps'])}

The location half-life is fixed at five sessions before evaluation. No best decay is selected retrospectively. Learned VAR persistence is estimated from training data and bounded; constant location, zero drift, filtered location and mean reversion remain visible. Increasing interval width measures accumulating uncertainty, not independent information or automatic calibration. Differences between later-segment scores test whether initial signal survives; they cannot establish causality or a stable economic regime. Direct original265/217 scores must be used for final weekly/monthly rankings rather than the smaller217-origin common-prefix subset.

A late implementation-completeness control also implements the requested decay toward historical expectation: μ(k)=0.3×past126-day mean+(origin μ−0.3×past126-day mean)×0.5^(k/5). It introduces no new fitted parameter or selected decay. It is retained outside the original33-law book and H11 selector, with482 endpoint laws,1,302 common-prefix and1,302 segment cases. Its deterministic finite-law construction translates a paired decay-to-zero GJR support; adding the same constant to location and generated return preserves conditional GJR residuals. All265 supports have zero return-bound crossings; float32 translation/rounding and exact support hashes are explicit.

{table(csv('analysis/historical-decay-control.csv'))}

[Historical-decay registration](secondary-controls/registration-amendment.json) · [Complete historical-decay laws](secondary-controls/laws.npz) · [Historical-decay prefixes](secondary-controls/prefix-cases.csv.gz) · [Historical-decay segments](secondary-controls/segment-cases.csv.gz)

[Every prefix law score](primary/joint-marginals.csv.gz) · [Every segment score](primary/segments.csv.gz) · [Cohort prefix summary](analysis/joint-prefix-comparison.csv) · [Cohort segment summary](analysis/segment-comparison.csv)
''')
    riskcols=['horizon','model','terminal_crps','rv_mae','range_crps','expansion_brier','variance_qlike','up_touch_brier','down_touch_brier']
    document(10,f'''Endpoint, realized-volatility, range, drawdown, extrema, barrier touches and first-passage times are projections of one joint OHLC law. A passage time h+1 means no touch within the target. High/low identify a session-level touch but not within-session high/low ordering. First-passage scores retain the h+1 no-touch atom. Return log-location zero does not imply exactly zero expected arithmetic return.

{table(paths,riskcols)}

The inherited complete V24 laws are reprojected onto exactly the same float64 official OHLC outcomes and same original265/217 dates. V24's1,024-draw domestic independent candles, constant-volatility bridge and Student/GJR bridge are identified separately from V23's older192-draw08:55 laws. Original supports and every sign-reweighting vector are hash-pinned at immutable V24 paths; no new approximate law is substituted. Their unchanged path information is08:55, carried to09:10; sign weights add the archived09:10 probability correction. The separate V23 source-clock leaderboard remains archived.

Risk events use the **original horizon-specific annualized past5/past21 RMS** threshold: expansion future RV>1.25×past RMS, contraction<0.8×past RMS. The first pass used trailing21 sample SD for both horizons and is withdrawn for matched event comparison; all path event scores and precision checks were rerun with the original definition. Every original threshold matches V14 within1.56e−14. Volatility/range/endpoint scores do not change solely because an event threshold changes.

Protected point-risk references retain four separate identities: weekly **offshore_plus_domestic** volatility MAE **0.036469**; weekly **fixed_iv_rv** expansion Brier **0.152707**; monthly **GJR** volatility MAE **0.033179**; monthly **student_EGARCH** expansion Brier **0.172872**. They are not one combined weekly/monthly model, nor complete OHLC distributions. New zero-drift EGARCH's monthly expansion Brier0.166967 is a favorable exposed point estimate, while its volatility MAE0.036720 remains worse than0.033179; no single risk winner is established. Against the protected expansion control its Brier gain0.005905 has a21-session family interval[−0.045118,+0.056928] and42-session interval[−0.052804,+0.064614]. These include zero widely.

[Full-support reference custody](reproduction/full-path-reference-receipt.json) · [Original V23 risk references](reproduction/original-v23-path-comparison.csv) · [Four point-model identities](analysis/protected-point-risk-identities.csv) · [Point expansion intervals](analysis/point-expansion-reference-intervals.csv) · [Matched full-path intervals](analysis/full-path-reference-intervals.csv.gz) · [All new risk cases](paths/cases.csv.gz)
''')
    ps=params.groupby('horizon',as_index=False).agg(origins=('day','size'),mean_parameter_probability_sd=('parameter_probability_sd','mean'),maximum_parameter_probability_sd=('parameter_probability_sd','max'))
    document(11,f'''Innovation uncertainty is the conditional distribution of future shocks; latent/external-state uncertainty is simulated state evolution; parameter uncertainty is uncertainty about persistent fitted coefficients; future-feature uncertainty concerns unobserved releases; specification uncertainty compares plausible families; numerical uncertainty comes from a finite scenario sample. None of these terms is interchangeable with independent market validation.

Six origins were fixed at original monthly indices0,43,86,130,173,216:2025-12-02,2026-02-03,04-09,06-15,08-14,10-16. Four generators use1,024/4,096/16,384 draws and two seeds, giving288 horizon laws. Common random numbers pair mechanisms, while separate seeds diagnose numerical sensitivity. More draws improve numerical integration only.

{table(precision,['horizon','model','draws','n','brier','crps','rv_mae','range_crps'])}

The primary parameter-mixture arm uses16 coefficient fits from five-session circular blocks, one coefficient draw held for the entire21-session path. A separate six-origin experiment refits both coefficients and GJR parameters, filters the current variance through actual past returns only, and uses1,024 common innovations per parameter vector. Its16 conditional laws plus their complete-law mixture yield204 horizon laws. Parameter probability SD across16 fits is:

{table(ps)}

These six-origin SDs are sensitivity summaries, not estimates of population parameter uncertainty, and should not be equated directly to V24's mean weekly5.09/monthly6.04 percentage-point correction uncertainty. Bootstrap draws may be unstable in this short record, but hiding that spread would overstate certainty. Conditional laws, block indices and parameter fits remain available. Mixture weights average distributions; they do not average CRPS values.

[Precision cases/laws](precision/cases.csv.gz) · [Precision recipes](precision/path-recipes.json) · [Parameter states](precision/parameter-states.json) · [Complete parameter laws](precision/parameter-laws.npz) · [Experiment contract](precision/contract.json)
''')
    document(12,f'''Eight synthetic mechanisms were run separately from real data: no directional signal,persistent location,temporary location,scale-only predictability,leverage,latent sign-state shifts,structural breaks and nonlinear misspecified transitions. There are12 fixed seeds per environment,360 observations,rolling126-observation estimation windows and53 evaluation origins per seed/horizon. The resulting50,880 analytical-law cases are simulated experiments, not additional NIFTY observations.

Five controls compare direct horizon regression, fitted daily AR iteration, held-state iteration, wrongly reversed persistence and zero drift at5/21 sessions. Daily β is shrunk with fixed25 penalty; fitted persistence has fixed5 shrinkage. Each row stores the complete Gaussian-log-return/lognormal-arithmetic-return law μlog/σlog, permitting exact sign probabilities, CRPS and intervals. Even in leverage,break and latent environments, this is an intentionally misspecified Gaussian approximation, not an oracle.

{table(syn[syn.horizon.eq(21)],['environment','model','n','brier','crps','coverage80','width80','beta_mse'])}

Persistent fitted iteration can improve on direct learning in a controlled environment, but the outcome depends on true persistence, shrinkage and model misspecification. Such success does not establish that the NIFTY daily conditional mean has the required strength or stability. The first synthetic pass mistakenly used an effectively duplicated linear eighth environment and compared direct β/h to a structural β. All original outputs/code are preserved; the eighth world now uses state-dependentφ=0.95 above zero/−0.5 below zero, and direct β recovery uses the correct sum-of-powers exposure. Break-world recovery targets use exposure-weighted β; nonlinear-world structural direct recovery is left undefined. No market candidate or parameter was selected using the correction. A metadata-only sentence correction is also recorded.

When parsing CSV, literal environment name `null` must be preserved with keep_default_na=False; it is a valid DGP name, not a missing row. All eight worlds are retained. Independent review checked80 analytical CRPS values by CDF quadrature, with maximum error1.12e−15, and confirmed the seven unaffected environments retain identical laws/scores.

[All synthetic laws and cases](synthetic/cases.csv.gz) · [Eight-world summary](synthetic/summary.csv) · [Seeds/contracts](synthetic/recipes.json) · [Correction custody](engineering-amendments/synthetic-correction.json)
''')
    document(18,f'''{base}

Twelve separate machine-readable leaderboards retain daily direction/distribution/innovation/volatility, original weekly/monthly direction/distributions,dynamic/static,direct/iterated,market paths and parameter uncertainty. Metrics include Brier,directional log loss,CRPS,AUC,MAE,RMSE,calibration,coverage/width,variance QLIKE,disjoint counts and earlier/later scopes where the target supports them. A continuous daily likelihood score is kept distinct from binary log loss. Some innovation/magnitude targets do not have meaningful AUC or directional Brier; missing metrics are not invented.

Every primary original-horizon model and protected direct reference, combined scope:

{table(c.sort_values(['horizon','brier']),['horizon','model','n','disjoint_n','brier','crps','auc','mae','rmse','log_loss','coverage80','width80'])}

The exact08:55 neutral law is carried forward with its clock, not silently made into a new09:10 fit. The12-board CSVs expose all rows; original combined/earlier/later/disjoint scopes, forecast mean/median, median/mean absolute error,quantiles,PIT and calibration bins/slopes are archived. Each original law retains its full atom/weight support. The full-model33-candidate intervals are bounded per metric/horizon/reference; neither those intervals nor39 representative nulls erase cumulative V1–V25 search. The late known-gap supplement remains a separate attribution study. The required late decay-to-historical control has its own482-law casebook and is not silently inserted into the primary search or H11 correction. Extreme-episode sensitivity separately removes the largest squared-return five-session episode, worst/best five-session returns and largest absolute one-session shock. Episode selection uses actual market outcomes,independently of model gains; every overlapping target window is removed. This is a retrospective sensitivity check rather than a new test sample. Model-favorable deletions remain separately labeled.

[Twelve leaderboards](analysis/leaderboards/10-direct-iterated.csv) · [Original cohorts/disjoint scores](analysis/original-horizon-comparison.csv) · [Probability calibration bins](analysis/calibration-bins.csv) · [Calibration decomposition](analysis/calibration-decomposition.csv) · [Forecast mean/median and PIT](analysis/forecast-return-moments.csv) · [Dependent-block intervals](analysis/paired-family-intervals.csv.gz) · [All phases/month/model-favorable deletions](analysis/original-stability.csv.gz) · [Outcome-defined episodes](analysis/extreme-episode-definitions.csv) · [Episode sensitivity](analysis/extreme-episode-sensitivity.csv.gz)
''')
    weekly=c[c.horizon.eq(5)];monthly=c[c.horizon.eq(21)]
    bestw=weekly.sort_values('brier').iloc[0];bestm=monthly.sort_values('brier').iloc[0]
    gas=monthly[monthly.model.eq('gas_location_scale')].iloc[0];zero=monthly[monthly.model.eq('zero_gjr_student')].iloc[0]
    document(19,f'''**V25 has not established that learning a daily directional return process improves our strongest weekly/monthly forecast laws.** It has produced an auditable daily innovation database, a matched recursive experiment, eight synthetic mechanisms, corrected refit/reselection tests, coherent joint paths and a substantially repaired date-generalized native pipeline. The statistical and engineering conclusions are separate.

On the390 daily forecasts, zero-log-drift GJR has Brier{float(d[d.model.eq('zero_gjr_student')].brier.iloc[0]):.9f} and CRPS{float(d[d.model.eq('zero_gjr_student')].crps.iloc[0]):.9f}; structural daily location, AR and innovation regression do not establish directional gains. The native overnight location model reaches Brier{float(component[component.target_type.eq('overnight')&component.model.eq('regularized_location')].brier.iloc[0]):.9f}; regular-session and post09:20 remaining-return models fail their zero controls. The late informed total-day head reaches Brier{float(gap[gap.model.eq('total_gap_informed')].brier.iloc[0]):.9f}, while its gap-adjusted component law is{float(gap[gap.model.eq('gap_adjusted_component_location')].brier.iloc[0]):.9f}. Much of the observable daily directional information is therefore associated with the opening gap in these specifications; stable residual intraday direction remains unproven.

The original weekly point directional leader remains {bestw.model} at Brier{bestw.brier:.9f}; the monthly point leader is {bestm.model} at{bestm.brier:.9f}. Monthly zero-drift GJR records Brier{zero.brier:.9f}/CRPS{zero.crps:.9f}; joint GAS records{gas.brier:.9f}/{gas.crps:.9f}. All original33 candidates, stronger direct references,cohorts and dependent uncertainty are visible; favorable mixture or risk point estimates are not promoted into validated superiority. Daily labels mature faster, but the market record remains53/11 disjoint target outcomes. Synthetic persistence can justify iteration under the right DGP, without showing those conditions hold for NIFTY.

There are small favorable point estimates worth preserving: the weekly75% protected direct/25% fitted-VAR law has CRPS{float(weekly[weekly.model.eq('direct75_state_fitted_var_gjr25')].crps.iloc[0]):.9f}, versus V24's{float(weekly[weekly.model.eq('V24_distribution')].crps.iloc[0]):.9f}. Its21/42-session family intervals include zero widely, so this tiny historical difference is not a validated improvement. The strongest new monthly standalone directional point estimate is the held-external-state control at Brier{float(monthly[monthly.model.eq('state_persistence_gjr')].brier.iloc[0]):.9f}, still behind the protected direct parents. The H11 four-mechanism null does not cover that held-state control,GAS or the entire33-law family. New zero-drift EGARCH monthly expansion Brier0.166967 improves the protected student_EGARCH point0.172872 but trades off volatility magnitude and endpoint accuracy; its paired dependent intervals must be consulted before interpreting the difference.

The corrected39-world conditional refit/reselection experiment retains52,080 complete laws at512 draws on all217 monthly origins. The causal selector scores Brier0.255763480/CRPS0.024861232 versus zero-drift GJR0.252616144/0.024743702, gains **−0.003147336/−0.000117530**. Its bounded null ranks are0.075/0.125. The best member picked retrospectively gains0.001919355 Brier/0.000229990 CRPS, ranks0.200/0.225. These are conditional bounded-family references; neither a negative selected gain nor a favorable exposed rank establishes sustained future skill. The null holds original exogenous-state/GJR-risk nuisance tapes, refits the actual daily coefficients and recursive state pairing, and does not test all candidate families or remove cumulative V1–V25 selection.

The independent statistical review rescored **26,718 complete laws and23,165,889 atoms** by a separate CDF-integration calculation, maximum discrepancy1.56e−15. Thirty full-path future-data/duplicate-feature checks, three persistent-parameter mixtures,63 likelihood-derivative checks and80 analytical-law quadratures passed. All120 monthly optimizers succeeded. These verify implementation and arithmetic, not forecasting skill. Native engineering separately recovered **10/10 original configurations**, with4,386 law reconstruction instances,20 engineering checks,nine transport checks and31 weekly law checks. The separate full weekly V23 worst-environment correction remains **BLOCKED BY REPLAY**, including missing exact international/GIFT feature/error states; its location-only variant carries a different identifier. Today all issues are **MISSED CUTOFF**;17 original issues remain preserved and zero new genuine issues were created.

The audit materially changed two implementation details: state regressions now use their trained rolling-volatility units inside each scenario, and risk expansion/contraction use the original horizon-specific RMS thresholds. First-pass code,laws,score tables and null worlds are retained. All unaffected endpoint laws are checked byte-for-byte against the first pass. The refit falsification conclusion and its conditional-null scope are in the dedicated validation report; it tests a bounded actual recursive family, not every V25 candidate or cumulative research search.

All20 requested reports and source-backed casebooks are linked from the research index. Native readiness,remaining panel blockers,source clocks and missed-issue status are in reports14–17; no retrospective reconstruction is called genuine issuance. The17 prior forecasts and original resolved opening law remain preserved. No trade,capital deployment,backdated issue or2027 target is authorized by these research outcomes.

[Complete comparison](V25_COMPLETE_MODEL_COMPARISON.md) · [Corrected falsification](V25_VALIDATION_AND_FALSIFICATION.md) · [Native pipeline verification](V25_NATIVE_PIPELINE_VERIFICATION.md) · [Forward ledger](V25_FORWARD_RESEARCH_LEDGER.md) · [Final statistical checks](validation/final-statistical-verification.json)
''')
    document(20,'''The immediate evidence task is prospective execution of the small frozen panel at a genuinely eligible future cutoff, with exact source receipts,calendar,law hash,target end and availability gates. A missed historical issue cannot be repaired by retrospective issuance. Use the date-generalized forecast-only commands in the pipeline reports; preserve explicit blockers for candidates whose exact inputs or replay chain are unavailable. Do not replace the protected weekly V23 direction law with the separately labeled location-only correction.

Keep a justified zero-drift GJR daily-generated law as an experimental process control, not a claimed new directional winner. Its future outcomes can distinguish path/risk calibration from endpoint direction. Continue comparing the same frozen direct references and small declared panel, rather than issuing every near duplicate. Preserve December targets and refuse2027 endpoints without authorization. Resolve the original V5 November26 outcomes only after18:00 IST and authentic completed-session data; one successful GIFT opening forecast is one outcome.

For statistical research, first test whether residual regular-session sign information can be reproduced prospectively after the known opening-gap component, using a small fixed information family and exact publication clocks. Any richer conditional asymmetry/shape mechanism should be justified by a clear failure of zero-drift GJR or the strongest full-law control, then registered before fitting. Do not sweep a new state/decay family because the present one failed. Treat daily official float/divisor contribution attribution as a source-acquisition problem; the guarded snapshot-weight proxy cannot answer that causal question.

If a new mechanism is attempted, retain the same rolling-volatility normalization through training and recursion, reproduce the eight synthetic controls first, check full-law identity and future-information sentinels, and run a refit/reselection null that actually covers the new mechanism. A different null family is not evidence about it. Expanded nulls could refit conditional risk and GAS jointly; the present conditional null intentionally holds the fitted historical risk nuisance and does not cover that broader claim. Longer genuine forward history, not more simulation draws or retrospective tuning, is what can resolve sustained predictive superiority.

[Operational next cutoff and gates](V25_FORWARD_RESEARCH_LEDGER.md) · [Exact forecasts and code](paths/contract.json) · [Current validation scope](V25_VALIDATION_AND_FALSIFICATION.md)
''')
    save('models/model-registry.json',dict(created_at_utc=now(),recursive_specs={k:dict(zip(['location','scale','innovation','state_transition'],v)) for k,v in SPECS.items()},daily_models=d.model.tolist(),direct_training_horizons=[1,3,5,21,'pooled'],direct_mixtures=dict(direct_weight=.75,recursive_weight=.25,generators=['zero_gjr_student','gas_location_scale','state_fitted_var_gjr']),fixed_seed=SEED,primary_draws=1024,primary_endpoints=15906,parameter_draws=16,primary_hypotheses=11,late_known_gap_controls='Separate exposed attribution supplement; not included in33model family orH11 selector.'))
    index='# NIFTY V25 research record\n\nV25 executed daily innovation,conditional-distribution and multi-session path research on the frozen2025–2026 record,while repairing the native pipeline independently. **No independently validated daily directional improvement has been established.** Original populations and all predecessors are preserved.\n\n'
    index+='\n'.join(f'{j}. [V25 — {name.replace("_"," ").title()}](V25_{name}.md)' for j,name in enumerate(REPORTS,1))+'\n\n'
    index+='[Registration](registration.json) · [All twelve leaderboards](analysis/reporting-contract.json) · [Original endpoint laws](primary/laws.npz) · [Source database](database/daily-innovations.sqlite) · [Model registry](models/model-registry.json) · [Final statistical verification](validation/final-statistical-verification.json)\n\n'
    index+='![Daily direction and gap attribution](figures/daily-and-gap-attribution.png)\n\n![Direct versus daily point estimates](figures/direct-versus-daily.png)\n\n[Horizon decay and uncertainty](figures/horizon-decay-and-uncertainty.png) · [Synthetic mechanisms](figures/synthetic-mechanisms.png) · [Figure source map](figures/source-map.json)\n\n'
    index+='Read reports13–17 for conditional-null limits,corrected failures,exact native readiness and genuine issuance status. The first-pass archives are retained as failed engineering experiments,not eligible alternative winners.\n'
    (OUT/'README.md').write_text(index,encoding='utf-8')
    relative=OUT.relative_to(ROOT).as_posix()
    (ROOT/'NIFTY_V25_RESEARCH.md').write_text('# NIFTY V25 — executed research\n\n[Complete20-report research record]('+relative+'/README.md)\n\n[Final research conclusions]('+relative+'/V25_FINAL_RESEARCH_CONCLUSIONS.md) · [Complete model comparison]('+relative+'/V25_COMPLETE_MODEL_COMPARISON.md) · [Pipeline verification]('+relative+'/V25_NATIVE_PIPELINE_VERIFICATION.md) · [Forward ledger]('+relative+'/V25_FORWARD_RESEARCH_LEDGER.md)\n\nAll V1–V24 files remain preserved. The historical cohort is research-exposed; no new daily directional winner is established.\n',encoding='utf-8')
    print('Generated14statistical reports,index,12-board crosslinks and exactmodelregistry.',flush=True)

if __name__=='__main__':main()
