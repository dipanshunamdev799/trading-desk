"""Source-backed V28 reports, figures, reproducibility index and final seal."""
import json,shutil,sys,platform,re
import numpy as np,pandas as pd
from .study_20261130 import *

NAMES=['REPRODUCTION_AND_PRIOR_RESEARCH_AUDIT','CROSS_ASSET_ECONOMIC_DATABASE','ECONOMIC_SHOCK_AND_EXPECTATION_DATABASE','INDIA_SPECIFIC_ECONOMIC_TRANSMISSION','CROSS_ASSET_EXPECTATION_REPRICING','ECONOMIC_EVENT_INFORMATION_DIFFUSION','CONSTITUENT_ECONOMIC_EXPOSURES','TRANSIENT_AND_PERSISTENT_RISK','VOLATILITY_INFORMATION_LIFETIMES','CROSS_ASSET_NIFTY_FORECASTING','CROSS_ASSET_AND_COMPONENT_RISK_PATHS','VALIDATION_AND_FALSIFICATION','OPERATIONAL_STATUS','FORWARD_RESEARCH_LEDGER','COMPLETE_MODEL_COMPARISON','FINAL_RESEARCH_CONCLUSIONS','NEXT_EXPERIMENTS']


def polish(body):
    """Spacing in narrative only; preserve identifiers, numeric exponents, tables and link targets."""
    protected=[]
    def hold(m):protected.append(m.group(0));return f'§{len(protected)-1}§'
    lines=[]
    for line in body.splitlines():
        if line.startswith('|'):lines.append(line);continue
        s=re.sub(r'`[^`]+`|!?\[[^\]]*\]\([^)]+\)|\b[a-zA-Z0-9]+_[a-zA-Z0-9_]+\b|\b[0-9a-f]{40,64}\b|\b\d+(?:\.\d+)?e[+−-]?\d+\b',hold,line)
        s=re.sub(r'(?<=[a-z])(?=\d)',' ',s)
        s=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',s)
        s=re.sub(r'(?<=[a-z])(?=V\d)',' ',s)
        s=re.sub(r'\b(CRPS|MSE|MAE|QLIKE|HF|GIFT|GDP)(?=\d)',r'\1 ',s)
        s=re.sub(r'(?<=[A-Za-z]),(?=\S)',', ',s)
        s=re.sub(r'(?<=[a-z])(?=Nov\b|Dec\b|Jan\b|Apr\b)',' ',s)
        s=s.replace('transientGIFT','transient GIFT').replace('interval[','interval [')
        s=s.replace('rawIV','raw IV').replace('only39','only 39')
        s=re.sub(r'§(\d+)§',lambda m:protected[int(m.group(1))],s)
        lines.append(s)
    return '\n'.join(lines).replace('../../../../nifty_forecast','../../../nifty_forecast')


def report(k,body):
    target('V28_'+NAMES[k-1]+'.md').write_text('# V28 — '+NAMES[k-1].replace('_',' ').title()+'\n\n'+polish(body.strip())+'\n',encoding='utf-8')
def csv(path):return pd.read_csv(OUT/path)
def table(path,columns=None,query=None):
    t=csv(path)
    if query:t=t.query(query)
    return md(t if columns is None else t[columns])
def link(path,title=None):return f'[{title or path}]({path})'


def figures():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    r=csv('comparison/risk-path-metrics.csv');e=csv('comparison/endpoint-metrics.csv')
    t=r[r.horizon.eq(21)].sort_values('rv_crps')
    fig,ax=plt.subplots(figsize=(10,7))
    labels=t.model.str.replace('_',' ',regex=False)
    colors=['#c77828' if x=='Gaussian_EGARCH' else '#25749a' if x.startswith(('TRANS','FIXED')) else '#7e898d' for x in t.model]
    ax.barh(labels,t.rv_crps*100,color=colors);ax.invert_yaxis();ax.set_xlabel('Monthly RV CRPS (annualized volatility percentage points), lower is better')
    ax.set_title('Temporary corrections limit damage; no new monthly risk winner\n217 original exposed-history origins')
    fig.tight_layout();fig.savefig(target('figures/monthly-component-risk.png'),dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    for ax,h in zip(axes,[5,21]):
        names=['parent','location_bias','location_economic','economic_factor2']
        q=e[e.horizon.eq(h)&e.model.isin(names)].set_index('model').reindex(names)
        ax.bar(np.arange(len(q)),q.brier,color=['#c77828','#7e898d','#25749a','#69a1aa']);ax.set_xticks(np.arange(len(q)),['Protected\nparent','Bias-only\nlocation','Economic\nlocation','Economic\nfactor sign'])
        ax.set_ylim(0,.30);ax.set_title(f'{h}-session Brier, n={265 if h==5 else 217}')
        for k,v in enumerate(q.brier):ax.text(k,v+.004,f'{v:.4f}',ha='center',fontsize=9)
    axes[0].set_ylabel('Brier score, lower is better');fig.suptitle('A small bias correction is distinct from new economic information')
    fig.tight_layout();fig.savefig(target('figures/endpoint-attribution.png'),dpi=160);plt.close(fig)
    l=csv('comparison/information-lifetimes.csv');fig,axes=plt.subplots(1,2,figsize=(11,4.3))
    for ax,kind in zip(axes,['cumulative','excluding_first_session']):
        g=l[l.kind.eq(kind)].pivot(index='horizon',columns='model',values='qlike')
        for name in ['GIFT_state','iv','EGARCH_state','inr_innov','rate_innov','oil_innov']:ax.plot(g.index,g.parent-g[name],marker='o',label=name.replace('_',' '))
        ax.axhline(0,color='black',lw=.7);ax.set_xticks(g.index);ax.set_xlabel('Future sessions');ax.set_title(kind.replace('_',' '))
    axes[0].set_ylabel('QLIKE gain vs own-state regression');axes[1].legend(fontsize=8,loc='best')
    fig.suptitle('Auxiliary risk lifetimes: existing volatility inputs dominate economic shocks')
    fig.tight_layout();fig.savefig(target('figures/risk-information-lifetimes.png'),dpi=160);plt.close(fig)


def main():
    e=csv('comparison/endpoint-metrics.csv');r=csv('comparison/risk-path-metrics.csv');ranks=csv('validation/reselection-ranks.csv')
    verified=read('verification/independent-numerics.json');db=read('database/receipt.json');ev=read('events/receipt.json');cs=read('comparison/constituent-summary.json');risk=read('risk/receipt.json')
    reg=read('registration.json');rawinv=pd.read_csv(RAW/'database/source-inventory.csv');features=csv('database/features.csv')
    prior=[
      ('V8','Oil/INR → defensive/cyclical and US yields → financial-sector mediation; Nasdaq/VIX/Asian signals','All five intermediate MAEs worsened at both horizons; later weekly direct Brier.242160 vs matched.227906; mediated.223419 with worse CRPS. Monthly downstream only53origins/3disjoint.', 'Innovation-versus-change controls, predefined interactions, stronger V23–26 parents, authentic bond-price proxies and explicit release/availability rules.'),
      ('V9','Global direct, location, conditional law and reliability gates; domestic/global risk regression','Later global gate Brier.189435 vs domestic.188234; earlier risk gains reversed later.','Preserve global-equity/common-market relationships in economic nulls; do not treat foreign-price context itself as novel.'),
      ('V20','21 first-release US CPI documents and release-date associations','Five-session rank correlation.110133, monthly−.017144; descriptive, not a consensus-surprise forecast.','Post-release completed reaction followed by next-native-clock forecasts, pooled with separate episode counts.'),
      ('V21','Dated weights, common-market/sector/stock decomposition and aggregation','Authentic reconstruction did not establish stable aggregate direction; stocks share market outcomes.','Economic active-return exposure using authentic weights and39date-preserving within-sector permutations.'),
      ('V22','Global equity transfer with FX, yields, Brent and VIX context','Direct/analogue direction generally weaker; monthly foreign-tail mixture Brier.223431 vs parent.223819, small uncertain gain.','Explicit low-dimensional economic repricing and statistical innovation mechanisms, not merely more foreign rows.'),
      ('V25–27','Daily conditional dynamics, HF state substitution and Gaussian/Student forensics','HF/GIFT current states can improve one-day risk yet worsen monthly forecasts; V27 corrections preserved.','Transient component decays independently of the persistent latent path, with fixed controls and conditional state nulls.')]
    write('reproduction/prior-mechanism-audit.csv',pd.DataFrame(prior,columns=['record','already_tested','unfavorable_or_limited_evidence','material_V28_difference']))
    ref=r[r.model.isin(['Gaussian_EGARCH','Student6_EGARCH','Student6_GJR','NO_LEVERAGE_exposed_ablation','V27_persistent_HFHAR','V27_persistent_GIFT'])]
    inherited=pd.read_csv(V26/'reproduction/path-cases.csv.gz')
    legacy=inherited.groupby(['horizon','model']).agg(n=('day','size'),terminal_crps=('terminal_crps','mean'),rv_crps=('rv_crps','mean'),range_crps=('range_crps','mean'),range_cover80=('range_cover80','mean'),drawdown_crps=('drawdown_crps','mean')).reset_index()
    ablation=pd.read_csv(V26/'ablations/summary.csv')
    ablation=ablation[ablation.scope.eq('combined')&ablation.model.isin(['symmetric_joint_return','fixed_intraday_excursion_scale','joint_residual_contiguous_blocks','fitted_location_Student_independent'])]
    legacy=pd.concat([legacy,ablation[legacy.columns]],ignore_index=True)
    write('comparison/inherited-path-controls.csv',legacy)
    report(1,f'''## Executive Summary

The V27 controls reproduce, including **{risk['v26_v27_exact_path_hash_checks']:,} exact reference path hashes**. The no-leverage arm remains an exposed retrospective ablation. Oil/currency and yield/financial mediation were already tested in V8; V28's new questions concern prequential innovations, interactions, post-response diffusion and temporary versus persistent risk. This is not the first investigation of these assets.

{md(ref[['horizon','model','n','rv_mae','rv_crps','variance_qlike','expand25_brier','rv_cover80']])}

The monthly protected Gaussian row is MAE0.032533, CRPS0.021846, QLIKE0.170057, expansion Brier0.151577, coverage80.6452%. Protected point GJR MAE0.033179/QLIKE0.199677, Student-EGARCH point expansion Brier0.172872, weekly offshore/domestic MAE0.036469 and IV/RV Brier0.152707 remain separate constructions. They are not combined into one model. Direction references are weekly V23.218097 Brier, V26 risk stack.217366, V25 direct/VAR CRPS.010063532; monthly V23.210496/.022751 and V26 schedule interaction.210420398/.022663472.

Gaussian filtering/innovations use E|Z|=sqrt(2/pi); standardized Student6 uses.75. The unchanged simulator is compensated by mu_sim=mu+alpha(.75−E|Z|)/(1−beta). V27's full8cell forensic completion and corrected component label construction are retained; the old component score.030617 has corrected counterpart.030586. Full-precision original HAR/GIFT predictions are recomputed for hash reproduction; a rounded CSV state is not silently substituted.

{md(pd.DataFrame(prior,columns=['record','already_tested','unfavorable_or_limited_evidence','material_V28_difference']))}

Sources: [V8 global mechanisms](../../../../nifty_forecast_v8/2026-11-24/run-001/V8_GLOBAL_CONDITIONAL_SIGNALS.md), [V9 global intelligence](../../../../nifty_forecast_v9/2026-11-24/run-001/V9_GLOBAL_CONDITIONAL_INTELLIGENCE.md), [V20 CPI](../../../../nifty_forecast_v20/2026-11-25/run-001/V20_ADDITIONAL_INFORMATION_DISCOVERY.md), [V22 conclusions](../../../../nifty_forecast_v22/2026-11-26/run-001/V22_FINAL_RESEARCH_CONCLUSIONS.md), [V27 corrections](../../../../nifty_forecast_v27/2026-11-30/run-001/V27_STATISTICAL_REVIEW_ADDENDUM.md), [complete reference metrics](comparison/risk-path-metrics.csv), [path/hash receipt](risk/receipt.json).''')
    report(2,f'''## Executive Summary

The preserved harvest contains **{db['rows']:,} market rows**, {db['frozen_rows']:,} inside the freeze and {db['separate_postfreeze_rows']:,} separately classified after it, across {len(rawinv)} inventory entries including events and failed requests. Primary forecasting uses **30 market series on466 NIFTY sessions**, selected for explicit economic mechanisms. There are {verified['raw_source_files']} hash-verified saved source payloads, not that many independent economic observations.

Every forecasting join is an as-of join to **08:55 IST**, before the original09:10 issue clock; there are {verified['availability_rows']:,} verified eligible source/date joins. Missing values are not zero; stale observations beyond10calendar days become missing and any model imputation uses training-only medians. The original populations and November17 freeze remain unchanged. [Primary source inventory](database/primary-source-inventory.csv), [all source definitions/units/currency/coverage/revisions/roll conventions](../../2026-11-26/run-001/database/source-inventory.csv), [availability casebook](database/availability-casebook.csv.gz).

{md(rawinv[['series','category','provider','units','n_frozen','n_post_freeze','status']])}

Indian gilt indices and ETFs are **price or total-return proxies, not observed sovereign yields or yield-curve levels**. The 10-year clean-price index is a clean-price return series; the other fixed-income index returns can include coupon accrual. See [NSE methodology](https://www.niftyindices.com/Methodology/Method_Nifty_10_yr_Benchmark_G-Sec%28Clean_Price%29.pdf) and [NSE historical-data definitions](https://niftyindices.com/reports/historical-data). A duration-price spread is never called an Indian yield-curve slope.

H.15 is officially released at16:15ET on business days; the inherited next-US-business-day18:00ET rule is a **conservative availability assumption**, not its publication time. [Federal Reserve release](https://www.federalreserve.gov/releases/h15/), [release calendar](https://www.federalreserve.gov/data/releaseschedule.htm). Yield histories are current-vintage market observations with prior-cache agreement, not reconstructed old provider-receipt vintages. This limitation remains beside interpretation.

Revised ICE OAS, NFCI and macro level series without historical vintages are excluded from primary forecasts. No authentic historical consensus, OIS/forward policy-expectation curve, precise firm import/export exposure, direct Indian yield curve, complete first-release PMI/trade/IIP panel or reliable US-employment calendar was recovered in the source packet. USD/CNH failed. These gaps are unavailable evidence, not zero measurements. Missing CPI/GDP documents and BLS403 are retained in the acquisition receipt.

Commodity fronts use undisclosed vendor roll rules and may contain roll discontinuities. They are **contract-chain price proxies**, not clean spot shocks. The legacy full-sample roll_flag is diagnostic only and is never a predictor. The primary market histories were retrieved retrospectively; assumed historical availability does not establish actual old downloads. Fresh completed cash data throughNov27 are captured [separately](post_freeze/receipt.json); none enters historical fits.''')
    definitions=[]
    for col in features.columns:
        if col=='day':continue
        text='Explicit as-of transformation in database_20261130.py'
        if col.endswith('_innov'):text='Current known change minus AR1 fitted on earlier126changes; divide earlier residualSD; clip[-5,5]. Statistical proxy, not consensus surprise.'
        elif col.endswith('_standard_change'):text='Current known one-session change / prior63sessionSD, shifted so current change is excluded from denominator.'
        elif re.search(r'_d(1|5|21)$',col):text='1/5/21NIFTY-clock change in log market level; yield series use percentage-point changes. Domestic returns are lagged completed sessions.'
        elif col.endswith('_level'):text='Known market level: logged price for price series; percent/percentage-point level for yields/curve.'
        elif col.endswith('_product'):text='One predefined product of prequential standardized innovations; no arbitrary interaction search.'
        definitions.append(dict(feature=col,definition=text))
    write('database/feature-definitions.csv',pd.DataFrame(definitions))
    report(3,f'''## Executive Summary

V28 separates levels,1/5/21session changes, standardized changes, persistent conditions and **statistical innovations**. It does not estimate the market's actual expectation. Every AR1 expectation, scaling median/SD, principal-component loading and forecast coefficient uses earlier eligible observations. The database contains62stored feature columns; each model uses a small predefined subset rather than all columns.

{md(pd.DataFrame(definitions))}

Known-price levels are reconstructed at08:55. New prices after that cutoff cannot enter that origin. The AR1 residual is a statistical forecasting error, not a CPI/FOMC/market-consensus surprise. Official first-release values and policy decisions remain separate event records and are used only after publication; headline releases themselves are not added to a revised macro panel. Historical consensus is unavailable. [Feature code and source definitions](code_snapshot/database_20261130.py), [feature values](database/features.csv), [availability](database/availability-casebook.csv.gz), [event receipts](database/authenticated-events.csv).''')
    report(4,f'''## Executive Summary

The tested India-specific transmission designs do not establish a new protected index-return advantage. Raw economic relations and relations conditional on global equity moves, domestic returns and volatility are estimated separately, using fully matured labels. Oil/rupee, rates/financials, dollar/EM risk and copper/industrial states are bounded predefined mechanisms. Association is not proof of causality.

{table('comparison/transmission-metrics.csv',['horizon','model','n','squared_error','squared_error_early','squared_error_later'])}

[Raw versus conditional index and sector results](comparison/raw-and-sector-transmission.csv) give the full rows for each mechanism, target and design. Sector outcomes are future sector log returns minus NIFTY return over exactly the same5/21sessions; no realized future sector movement is a current input. Indian bond-price changes are not translated into fabricated yield changes. Rate-sensitive financial/IT and energy/financial relative leadership are observable market-price conditions, not authenticated balance-sheet exposures.

In the auxiliary sector-relative tests, conditional rates/financial inputs worsen weekly MSE by0.000015840 (gain interval[−0.000032,−0.000004]) and monthly MSE by0.000047153. The monthly risk-appetite/infra point gain0.000025198 has an interval crossing zero. Industrial monthly relationships reverse by cohort while remaining unfavorable in aggregate. These do not establish stable economic transmission forecasts.

[Paired index intervals](comparison/transmission-intervals.csv), [raw and sector paired intervals/cohorts/phases](comparison/raw-and-sector-intervals.csv), [fitted states and last mature label dates](mechanisms/transmission-fitted-states.json), [all raw/sector cases](mechanisms/raw-and-sector-cases.csv.gz). Negative point effects and cohort reversals are retained. The direction/distribution verdict comes from exact protected-law comparisons, not an auxiliary regression beating a weaker raw baseline.''')
    report(5,f'''## Executive Summary

Additive economic states, four predefined interactions and a two-factor representation do not establish improved protected direction. The two-factor arm is a low-rank representation of its entire stated input design; ordinary shrinkage and dimensionality reduction remain alternative explanations. It is not proof of a latent economic regime.

{md(e[e.model.isin(['parent','common_controls','bias_slope','economic_factor2',*__import__('research.nifty_forecast_v28.endpoint_20261130',fromlist=['FAMILY']).FAMILY])][['horizon','model','n','brier','brier_early','brier_later','crps']])}

States such as rising oil/weak INR and dollar strength/EM weakness are observed combinations. They are not automatically “inflation expectations,” “growth repricing” or causal risk-appetite shocks. Models use past-fitted standardized innovations and a fixed ridge penalty. Exact duplicates are removed; delayed inputs, randomized interactions, global-only, domestic-only and volatility-only comparisons remain separate.

{md(ranks[ranks.domain.eq('economic_sign')])}

The39world null keeps the chronological common-market projection and jointly permutes economic residuals in5session blocks, refits the correction heads, and repeats selection over the actual9economic sign arms. It is a conditional nonstationary diagnostic, not an exact randomization p-value or cumulative V1–V28 adjustment. [All null worlds](validation/economic-refit-nulls.csv), [complete endpoint uncertainty](comparison/endpoint-intervals.csv).''')
    report(6,f'''## Executive Summary

The source packet authenticates72released/decided announcements by the freeze;70have at least one completed post-response target, on64distinct reacting decision dates. Family counts in the analyzed response table are {ev['counts']}. GDP has4episodes and Budget2; these cannot support elaborate separate event models. Event rows sharing a market date are not independent observations.

{table('comparison/event-metrics.csv')}

The first cash session whose close is at least15minutes after publication is the reacting session; forecasts begin the following morning. RBI/CPI/GDP publication assumptions remain in source metadata; FOMC night releases never borrow an earlier Indian close as a reaction. A full reacting cash session and accompanying next-as-of FX/yield/oil changes are observable responses, **not an isolated high-frequency announcement effect**. Other news can affect them.

Adding cross-asset responses lowers pooled event Brier but slightly worsens CRPS at both horizons; this is not a complete-law improvement. These auxiliary event populations differ from265/217core origins. Exact protected-parent comparisons are supplied only on the intersection. Intervals aggregate duplicate announcements to one decision-date loss before resampling.

{table('comparison/event-intervals.csv',['horizon','model','metric','n','gain','lower_b21','upper_b21','lower_b42','upper_b42'])}

First-release values and policy changes are retained, but consensus surprises are unavailable. [All dated responses and documents](events/response-cases.csv), [forecast laws and parameters](events/fitted-states.json), [matched parent subset](events/matched-parent-cases.csv), [source coverage/time gate](events/receipt.json).''')
    report(7,f'''## Executive Summary

Authentic dated constituent weights and a common-market-conditioned economic exposure model produce **265date-level comparisons and13,151positive-weight stock rows**. The aggregate active-return forecast is worse than a zero-active-return baseline: MSE **{cs['economic_mse']:.10f} versus {cs['baseline_mse']:.10f}**. It beats the within-sector randomized assignments, but that weaker comparison is insufficient when the simple baseline wins.

{md(pd.DataFrame(cs['intervals']))}

The39date-preserving within-sector permutation worlds have mean MSE{cs['permutation_mse_mean']:.10f}; rank fraction{cs['rank_fraction']:.3f}. This measures whether assigning the estimated exposures to the correct companies matters, not whether the aggregate forecast is useful. Every stock in the same macro episode shares common market risk.

Each stock target is its5session return minus its earlier-fitted beta times the same future index return. Conditioning removes the common market component in training and evaluation; this is an explicitly labeled **active-component target**, not a tradable full index/stock return law. Only earlier matured labels fit the new correction. At least90%observed constituent weight is required; no fabricated importer/exporter revenue shares, duration or company funding exposure is assigned.

[Date-level cases](constituents/date-cases.csv), [dated weighted stock predictions](constituents/weighted-exposure-cases.csv.gz), [source and target definition](constituents/receipt.json), [raw/conditional sector forecasts](comparison/raw-and-sector-transmission.csv).''')
    report(8,f'''## Executive Summary

**Short-lived risk should not be propagated unchanged across a month, but correcting that mistake does not establish a new winner.** HF correction with rho.5 has monthly RV CRPS0.022134, versus0.027337 for V27's persistent HF starting-state substitution and0.021846 for unmodified Gaussian EGARCH. A matched constant-multiplier arm scores0.029922: changing only decay within the same multiplicative architecture gives a clean lifetime ablation.

![Monthly component comparison](figures/monthly-component-risk.png)

{md(r[['horizon','model','n','rv_mae','rv_rmse','rv_crps','variance_qlike','expand25_brier','rv_cover80','rv_width80']])}

The persistent Gaussian latent path evolves with unchanged centering/innovations. The temporary log-variance correction is clip(log(HFstate/Gstate),−1.5,1.5) times rho^k. It scales all daily OHLC increments monotonically, preserving excursion/innovation donors and equal weights. Rho.5/.8 are fixed; a separate sensitivity estimates rho from past regular-session variation and clips it to[0,.85]. First-session-only, delayed5, randomized past correction, constant multiplier, constant persistent state, ordinary GARCH, Student/GJR, raw IV and the known no-leverage ablation are retained.

This is a parsimonious **conditional multiplicative component experiment**, not an estimated structural component-GARCH likelihood or state-space posterior. It distinguishes transient scaling from changing the initial persistent state or long-run parameter. No future realized HF measure is known or inserted. [Decay-only paired intervals](comparison/decay-only-ablation-intervals.csv), [strong-reference intervals](comparison/risk-path-intervals.csv), [original states and decay parameters](risk/origin-states.csv), [law definitions](risk/receipt.json).''')
    report(9,f'''## Executive Summary

Risk information has different lifetimes. GIFT-informed state helps the one-session auxiliary variance forecast; IV, prior HF and the EGARCH state remain stronger multi-session inputs than the tested yield/currency/oil innovations. Excluding the first future session weakens the interpretation that a gap-specific state should persist for a month. Prior-session first-hour variation is distinguished from V27's same-day10:15result.

![Risk lifetimes](figures/risk-information-lifetimes.png)

{table('comparison/information-lifetimes.csv',['horizon','kind','model','n','qlike'])}

These are **auxiliary mean-variance regression QLIKE** comparisons with horizon-specific matured populations, not the protected Gaussian law's square-expected-RV QLIKE. All information is known at08:55: first_hour_prior is the previous completed session. V27's separately clocked10:15first-hour result is preserved as prior evidence, not relabeled as a pre-open signal. Stored EGARCH/GIFT states cover the original forecast era; early missing training state values follow the stated training-only feature rules.

[Coherent-path incremental bands](comparison/incremental-bands.csv) separately score sessions1,2,3,4–5,6–10,11–15and16–21 using differences of cumulative variance expectations from the same path support. [Full band casebook](risk/incremental-band-cases.csv.gz), [regression forecasts](risk/lifetime-feature-cases.csv.gz), [matched21/42block uncertainty and phase/month sensitivity](comparison/information-lifetime-intervals.csv). Fixed decays were not optimized on evaluation scores. No claim is made that the auxiliary regression beats the protected full-law Gaussian benchmark.''')
    report(10,f'''## Executive Summary

The new economic corrections do not improve the protected coherent weekly/monthly return distributions. A small monthly **bias-only location** correction gives Brier0.209120 versus parent0.210496, while economic location gives0.213140. The bias-only change is below the predeclared.002Brier/.0001CRPS practical gates and is not new economic information. The weekly risk-only stack and monthly schedule interaction remain separately protected references.

![Endpoint attribution](figures/endpoint-attribution.png)

{md(e[['horizon','model','n','brier','log_loss','crps','mae','rmse','cover80','width80','mean','median']])}

Sign corrections are exact sign-KL projections of each parent law with within-sign shape/zero mass preserved. Location shifts move every log-return atom with its original weight, so probabilities, means, medians and quantiles come from one law. Magnitude arms use a sign-preserving conditional level-ratio correction, ridge toward1, half-shrink and[.8,1.25]scale bounds. They do not manufacture a new directional probability.

{table('comparison/magnitude-metrics.csv',['horizon','model','n','brier','crps','mae','cover80','width80'])}

Minimum40fully matured parent cases is required; earlier origins fall back to the exact parent. Counts are forecasts, not a claim that every row had an active fitted correction. [Complete law construction](endpoints/law-definition.json), [parent support](endpoints/parent-laws.npz), [per-origin transformations and scores](endpoints/cases.csv.gz), [magnitude laws](magnitude/law-definition.json), [fixed verdicts](validation/fixed-rule-endpoint-verdicts.csv).''')
    report(11,f'''## Executive Summary

All jointly reported endpoint/RV/range/drawdown/barrier metrics use the same1,024OHLC scenarios and equal weights at each origin. Fast decay limits the damage of a transient state, but does not establish superiority to the strongest protected endpoint/risk references. The no-leverage arm remains a prior exposed ablation.

{md(r[['horizon','model','n','endpoint_brier','endpoint_crps','rv_crps','range_crps','range_cover80','drawdown_crps','drawdown_cover80','up_touch_brier','down_touch_brier']])}

Future currencies, rates, commodities, macro releases and HF observations are **excluded as observed future inputs**. The slow latent volatility follows its simulated recursion; the known transient multiplier follows its declared decay. This is a conditional risk experiment rather than a jointly estimated macroeconomic scenario system. Paths retain overnight and regular-session OHLC increments inherited from the same historical donor library; no precise separately estimated future overnight/intraday dependence model is claimed. Intrabar first-passage ordering is unknown.

Independent domestic, sign-reweighted, contiguous/symmetric and fixed-excursion controls are reproduced below from their preserved matched casebooks. Architecture/source clocks remain those of each named reference; they are cross-family comparisons, while attribution to decay uses only the controlled Gaussian family.

{md(legacy)}

The novel controlled contrast holds its innovation and excursion library fixed instead of claiming an economic gain while changing donors. [Inherited complete control rows](comparison/inherited-path-controls.csv), [complete path recipes/hashes](risk/path-hashes.csv), [states](risk/origin-states.csv), [full RV laws](risk/rv-laws.npz), [all joint scores](risk/path-cases.csv.gz), [old path controls](../../../../nifty_forecast_v27/2026-11-26/run-001/V27_HIGH_FREQUENCY_INFORMED_MARKET_PATHS.md).''')
    report(12,f'''## Executive Summary

The12hypotheses and verdict criteria were written at **{reg['registered_before_new_features_scores_and_fits_utc']}**, before V28feature construction, fits or scores. No rule is inferred from the results. No new model clears the protected-target support gates. Every previously examined historical outcome remains research-exposed.

Support requires a practical gain(.002Brier,.0001endpoint CRPS,.0005annualized RV CRPS), positive later-cohort gain, positive lower95%bounds for both21/42session circular blocks, strong matched-parent success and an applicable representative null rank≤.05. Unsupported/partial/unavailable are retained rather than forcing a winner. [Immutable registered rule](registration.json).

{md(ranks)}

Economic nulls refit/reselect the actual9sign arms in39worlds while preserving chronological common-market projection. The39transient-state worlds preserve Gaussian paths/common shocks/slow state and jointly shuffle5session HF/GIFT correction ratios, then reselect among the3fixed-decay arms. They **hold upstream Gaussian/HAR fits fixed**; they are conditional mechanism nulls, not full upstream re-estimation or cumulative V1–V28correction. Past-AR decay is a separate sensitivity outside that fixed-decay rank.

All5/21disjoint-window phases, earlier/later cohorts, leave-evaluation-month-out sensitivity and both block lengths appear in the paired tables. Training-label episode deletions actually refit the correction head/scaler after removing outcomes overlapping January/April2026; upstream observed market-state histories are retained and this distinction is explicit. [Training deletion casebook](validation/training-episode-deletion-cases.csv.gz), [scope](validation/training-episode-definition.json).

Independent numerical verification reconstructed **{verified['endpoint_magnitude_laws']:,}endpoint/magnitude laws and{verified['risk_laws']:,}risk laws**. Max endpoint CRPS error{verified['max_abs_errors']['crps']:.3g}, risk CRPS error{verified['max_abs_errors']['rv_crps']:.3g}, QLIKE error{verified['max_abs_errors']['variance_qlike']:.3g}; expansion probabilities match exactly. {verified['raw_source_files']}raw payload hashes and{verified['availability_rows']:,}eligible source/date joins pass. Exact-copy and future-feature sentinels pass;3source-level HFfuture perturbations change the state by zero. [Independent checks](verification/independent-numerics.json), [sentinels](validation/endpoint-sentinels.json), [engineering corrections](verification/engineering-amendments.json).

These are code/arithmetic checks, not independent forecasting trials. Non-overlapping market outcome counts remain53weekly/11monthly; event/stock row counts cannot increase them. Revised series, undisclosed futures rolls, conservative historical availability, incomplete release coverage and very short history limit economic interpretation.''')
    # Reports13/14 are owned and frozen by the independent operational lane.
    sections=[]
    for k,title in [(1,'Weekly direction'),(2,'Monthly direction'),(3,'Weekly return distributions'),(4,'Monthly return distributions')]:
        h=5 if k in [1,3] else 21;metric='brier' if k in [1,2] else 'crps'
        sections.append(f'## {k}. {title}\n\n'+md(e[e.horizon.eq(h)].sort_values(metric)[['model','n','brier','log_loss','crps','mae','rmse','cover80','width80']]))
    sections+=['## 5. Cross-asset economic information\n\n'+table('comparison/transmission-metrics.csv',['horizon','model','n','squared_error','squared_error_early','squared_error_later']),
               '## 6. Economic-event responses — separate populations\n\n'+table('comparison/event-metrics.csv'),
               '## 7–8. Temporary and persistent risk\n\n'+md(r[['horizon','model','n','rv_mae','rv_rmse','rv_crps','variance_qlike','rv_cover80','rv_width80']]),
               '## 9. Expansion and contraction\n\n'+table('comparison/complete-risk-distribution-metrics.csv',['horizon','model','n','expand25_brier','expand25_log_loss','expand50_brier','expand50_log_loss','contract20_brier','contract20_log_loss']),
               '## 10. Complete market-risk distributions\n\n'+md(r[['horizon','model','n','endpoint_crps','rv_crps','range_crps','drawdown_crps','up_touch_brier','down_touch_brier']])]
    point=pd.read_csv(V27/'reproduction/protected-points.csv')
    report(15,'## Executive Summary\n\nThe original265/217populations and53/11disjoint outcomes remain unchanged. Every row names a single model; best metrics from different constructions are never spliced. Event/sector/lifetime tables have their own explicitly labeled populations.\n\n'+'\n\n'.join(sections)+'\n\n### Protected point/event references\n\nThese remain distinct point-volatility/Bernoulli constructions, not complete path/RV laws. No CRPS is fabricated for them.\n\n'+md(point)+'\n\n[Inherited independent/sign-reweighted/symmetric/contiguous and fixed-excursion path controls](comparison/inherited-path-controls.csv) are compared in report11.\n\n[All paired block intervals and phase/cohort/month sensitivities](comparison/endpoint-intervals.csv) · [Risk uncertainty](comparison/risk-path-intervals.csv) · [Calibration bins with counts](comparison/calibration-bins.csv) · [Raw and sector transmission](comparison/raw-and-sector-transmission.csv).')
    report(16,f'''## Executive Summary

**V28 does not establish new weekly/monthly directional information from the tested bond, currency, commodity or economic-repricing mechanisms.** The controlled comparison supports a narrower modeling distinction: allowing a temporary adjustment to decay reduces damage here. It does not beat unchanged Gaussian EGARCH on the protected monthly risk law.

1. **New economic direction was not established.** Pure sign corrections, additive/interaction/factor designs and joint economic location corrections fail the strong protected-parent/practical-effect gates. Monthly economic location Brier0.213140 and CRPS0.023485 trail the V23parent0.210496/0.022751. It improves the later cohort's Brier(.229725vs.248618) while worsening earlier(.204201vs.189948); selection on the later cohort would mislead. The bias-only location arm reaches0.209120/.022711, below the required practical improvement and attributable to ordinary location adjustment, not economic intelligence. Weekly V26 risk-only Brier0.217366 and V25direct/VAR CRPS0.010063532 remain distinct references.
2. **Transient/persistent separation limits contamination.** Monthly HF rho.5CRPS0.022134 compares with V27persistent-HF0.027337 and a matched constant multiplier0.029922, but remains worse than Gaussian0.021846. QLIKE is0.170702versus Gaussian0.170057; expansion Brier0.154714versus0.151577. Its monthly CRPS gain versus Gaussian is−0.000288 with block21interval[−0.000737,+0.000133], and the later cohort is worse. Weekly transientGIFT improves Gaussian QLIKE0.362260→0.302179 and expansion Brier0.172050→0.163825, yet rawIV is stronger at0.292500/0.153733. Weekly rawIV CRPS0.025825 also beats transientGIFT0.026876 and Gaussian0.026916; the tiny transient CRPS gain is below the predeclared practical gate. The no-leverage0.021745monthly arm is a pre-existing exposed ablation, not a V28discovery.
3. **Risk information lifetime depends on its source.** GIFT is most helpful near the first session; prior HF/IV/EGARCH states contribute farther out in auxiliary risk regressions. Yield/currency/oil innovations do not beat the existing volatility controls. Cumulative, excluding-first-session and coherent incremental-band forecasts are retained separately; auxiliary QLIKE and populations must not be substituted for protected metrics.
4. **Event diffusion is not a new full-law success.** There are70analyzed announcements on64reacting decision dates, with only4GDP/2Budget episodes. Adding cross-asset reactions improves pooled Brier but slightly worsens CRPS at both horizons. These are post-response auxiliary forecasts, not pre-event or consensus-surprise predictions.
5. **Company-level exposure does not rescue the index.** Dated constituent weights support265date-level active-component comparisons. Economic MSE{cs['economic_mse']:.10f} is worse than zero-active{cs['baseline_mse']:.10f};39within-sector random assignments are worse still. Beating random assignment does not overcome the simple baseline or create13,151independent macro observations.

All conclusions concern exposed2025–2026history. The protocol/verdicts preceded evaluation; no null correction removes cumulative V1–V28selection. Thirty primary market series,62stored feature views,278verified source payloads,1,325exact prior path hashes and20,244independently checked endpoint/risk-law rows support auditability, not market certainty. Current-vintage yield histories, conservative receipt assumptions, undisclosed commodity rolls, missing direct Indian yield/consensus vintages and incomplete macro release histories limit interpretation.

The operational task remains separate and unchanged in V28. It preserves17original issues, two V5settlements on one market window and13pending records;28read-only checks pass. No new scheduler, model promotion, live order or backdated forecast is created. New completed cash observations throughNov27 are kept outside the frozen training/evaluation data.

[Complete comparison](V28_COMPLETE_MODEL_COMPARISON.md) · [Validation](V28_VALIDATION_AND_FALSIFICATION.md) · [Operational status](V28_OPERATIONAL_STATUS.md) · [Forward ledger](V28_FORWARD_RESEARCH_LEDGER.md).''')
    report(17,'''## Executive Summary

Keep the protected models and frozen prospective panel. A larger arbitrary cross-asset matrix is not justified by these results. The most informative next comparison would distinguish how temporary risk is measured from how quickly it should decay, using genuinely prospective completed outcomes within the authorized2026window.

1. **Prospective temporary-risk measurement.** Compare unchanged Gaussian, first-session-only adjustment and one fixed short decay with the same law/support/budget. Preserve current rawIV reference and exact issue clocks. Primary outcome must be the already defined5/21session RV CRPS, not a newly chosen event after results.
2. **Verified economic expectations.** Acquire authentic dated consensus or rate-expectation instruments and publication vintages before testing “expectation repricing.” Current statistical innovations cannot answer that stronger question. Direct Indian yield/curve and funding data require genuine historical observations, not price-index relabeling.
3. **Event-response replication.** Keep one pooled post-response rule and exact reaction/decision clocks; add authenticated missing releases only under an explicitly versioned data amendment. More companies do not create more policy episodes. No elaborate GDP/Budget family should be fitted to4/2events.
4. **Reduce source ambiguity.** Recover dated individual commodity contracts/roll schedules and issuer-disclosed economic exposures. Separate clean observed price changes from contract-chain discontinuities; preserve failed source requests.
5. **Finish operational qualification.** Retain the exact V24rolling217law replay, recovered7GIFT residual rows and3VAR state refits as engineering progress. Full V23current17field state, V24current donor/parent continuation, actual new-day GIFT captures and complete VAR prequential production remain gated. Do not substitute approximations under old identifiers.

No new model is authorized for promotion by these retrospective results. No target beyondDecember2026, pre2025state or trade is introduced. Already verified forecasting configurations must continue independently at their valid cutoffs.''')
    figures()
    print('V28 statistical reports and3figures written; operational reports preserved',flush=True)


if __name__=='__main__':main()
