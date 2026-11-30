"""Source-backed V24 reports. Never writes to a predecessor version."""
from textwrap import dedent
import re
from .common import *

def csv(name):return pd.read_csv(OUT/name)

def cell(v):
    if isinstance(v,(list,dict)):return str(v).replace('|',' / ')
    if pd.isna(v):return '—'
    if isinstance(v,(float,np.floating)):return f'{v:.6f}'
    return str(v).replace('|',' / ').replace('\n',' ')

def table(frame,columns=None):
    x=frame if columns is None else frame[list(columns)]
    if x.empty:return '*No eligible rows.*'
    return '\n'.join(['| '+' | '.join(str(c).replace('_',' ') for c in x.columns)+' |','| '+' | '.join('---' for _ in x.columns)+' |',
        *['| '+' | '.join(cell(v) for v in r)+' |' for r in x.itertuples(index=False,name=None)]])

def evidence(*names):return 'Evidence: '+ ' · '.join(f'[{n}]({n})' for n in names)+'.'

def prose_spaces(value):
    words='January|February|March|April|May|June|July|August|September|October|November|December|The|the|all|only|of|to|at|by|before|after|through|from|about|than|least|last|most|with|and|or|every|both|below|above|fixed|original|prior|matched|monthly|weekly|minimum|maximum|half|two|four|seven|ten|thirteen|seventeen|each|first|same|shape|Student-t'
    return re.sub(r'\b('+words+r')(?=[0-9])',r'\1 ',value)

def report(number,*parts):
    title=REPORTS[number-1].replace('_',' ').title()
    body=prose_spaces('\n\n'.join(dedent(p).strip() for p in parts))
    (OUT/f'V24_{REPORTS[number-1]}.md').write_text(f'# V24 — {title}\n\n{body}\n\nAll historical results are research-exposed. No table constitutes independent validation or a trading instruction.\n\n[Research index](NIFTY_V24_RESEARCH.md)\n',encoding='utf-8')

def figures():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'figure.facecolor':'#fafbfd','axes.facecolor':'#fafbfd',
        'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#d0d9e2','axes.labelcolor':'#25354a','text.color':'#25354a'})
    models=['calibration_intercept','calibration_slope','conditional_calibration','v23_shape','v23_sign_mass','shape_rolling_median_idr']
    labels=['Causal intercept','Causal intercept + slope','Six-input conditional','V23 domestic shape','V23 sign mass on parent','Rolling historical shape']
    c=csv('paired-family-intervals.csv.gz');c=c[c.horizon.eq(21)&c.reference.eq('parent')&c.block.eq(21)]
    fig,axs=plt.subplots(1,2,figsize=(12.5,4.8),layout='constrained',sharey=True)
    for ax,metric,scale,title in zip(axs,['brier','crps'],[1,10000],['Brier improvement','CRPS improvement (basis points)']):
        f=c[c.metric.eq(metric)].set_index('model').reindex(models)
        for i,r in enumerate(f.itertuples()):
            ax.plot([r.simultaneous_lower*scale,r.simultaneous_upper*scale],[i,i],color='#a8bac9',lw=3)
            ax.scatter(r.gain*scale,i,color='#14695f' if i>=3 else '#ba704b',s=37,zorder=4)
        ax.axvline(0,color='#697d90',lw=.9);ax.set_yticks(range(len(labels)),labels);ax.grid(axis='x',alpha=.15)
        ax.set_title(title,loc='left',fontweight='bold');ax.set_xlabel('Positive values favor the candidate')
    axs[0].invert_yaxis();fig.suptitle('Monthly forecasts versus V21 positioning parent',fontsize=16,fontweight='bold')
    fig.text(.52,-.035,'217 exposed origins · 11 disjoint windows · 21-session blocks · 999 resamples · intervals cover the bounded V24 family per metric',ha='center',fontsize=9)
    fig.savefig(OUT/'monthly-calibration-and-shape.png',dpi=155,bbox_inches='tight');plt.close(fig)
    f=csv('probability-cases.csv.gz');p=f[f.horizon.eq(21)&f.model.eq('parent')].sort_values('day').set_index('day')
    q=f[f.horizon.eq(21)&f.model.eq('v23_shape')].set_index('day').reindex(p.index)
    z=f[f.horizon.eq(21)&f.model.eq('calibration_intercept')].set_index('day').reindex(p.index)
    fig,axs=plt.subplots(2,1,figsize=(11.5,5.8),layout='constrained',sharex=True)
    dates=pd.to_datetime(p.index)
    for v,label,color in [(p,'V21 parent','#8394a7'),(q,'V23 shape','#116e61'),(z,'Causal intercept','#bb7048')]:axs[0].plot(dates,v.p,label=label,color=color,lw=1.1)
    axs[0].set_ylabel('Positive-return probability');axs[0].legend(frameon=False,ncol=3,fontsize=9);axs[0].set_ylim(0,1)
    for v,label,color in [(q,'V23 shape','#116e61'),(z,'Causal intercept','#bb7048')]:axs[1].plot(dates,np.cumsum(p.brier-v.brier),label=label,color=color,lw=1.4)
    axs[1].axvspan(pd.Timestamp('2026-08-28'),pd.Timestamp('2026-09-28'),color='#dbe7ed',alpha=.7)
    axs[1].axhline(0,color='#8da0b0',lw=.7);axs[1].set_ylabel('Cumulative paired Brier gain');axs[1].set_xlabel('Issue date · shaded: most favorable 21-origin block')
    for ax in axs:ax.grid(alpha=.12)
    fig.suptitle('The monthly gain is concentrated in dependent episodes',fontweight='bold',fontsize=15)
    fig.savefig(OUT/'monthly-probabilities-and-episodes.png',dpi=155);plt.close(fig)
    f=csv('path-model-comparison.csv');f=f[f.horizon.eq(21)&f.scope.eq('combined')].set_index('model')
    keys=['india_independent_days','constant_vol_diffusion','student_t_gjr_same_anchor'];labels=['Independent Indian days','Constant-volatility bridge','Student-t GJR bridge']
    fig,axs=plt.subplots(1,4,figsize=(13.1,4.1),layout='constrained',sharey=True)
    for ax,metric,scale,title in zip(axs,['terminal_crps','range_crps','rv_mae','expansion_brier'],[10000,10000,100,1],['Endpoint CRPS (bp)','Range CRPS (bp)','Annualized RV MAE (%)','Expansion Brier']):
        for i,k in enumerate(keys):
            a=f.at[k+'/unchanged',metric]*scale;b=f.at[k+'/v23_shape',metric]*scale
            ax.plot([a,b],[i,i],color='#b0bfcd',lw=3)
            ax.scatter(a,i,color='#7d8e9f',s=35,label='Original weights' if i==0 else None)
            ax.scatter(b,i,color='#137363',marker='D',s=30,label='V23 sign weights' if i==0 else None)
        ax.set_title(title,loc='left',fontsize=10,fontweight='bold');ax.grid(axis='x',alpha=.15);ax.set_yticks(range(3),labels)
        ax.tick_params(axis='x',labelsize=8)
    axs[0].invert_yaxis();axs[-1].legend(loc='lower right',bbox_to_anchor=(1,-.38),frameon=False,fontsize=8)
    fig.suptitle('Endpoint calibration changes the entire joint risk law',fontweight='bold',fontsize=15)
    fig.text(.57,-.045,'1024 complete OHLC paths per origin · matched09:10 clock · lower losses are better · exposed point estimates; intervals in the report',ha='center',fontsize=9)
    fig.savefig(OUT/'monthly-joint-path-tradeoffs.png',dpi=155,bbox_inches='tight');plt.close(fig)

def main():
    all_=csv('complete-model-comparison.csv');combined=all_[all_.scope.eq('combined')]
    def pick(h,models,scope='combined',cols=None):
        x=all_[all_.horizon.eq(h)&all_.scope.eq(scope)].set_index('model').reindex(models).reset_index()
        return table(x,cols or ['model','n','disjoint_n','brier','crps','log_loss','accuracy','balanced_accuracy','auc'])
    def paired(h,models,ref='parent',metric='brier'):
        x=csv('paired-family-intervals.csv.gz');x=x[x.horizon.eq(h)&x.reference.eq(ref)&x.metric.eq(metric)&x.block.eq(21)&x.model.isin(models)]
        return table(x,['model','gain','paired_lower','paired_upper','simultaneous_lower','simultaneous_upper'])
    core=['parent','v23_shape','v23_sign_mass','calibration_intercept','calibration_slope','conditional_calibration','shape_rolling_median_idr']
    receipt=read('reproduction-receipt.json');registry=read('registration.json');ledger=read('forward-ledger.json')
    scope='The primary historical vintage is January2025–November17,2026. All new acquisition after that freeze is stored separately and enters current-data dry-runs or forward settlement only. Primary forecasts are five and21 cash sessions at the original native09:10 IST clock, with inputs available by08:55. The217 monthly and265 weekly outcomes have already been studied repeatedly.'
    report(1,
        f"Independently recomputed positive mass, arithmetic mean, Brier and exact weighted CRPS for all {receipt['replayed_v23_laws']:,} V23 laws and {receipt['replayed_matched_expert_laws']:,} matched-expert laws. The largest proper-score difference is below2e-16. Recovered5,832 complete benchmark laws with original target dates and clocks; no predecessor research writer was invoked.",
        scope,
        'The custody audit checked480 predecessor file/code records. Fifty-two text records differ only by Git LF/CRLF transport; the normalized text was checked, while binaries remain byte exact. The later verification rechecks the checkout hashes recorded at the start of V24. V1–V2 remain archive provenance where their pre2025 fitted-state boundary is unresolved; their models are not imported into the eligible experiment.',
        '## Correct weekly references',pick(5,['V22/exact_v14','V22/v18_corporate_native','V22/omit_latest_21_training_origins','V22/anchor_asymmetry','V22/secondary_location_beyond_gift','V23/residual_worst_environment','parent']),
        'V23/protected_direction is the inherited V22 direction reference. The actual best V23 retrospective weekly Brier is residual_worst_environment0.218097; the actual V23 distribution lead is component_location_only CRPS0.010090. Both are retained when assessing new work.',
        '## Correct monthly references',pick(21,['V22/exact_v14','V22/v19_position_native','V22/smooth5','V22/anchor_aggregate_position','V22/parent_mixture_foreign_tail','v23_shape','v23_sign_mass']),
        'The protected08:55 IV/GJR and high-budget path references retain their original clocks in copied V23 evidence. New09:10 path comparisons use a separately labelled carried-forward input lane; their native sign adjustment is never represented as available at08:55.',
        evidence('reproduction-receipt.json','predecessor-custody.csv','benchmark-leaderboard.csv','benchmark-cases.csv.gz','benchmark-laws.npz','reproduced-v23-larger-simulation-path-summary.csv'))
    decomp=csv('reproduced-shape-attribution.csv')
    report(2,
        'Monthly probability bias is substantial: the V21 parent averages0.579178 positive probability against an exposed realized rate0.437788. V23 shape replacement lowers the forecast average to0.549138. It also changes dates differently. These are diagnostics of the existing law, not permission to use the full-sample rate in an earlier forecast.',
        pick(21,core,cols=['model','probability','positive_rate','probability_bias','probability_sd','diagnostic_intercept','diagnostic_slope','auc','brier']),
        'Diagnostic intercept/slope are fitted to the whole displayed evaluation sample with a tiny fixed ridge and are never fed back into a forecast. Ranking treats probabilities equal to12 decimal places as ties so summation order cannot create spurious AUC differences between mathematically identical sign laws.',
        '## Exact attribution',table(decomp),
        'For e=p−y and d=p_new−p, Brier improvement equals −2E[e]E[d]−E[d]²−2Cov(e,d)−Var(d). The first two terms are the average-shift contribution; the rest is the date-specific contribution. They are0.007592 and0.005731, about57% and43% of0.013323. This algebra uses realized outcomes for attribution and is not a causal forecast or proof of new information.',
        'Full law forensics record arithmetic mean/variance, log mean/median/variance/skewness, sign/zero masses, conditional positive and negative magnitudes, interdecile width, expected lower/upper10% returns and semivariances for every recovered/new law. The identity E[R] = p_pos × E[R|R>0] + p_neg × E[R|R<0] is checked. Higher positive mass need not imply higher mean: conditional loss and gain magnitudes differ.',
        evidence('complete-law-shape-forensics.csv.gz','law-geometry-associations.csv.gz','probability-correction-attribution.csv','brier-reliability-resolution.csv','reliability-bins.csv.gz'))
    controls=['parent','neutral_sign','expanding_frequency','rolling_frequency','beta_binomial_frequency','nonoverlap_beta_frequency','fixed_neutral_shrink','fixed_frequency_shrink','calibration_intercept','calibration_slope','conditional_calibration','v23_shape']
    report(3,
        'The registered simple causal controls do not explain most of V23’s monthly improvement. Intercept-only calibration changes monthly Brier from0.223819 to0.223708; the shape law reaches0.210496. This result is conditional on these fixed penalties and memories. It does not rule out every possible future calibration design.',
        'At every origin the fit uses at most126 already matured parent forecasts, minimum30; otherwise the parent is retained. The model is logit(q)=logit(p)+a+b·logit(p)+z·γ. Fixed mean-loss L2 penalties are0.10 for a,0.50 for deviation b, and1.0 for standardized conditional effects. Training-only medians/scales, four-standard-deviation clipping, all coefficients, bootstrap counts and eligibility dates are archived. There is no tuning sweep.',
        '## Monthly controls',pick(21,controls),'## Weekly controls',pick(5,controls),
        'Expanding/rolling historical sign frequencies, Beta(10,10), a disjoint-phase Beta control and fixed20% shrinkages use matured2025+ market outcomes only. The unconditional historical frequency performs poorly in this changing sample. A whole-sample average probability correction appears only in hindsight-diagnostics.csv and cannot be issued.',
        'The exact binned Brier decomposition saves reliability−resolution+uncertainty plus a within-bin variance/covariance remainder. Retaining that remainder avoids falsely presenting the usual three-term binned approximation as an exact identity for continuous probabilities. Small bin counts and overlap limit interpretation.',
        evidence('calibration-fit-parameters.csv.gz','complete-calibration-fitted-states.json.gz','complete-calibration-state-verification.json','training-receipts.jsonl.gz','hindsight-diagnostics.csv'))
    info=['parent','calibration_intercept','conditional_calibration','shape_feature_calibration','constant_past_shape_correction','random_past_shape_correction','persistent_random_correction','delayed_shape_correction','v23_shape']
    report(4,
        'V23’s date-specific component is an exposed association, not established incremental predictive resolution. A causal six-input conditional calibrator and a one-input shape-correction calibrator fail to improve the proper-score point estimate. Delaying the correction five issue dates still produces a fairly similar monthly Brier, which weakens an interpretation based on precise day-specific timing.',
        pick(21,info),paired(21,['v23_shape','conditional_calibration','constant_past_shape_correction','delayed_shape_correction'],'calibration_intercept'),
        'The six conditional inputs are FII21-session position change, participant concentration, domestic financial rotation, official equal-weight participation, completed corporate price reaction and trailing volatility. All are read from their prior as-of snapshots; imputation/normalization uses only matured fitting rows. The separate shape-feature model receives the logit difference between shape and parent.',
        'Random controls draw from eligible old corrections or use a fixed seeded persistent AR(1) process. The additional blocked-past correction averages an already matured21-origin correction block. A separate39-run evaluation-wide block permutation of adjustments is explicitly a hindsight falsification diagnostic, never a forecast candidate. It is not conflated with the refit/reselection null experiment.',
        'The original monthly gain drops to0.002883 after removing its most favorable21-origin block, August28–September28,2026, and0.001437 after removing42 origins. Those are robustness deletions selected with hindsight. Complete leave-month and all observed-calendar phases remain visible, including unfavorable phases.',
        'Final review corrected a warm-up error isolated to this delay control: the first five dates had incorrectly reused the first known correction while being marked inactive. The ten total weekly/monthly cases now use the unchanged parent. Their prior full laws and scores are retained, and the matched endpoint summaries were regenerated. No primary fit, V23 candidate or path weight changed.',
        '![Monthly probability and episode sensitivity](monthly-probabilities-and-episodes.png)',
        evidence('evaluation-stability.csv.gz','date-adjustment-block-permutation-summary.csv','additional-falsification-cases.csv.gz','law-geometry-associations.csv.gz','delay-warmup-amendment.json'))
    shape_names=[m for m in combined[combined.horizon.eq(21)].model if m.startswith('shape_') and m.endswith('median_idr')]
    report(5,
        'Rolling historical shape replacement gives monthly Brier0.212337 and CRPS0.022705. The latter is a slightly better retrospective CRPS point estimate than the V23 sign-reweighted law0.022751. Its gain0.0000467 has a paired and family interval spanning zero; it is not a confirmed improvement.',
        pick(21,['parent','v23_shape','v23_sign_mass',*shape_names]),
        'Twelve fixed mechanisms were evaluated under two constraints: expanding returns, last126 matured returns, volatility-normalized arithmetic returns, chronological standardized residuals, symmetric returns, Gaussian log shape, Student-t6 log shape, seeded random85-donor subsets, and one binary conditioning gate each for volatility, trend, positioning and breadth. Conditional donors receive35% mass mixed with65% unconditional history when at least30 eligible donors exist. There is no learned gate or combinatorial state partition.',
        'The median/interdecile map is affine in log returns and retains the protected parent’s log median and10–90 width. The arithmetic mean/variance map retains its first two arithmetic moments. The latter does not preserve median, sign mass or log skew. Mean preservation and quantile preservation answer different questions and must not be pooled as equivalent evidence.',
        'Normalized arithmetic donors use the fixed1% unit before any log transformation. Its arbitrary unit cancels under the arithmetic affine moment map; it does not cancel exactly under the log-quantile map. That branch is a declared heuristic sensitivity, not a unit-invariant standardized-log-return claim. Degenerate donor support is explicitly rejected when it cannot meet a requested nonzero width/variance.',
        'An initial implementation exponentiated unit-scale standardized values before arithmetic moment mapping and produced artificial skew. The entire first pass, outputs and code snapshot are preserved in implementation_first_pass, excluded from primary ranking, with the numerical amendment recorded before the corrected run. No penalty was retuned after this correction.',
        paired(21,['shape_rolling_median_idr'],'v23_sign_mass','crps'),
        evidence('shape_mapping_implementation_amendment.json','probability-laws.npz','training-receipts.jsonl.gz','new-model-ranks.csv','complete-law-shape-forensics.csv.gz'))
    report(6,
        'Sign and magnitude can be varied separately, but reproducing the same directional probability does not reproduce the same full distribution. All V23-sign variants share monthly Brier0.210496. Naively replacing the conditional magnitudes with recent raw historical magnitudes worsens monthly CRPS to about0.024535; keeping the parent conditional magnitudes gives0.022751.',
        pick(21,['parent','v23_sign_mass','signmag_intercept_historical','signmag_intercept_risk_scaled','signmag_shape_historical','signmag_shape_risk_scaled','signmag_historical_historical','signmag_historical_risk_scaled'],cols=['model','brier','crps','magnitude_mae','mae','coverage80','width80']),
        'The registered constructions combine three sign sources—causal intercept, V23 shape and historical Beta sign—with two eligible magnitude libraries: recent arithmetic returns or volatility-normalized log returns rescaled to the original weekly IV/monthly GJR risk reference. Zero mass is absent in those continuous donor libraries. If either sign is missing, the complete parent is retained instead of inventing a gain/loss sample.',
        'Sign-and-magnitude identities are checked per law. Magnitude MAE compares predicted E|R| with realized|R|; ordinary MAE compares E[R] with R. Their different objectives remain separate columns. Endpoint risk rescaling is not evidence that a full OHLC or intraday path has the desired realized-volatility law.',
        evidence('complete-law-shape-forensics.csv.gz','complete-model-comparison.csv','probability-laws.npz'))
    constraint=csv('constraint-feasibility.csv')
    constraint['sign_error']=abs(constraint.achieved_probability-constraint.target_probability)
    report(7,
        'The sign-only information projection rescales existing positive and negative atom weights to the desired unconditional sign masses while keeping zero mass and each conditional magnitude law unchanged. This is the minimum relative-entropy distortion on that support under the sign constraint. It generally changes the arithmetic mean and variance.',
        'The second projection adds preservation of the original arithmetic mean. Within each sign it exponentially tilts weights by a common return multiplier and solves one root. A requested mean must lie in the sign-weighted convex hull. Missing signs, excessive positive mass with a zero atom, a degenerate donor or a failed finite bracket are explicit infeasibilities with a labelled unchanged fallback; no support is fabricated.',
        table(constraint.groupby(['horizon','status'],as_index=False).agg(n=('day','size'),maximum_mean_change=('mean_change',lambda a:abs(a).max()),maximum_sign_error=('sign_error','max'))),
        pick(21,['parent','calibration_intercept','minimum_distortion_sign_mean','half_intercept_corrected_law','location_error_correction'],cols=['model','brier','crps','mae','magnitude_mae','tail_down_brier','tail_up_brier']),
        'The full projection is compared with a fixed half-corrected law mixture and a bounded chronological location-error shift. No retrospective mixture share is fitted. The full per-case constraint table reports requested and achieved probabilities and actual mean changes; the summary counts include early unchanged calibration fallbacks and do not turn them into active learned fits.',
        evidence('constraint-feasibility.csv','contract-test-results.txt','probability-cases.csv.gz','probability-laws.npz'))
    threshold=csv('threshold-score-summary.csv')
    report(8,
        'Seven ordered exceedance probabilities are calibrated at fixed and risk-scaled thresholds. Each active event uses its own prior-only intercept correction when both outcome classes have at least10 examples. Equal-weight decreasing PAVA repairs crossings. This makes one monotone CDF at the chosen cuts, not seven unrelated directional bets.',
        'Weekly fixed cuts are−3%,−2%,−1%,0,+1%,+2%,+3%; monthly cuts are−10%,−5%,−3%,0,+3%,+5%,+10%. Scaled cuts are−1.5,−1,−0.5,0,0.5,1,1.5 times the original horizon IV/GJR scale, floored at0.2%. Each training event uses its own origin’s threshold, not today’s threshold applied retrospectively.',
        table(threshold[threshold['style'].eq('fixed')],['horizon','threshold_number','n','mean_threshold','parent_brier','brier','mean_probability','observed']),
        pick(21,['parent','threshold_fixed_1point_bins','threshold_fixed_4point_bins','threshold_scaled_1point_bins','threshold_scaled_4point_bins'],cols=['model','brier','crps','log_loss','mae','coverage80','width80','tail_down_brier','tail_up_brier']),
        'A threshold vector alone does not identify within-bin shape or tails. Both one-midpoint and four-midpoint finite bin constructions are retained. Outer bounds use the parent support, matured historical extrema and minimum spacing; no future evaluation extreme is used. These new atoms and bounded-tail assumptions are explicit. Both constructions match the same ordered threshold probabilities, but their quantiles and CRPS differ. The event calibration does not deliver a convincing full-law winner.',
        evidence('threshold-cases.csv.gz','threshold-score-summary.csv','complete-calibration-fitted-states.json.gz','probability-laws.npz'))
    report(9,
        'Tail and asymmetry comparisons retain distinct upside/downside event scores, lower/upper quantile losses, interval misses, expected lower/upper10% returns and downside/upside semivariance. Good positive-return probability does not guarantee a good downside tail, and a better CRPS alone does not guarantee symmetric coverage.',
        pick(21,['parent','v23_shape','v23_sign_mass','shape_rolling_median_idr','shape_symmetric_median_idr','shape_gaussian_median_idr','shape_student_t_median_idr','minimum_distortion_sign_mean'],cols=['model','tail_down_brier','tail_up_brier','interval80','lower_miss','upper_miss','coverage80','width80','mae']),
        'The primary tail events are below−2%/above+2% weekly and below−5%/above+5% monthly, with strict inequality matching the exact law scorer. Weighted expected shortfall integrates exactly10% of the support mass, taking a fractional boundary atom when necessary. It is a predictive tail mean, not a conditional estimate fitted to the evaluation losers.',
        'Gaussian and Student controls are specified in log-return shape before the declared constraint map. Historical tails are finite because the observed sample is finite. No claim of calibrated unseen crash severity follows from good central performance. Original IV/GJR risk forecasts remain protected and are assessed separately from these endpoint distribution transformations.',
        'All results have only11 disjoint monthly windows. Endpoint-tail scores and path-touch scores refer to different events and are not treated as interchangeable. Changes in expected shortfall without independent rare-event evidence remain descriptive.',
        evidence('complete-law-shape-forensics.csv.gz','law-geometry-associations.csv.gz','paired-family-intervals.csv.gz','path-model-comparison.csv'))
    uncertainty=csv('parameter-mixture-uncertainty.csv.gz')
    report(10,
        'Each eligible origin refits32 slope/intercept calibrators using circular blocks of max(5,h) training cases. Their predicted probabilities define a complete parameter-mixture law on the parent’s conditional sign supports. This separates estimation uncertainty in sign mass from the predictive return dispersion already present inside each law.',
        table(uncertainty.groupby('horizon',as_index=False).agg(active_origins=('day','size'),mean_parameter_sd=('parameter_sd','mean'),maximum_parameter_sd=('parameter_sd','max'),average_uncertainty_share=('mixture_share','mean'))),
        pick(21,['parent','calibration_intercept','calibration_slope','parameter_averaged_probability','fixed_parameter_frequency_shrink','uncertainty_frequency_shrink','v23_sign_mass']),
        'The uncertainty rule is fixed: mix the parameter-averaged sign mass with the causal Beta frequency at min(0.5,sd/(0.05+sd)). A fixed25% share is a matched control. More estimated uncertainty is not interpreted as new directional information. In this sample the uncertainty rule often reaches its cap and does not establish an advantage.',
        'Saved10,000+ bootstrap parameter states include exact training counts, coefficient vectors and original probabilities; the replay receipt reports the verified total. Bootstrap10–90% spread is uncertainty conditional on the inherited laws, training design and penalty, not a credible interval covering source revisions, all model choices or rare regime changes.',
        'Numerical simulation sensitivity is studied separately by splitting the same1024 saved paths into two512-path halves while preserving the intended sign mass. The V23 independent1024/4096 two-seed comparisons are copied unchanged for a larger-budget reference. Neither exercise increases the number of market outcomes.',
        evidence('parameter-mixture-uncertainty.csv.gz','complete-calibration-state-verification.json','monte-carlo-sensitivity-summary.csv','reproduced-v23-parameter-and-source-uncertainty-summary.csv','reproduced-v23-larger-simulation-path-summary.csv'))
    multi=csv('multihorizon-model-comparison.csv')
    report(11,
        'The six-horizon comparison does not support a universal shared calibration correction. In this fixed Student-t/GJR path panel, independent calibration improves the5-session Brier point estimate but worsens1,10,15 and21 sessions. Shared intercept and a regularized log-horizon effect also fail to provide a consistent improvement.',
        table(multi[multi.scope.eq('combined')],['horizon','model','n','disjoint_n','brier','crps','log_loss']),
        'This is a secondary comparison on the same217 original monthly origins. Its5-session row is not the original265-origin weekly population. Outcomes are genuinely observed path prefixes of1,3,5,10,15 and21 sessions. A training label enters only after its own horizon matures; shorter labels can therefore be eligible before longer ones at the same date.',
        'Shared fitting gives each training date total weight one, divided across its eligible horizons, preventing a date from being counted six times at full weight. Independent fits, shared intercept and the regularized log-horizon design use the same fixed penalties as the primary study. Complete joint training-pair indices, weights and parameter states are saved.',
        'Independent marginal calibration does not identify a coherent joint law. These rows explicitly have joint_claim=false. The separate complete-path reweighting study induces all six marginals from one support and one weight vector; its prefix probabilities are saved as genuinely joint outputs.',
        evidence('multihorizon-calibration-cases.csv.gz','multihorizon-complete-fitted-states.json.gz','multihorizon-paired-intervals.csv','coherent-joint-prefix-marginals.csv.gz'))
    paths=csv('path-model-comparison.csv');pathsummary=paths[paths.horizon.eq(21)&paths.scope.eq('combined')]
    report(12,
        'Complete OHLC paths can be reweighted coherently to the V23 endpoint sign probability. This improves the monthly endpoint CRPS point estimate of the Student-t/GJR bridge from about0.024817 to0.022693, while its range CRPS and volatility-expansion Brier become slightly worse. Endpoint improvement is not sufficient to promote the path law.',
        table(pathsummary,['model','n','brier','terminal_crps','range_crps','rv_mae','expansion_brier','drawdown_crps','up_touch_brier','down_touch_brier']),
        'Three fixed generators are compared at the same protected risk anchor: independent Indian daily candles, a constant-volatility bridge and a Student-t/GJR bridge. Each retains1024 full ordered OHLC sequences per origin. Methods keep original weights, impose the causal-intercept sign, impose V23 shape sign, or move halfway from original to V23 sign. Every event, endpoint, range, RV, drawdown and passage statistic uses that same normalized path-weight vector.',
        'All new arms are labelled09:10 IST. Their08:55 path ingredients are carried forward, and the native probability head enters only at09:10. Paths are saved as float32, scored after exact conversion back to float64, and the maximum quantization error is recorded. This avoids reporting scores from an unretained hidden simulation.',
        'First passage records the first cash session whose high/low crosses the fixed level; non-hits are censored at h+1. Intrabar high-before-low order is not invented. Joint1/3/5/10/15/21 prefix probabilities from the same weighted Student path support are saved separately from independently calibrated marginals.',
        'The matched21/42-session block intervals span plausible gains and losses for many risk measures. Tiny range or RV changes must also be compared with Monte Carlo sensitivity and protected08:55 risk references. No statistically verified all-risk improvement is claimed.',
        '![Joint endpoint and risk tradeoffs](monthly-joint-path-tradeoffs.png)',
        evidence('path-paired-intervals.csv.gz','path-coherence-verification.json','path-generation-receipts.json','path-support-5.npz','path-support-21.npz','coherent-joint-prefix-marginals.csv.gz'))
    report(13,
        scope,
        'The original populations remain265 weekly origins (173 earlier,92 later;53 disjoint windows) and217 monthly origins (141 earlier,76 later;11 disjoint). Every primary candidate supplies a complete law at every original origin. Insufficient calibration history retains the parent probability; ordinary sign-projection heads retain the whole parent law. Threshold arms still retain their declared finite-bin representation even before calibration activates, and conditional shape arms can use their unconditional donor fallback. Active-only and combined comparisons are both saved, so warm-up does not silently alter coverage.',
        '## Weekly original panel',pick(5,['V22/exact_v14','V23/residual_worst_environment','parent','shape_rolling_median_idr','calibration_intercept','conditional_calibration','minimum_distortion_sign_mean']),
        '## Monthly original panel',pick(21,['V22/parent_mixture_foreign_tail',*core]),
        '## Monthly earlier and later cohorts',pick(21,core,'early',cols=['model','n','disjoint_n','brier','crps','accuracy','coverage80','width80']),pick(21,core,'later',cols=['model','n','disjoint_n','brier','crps','accuracy','coverage80','width80']),
        'The full comparison also reports calibration intercept/slope, mean and median return, magnitude MAE, ordinary MAE, RMSE, interval score/coverage/width and tail errors. Direction and distribution ranks remain separate; no new composite score or accuracy-optimized decision threshold is introduced. The best new weekly Brier0.218705 does not beat the actual V23 weekly0.218097 reference.',
        evidence('complete-model-comparison.csv','new-model-ranks.csv','paired-family-intervals.csv.gz','evaluation-stability.csv.gz'))
    ranks=read('shape-sign-null-ranks.json')['rank']
    extra=csv('additional-falsification-cases.csv.gz');deleted=csv('training-episode-exclusion-cases.csv.gz')
    report(14,
        'The V23 monthly discovery survives as a useful retrospective candidate, but V24 does not turn it into independent evidence. Direct family-adjusted comparisons against the V21 parent remain inconclusive. Simple causal calibration does not recover most of the point-estimate gain; timing delays, donor changes and episode concentration limit the claim of new date-specific information.',
        paired(21,['v23_shape','v23_sign_mass','shape_rolling_median_idr','shape_state_volatility_median_idr']),
        '## Direct shape/sign refit and reselection',table(pd.DataFrame([dict(statistic=k,**v) for k,v in ranks.items()])),
        'Before fitting the bounded null family, registered four shapes: expanding, last126, symmetric and volatility-conditioned history. In each of39 synthetic worlds, contiguous21-session blocks of the observed2025+ daily log-return series are permuted without replacement. All overlapping21-session labels are recomputed. Four shape libraries and two causal calibrators are refitted using that world’s prior matured labels; a shape is reselected from earlier matured forecast losses. Each probability is imposed coherently on the original parent atoms by the exact sign projection.',
        'The maximum observed shape gain against the causal intercept is0.011496;26 of39 null worlds match or exceed it, giving the bounded rank fraction0.675. The past-only selected-shape gain is0.009912;23 of39 null worlds exceed it, fraction0.600. These synthetic stationary-block references do not support the discovery. They are not exact randomization p-values under nonstationarity, do not refit inherited V21 models and do not adjust the entire V1–V24 search or all24 shape-map variants.',
        '## Additional challenges',table(extra.groupby('model',as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'))),
        table(deleted.groupby(['omitted_training_episode','model'],as_index=False).agg(n=('day','size'),brier=('brier','mean'),crps=('crps','mean'))),
        'Training-episode exclusion actually removes the stated January/March/June/September2026 donor or calibration-fitting observations and refits the law; it is not merely deletion of test rows. The21-mature-donor library delay differs from the five-issue probability delay. All disjoint calendar phases, both cohorts, leave-month tests, symmetric shapes, random donors, persistent random corrections and the strongest favorable block deletion remain in the record.',
        evidence('shape-sign-null-registration.json','shape-sign-null-summary.csv','shape-sign-null-fitted-states.json.gz','shape-sign-null-recipes.json','training-episode-exclusion-cases.csv.gz','falsification-laws.npz'))
    graph=read('pipeline/dependency-graph.json')['nodes']
    report(15,
        'The repaired core is a forecast-only calculation separated from historical research writers. A verified domestic feature builder feeds the held November V12 phase state and neutral-law pool, then the exact V13 step-quantile interface and V14 formulas. Corporate, positioning and constituent overlays form separate downstream branches with their own required current source transformations.',
        table(pd.DataFrame(graph),['id','requires','source','time','state','transform','replay','current_status']),
        'For the selected V14 weekly model the upstream law is PH_NATIVE_PHASE_MIXTURE; for monthly it is NEUTRAL. The V12 group-balanced expert is a separately retained research branch, not a mathematical input to either selected V14 core. Requiring regeneration of the whole old ensemble for these two cores was unnecessary. Current V21 monthly aggregate positioning uses three positioning inputs, whereas the weekly V21 asymmetry head requires constituent/sector proxies; their blockers should not be confused.',
        'Input timestamps are real retrieval receipts, distinct from observation day and assumed publication eligibility. A dry-run acquired after08:55 cannot be recycled into that day’s09:10 snapshot. Missing current correction inputs have explicit failures and no original identifier is populated with an undocumented approximation.',
        evidence('pipeline/dependency-graph.json','pipeline/frozen-native-configuration-manifest.json','pipeline/current-data-dry-run.json','pipeline/historical-replay.json'))
    configs=pd.DataFrame(read('pipeline/frozen-native-configuration-manifest.json')['configurations'])
    weekly=read('pipeline/current-v14-weekly-dry-run.json');monthly=read('pipeline/current-v14-monthly-dry-run.json')
    report(16,
        'Two original V14 native cores now generate exact current-data dry-run laws. Eight of the ten previously blocked native configurations still depend on current corporate/positioning/proxy corrections that are not yet certified. The V23 monthly shape/sign panel also inherits the unresolved V21 positioning parent. This is a partial operational repair, not a declaration that the whole forward panel is ready.',
        'The domestic builder independently matches403 archived rows across57 native features, including the I03 post-warm-up missingness boundary. It obtains21 read-only domestic daily extensions for the five completed sessions after the freeze. The held November weekly phase state reproduces its archived query laws and generates a genuinely new feature-row law. Neutral-grid reconstruction matches all482 original cases.',
        'The forecast-only V14 formula independently reconstructs all482 original endpoint laws. The monthly current builder additionally matches301 historical rows for13 required feature columns, obtains official index-close and complete four-sector25-minute inputs, recreates the fixed lagged option curves, and fits the exact178-origin domestic design with the verified GJR continuation.',
        table(pd.DataFrame([dict(horizon=5,p=weekly['p'],mean=weekly['mean'],variance=weekly['variance'],classification=weekly['classification']),dict(horizon=21,p=monthly['p'],mean=monthly['mean'],variance=monthly['variance'],classification=monthly['classification'])])),
        'Weekly ATM uses the nearest-expiry source IV; monthly uses the bracketed total-variance interpolation. The one-session option-source lag is before the reference-close day, matching the inherited recipe. Unbracketed constant7/30-day term features remain missing and use the original robust-design imputation. An early engineering dry-run that supplied bracket IV to the weekly branch is preserved as superseded, and exact historical alignment checks were added before the corrected dry-run.',
        table(configs,['horizon','model','current_status','required_unverified_current_inputs']),
        'The remaining work is concrete: rebuild the timestamped issuer/reaction matrix; the complete participant/innovation matrix and five-session smoothing; then replay the V18/V19/V20/V21 corrections and the dependent V22/V23 laws. The restored credential is working; absence of a token is no longer reported as the blocker. The current deliverable does not contain a certified implementation of those fresh overlay matrices.',
        evidence('pipeline/current-domestic-replay.json','pipeline/neutral-replay.json','pipeline/current-option-replay.json','pipeline/current-v14-monthly-dry-run.json','pipeline/current-monthly-training-targets.csv','pipeline/superseded-weekly-bracket-iv-dry-run.json'))
    report(17,
        'Verification distinguishes historical numerical replay, current-data source reconstruction and actual forward issuance. Passing the first two does not retroactively create the third. All new V24 native generation occurred after the original morning cut and is permanently labelled a dry-run.',
        'The independent engine compares complete V14 atom and weight arrays on every original origin, with maximum atom differences recorded in historical-replay.json. The phase and neutral interfaces compare512 exact step inverse-CDF points plus original arithmetic means/standard deviations. Weekly nearest-IV and monthly bracketed-IV alignment are independently checked against archived horizon-alignment rows.',
        'The contract tests cover sign projection with zero atoms, preservation of conditional sign magnitudes, absent sign support, degenerate moment/quantile mappings, convex-hull mean constraints, monotone threshold probabilities, numerical probability ties, future-label poison, missing source/dependency state, post-cutoff sources, changed hashes and pre2025 input rejection. Saved-law verification independently recomputes all new Brier/CRPS scores and checks weighted CRPS against the pairwise formula on a fixed spread of cases.',
        'The issue transport requires a genuine staged classification, the actual09:10 IST issue window, source arrivals by08:55, source/node-replay hashes, verified dependency receipts, concrete law hashes, an official calendar file, the latest completed cash reference, preparation-snapshot identity, unique ordered2026 target sessions and matching horizon lengths. Records use exclusive file creation. The transport intentionally remains closed while downstream nodes are unverified; it is not an end-to-end certified scheduler for the proposed panel. Current source-reconstruction scripts are frozen to the November26 dry-run and require a separately dated preparation run before a later issue.',
        'The market-calendar reference is the [NSE2026 holiday circular](https://archives.nseindia.com/content/circulars/CMTR71775.pdf), including the declared special session and dated amendments retained by the inherited calendar. No2027 issue is authorized. The next ordinary native cut after this research session is November27; its inputs and official calendar must be rechecked at that real cutoff.',
        evidence('verification-receipt.json','contract-test-results.txt','pipeline/replayed-fitted-states.json','pipeline/current-data-dry-run.json','path-coherence-verification.json'))
    opening=ledger['settlements'][0]
    report(18,
        'Preserved all13 earlier issues and the four genuine V23 issues from08:55 on November26. Their original issue records and complete law hashes are unchanged. V24 added no genuine forecast and placed no order. Every one of the ten09:10 native configurations records the missed cutoff instead of a backdated issue.',
        table(pd.DataFrame([{k:opening[k] for k in ['model','issued_at','reference_close','realized_open','realized_gap','p','mean','brier','log_loss','mae','crps']}])) ,
        'The original GIFT gap forecast assigned92.1875% positive probability. The verified NSE opening is25,873.20 against the original25,819.25 close, a+0.208953% gap. Using the original law gives Brier0.006104, log loss0.081346, absolute mean error0.001338 and CRPS0.000971 in return units. Upstox independently confirms the same opening. This settles one opening target, not a weekly/monthly return or a validated forecasting system.',
        'The V5 forecasts targeting November26 remain pending until the original target-session close and18:00 IST outcome guard. The opening mark cannot settle them. The four V23 risk/path/opening laws retain their original classifications and target schedules; their unresolved endpoint/path targets remain unresolved.',
        'The intended deduplicated future panel retains weekly neutral/V14/V23 direction and distribution references; monthly neutral/V21/V23 shape and sign/simple calibration; protected IV/GJR and independent-day/Student paths; and the existing opening reference. New retrospective variants are not silently promoted into that panel. Native panel preparation remains conditional on the explicitly blocked fresh correction layers.',
        evidence('forward-ledger.json','forward/preserved-v23-ledger.json','forward/source-receipts.json','pipeline/current-data-dry-run.json'))
    report(19,
        f"Registered {len(registry['hypotheses'])} materially distinct primary hypotheses at {registry['registered_at_utc']}, before fitting the new law family. The overall number of primary hypotheses remains below12. Nested representations, fallback controls and diagnostics are counted transparently; they are not represented as independent discoveries.",
        table(pd.DataFrame(registry['hypotheses']),['id','mechanism','experiment','primary_metric','negative_controls','budget']),
        'The executed primary endpoint family has59 named complete-law constructions on482 original origins, totaling28,438 laws. This includes unchanged/protected references and controls. There are24 conditional-shape/map branches, six sign/magnitude constructions, threshold/bin variants and fixed calibration/uncertainty controls; these counts are nested within the ten primary hypotheses.',
        'The H10 null method and four-shape reselection family were registered in a separate timestamped receipt before null fitting. Its39 synthetic worlds include direct shape selection and coherent sign reweighting, unlike the earlier residual-only nulls. New evidence remained exposed from prior research, so registration means bounded execution discipline, not a pristine preregistered market experiment.',
        'The first normalized-shape implementation and the early weekly-IV engineering mistake are retained explicitly. Numerical corrections were documented, not hidden as successful trials. The rank diagnostic later rounds probabilities at12 decimals to preserve mathematical ties; this changes only AUC bookkeeping and does not refit forecasts or improve their proper scores.',
        evidence('registration.json','shape-sign-null-registration.json','shape_mapping_implementation_amendment.json','implementation_first_pass/probability-cases.csv.gz','pipeline/superseded-weekly-bracket-iv-dry-run.json'))
    report(20,
        'The machine-readable comparison contains every new endpoint candidate and every recovered same-clock benchmark, with combined, earlier, later, active and original-disjoint summaries. Counts, diagnostic calibration coefficients, Brier, log loss, CRPS, direction accuracy/balanced accuracy/AUC, return and magnitude errors,80% coverage/width, tails and PIT are retained. Raw case tables and complete laws permit different summaries without rerunning a model search.',
        '## Weekly proper-score leaders',table(combined[combined.horizon.eq(5)].sort_values('brier').head(12),['model','n','disjoint_n','brier','crps','mae','magnitude_mae','coverage80','width80']),
        '## Monthly proper-score leaders',table(combined[combined.horizon.eq(21)].sort_values('crps').head(12),['model','n','disjoint_n','brier','crps','mae','magnitude_mae','coverage80','width80']),
        'A shared circular21/42-session block bootstrap uses999 replicates. For each horizon, metric and specified reference, a centered standardized maximum across the complete frozen new family gives a simultaneous interval. Unadjusted paired percentile bounds are shown separately. The family is conditional on these experiments; it is not a joint interval across every metric/horizon/reference and it does not adjust unknown prior discretionary searches.',
        'Protected references are the V21 monthly parent, its V23 shape and sign variants, the causal intercept and the actual V23 weekly direction law. This prevents a new method from being called a winner merely for beating an older weaker label. The53/11 disjoint outcome-window limitation is reflected in saved counts, full phase sensitivity and cautious inference; the265/217 overlapping rows are not treated as independent.',
        '![Monthly paired proper-score comparisons](monthly-calibration-and-shape.png)',
        evidence('complete-model-comparison.csv','paired-family-intervals.csv.gz','new-model-ranks.csv','path-model-comparison.csv','multihorizon-model-comparison.csv'))
    report(21,
        'The saved-law verification checks every one of28,438 new endpoint laws,5,832 recovered benchmark laws and5,208 six-horizon laws. Exact weighted mass, sign probability, means, Brier and CRPS agree with the case records to floating-point tolerance. The verification receipt records independent pairwise CRPS checks, source custody, contract tests and target/chronology guards.',
        'Every primary training receipt records the exact eligible forecast indices, donor rows, snapshot time and latest matured training/donor outcome. All training endpoints precede08:55 and every historical target ends by November17. Foreign donors are not introduced into new primary endpoint calibration; original foreign-source exclusions remain preserved in predecessor artifacts. No pre2025 warm-up or2027 target is imported.',
        'All1024-draw path supports and every reweighting vector are retained. The path verifier checks positivity/normalization and OHLC ordering, reuses the exact saved float32 support, and derives true shared-weight prefix marginals. Numerical sensitivity compares512/1024 support, while preserved V23 controls compare independent1024/4096 draws. These checks audit implementation and simulation, not additional independent market evidence.',
        'Falsification includes both cohorts, all disjoint calendar phases, evaluation-month exclusion, removal of the most favorable h/21/42-origin block, genuine training-episode refits, delayed libraries, symmetric and random donors, persistent random corrections, blocked date-adjustment diagnostics and39 direct shape/sign refit-and-reselection nulls. All negative outcomes are retained.',
        'The native forecast repair remains partial: two exact V14 cores pass current-data dry-runs; fresh downstream overlays are not certified. Pipeline gates retain this failure instead of weakening source or model identity requirements. The original seventeen issues remain intact and only the matured opening target is settled.',
        'Limits remain material: repeatedly exposed data, only11 independent-scale monthly windows, conditional bootstrap assumptions, synthetic-null nonstationarity, inherited parent estimation uncertainty and an incomplete cumulative search denominator. None is removed by more simulation draws or by fitting another calibration head.',
        evidence('verification-receipt.json','contract-test-results.txt','training-receipts.jsonl.gz','shape-sign-null-ranks.json','path-coherence-verification.json','predecessor-custody.csv'))
    report(22,
        'V24 supports continued research on probability-law construction, while leaving the main monthly discovery unconfirmed. The protected V21 parent has monthly Brier0.223819. V23 domestic shape and sign-reweighted atoms retain0.210496; the latter CRPS is0.022751. Fixed causal intercept calibration achieves only0.223708, so the tested simple bias correction does not explain most of the gain.',
        'Date-specific adjustments are not established as new predictive information. The exact hindsight attribution remains57% average and43% date variation, but the improvement is episode-concentrated, a five-date delay is similar, low-dimensional conditional calibrators disappoint, the parent comparison interval spans zero and direct shape/sign null refits do not support the discovery. Distribution shape can exploit an existing location/dispersion state without supplying a new external signal.',
        'The rolling-shape law has a better monthly CRPS point estimate0.022705, only about0.000047 ahead of the protected sign-reweighted law. Its uncertainty interval spans zero. Weekly positioning-conditioned mean/variance shape has CRPS0.010072 versus the original0.010090, while worsening Brier to0.222114. New weekly methods do not beat V23’s actual direction leader0.218097 or establish a new joint direction/distribution winner. Base-rate, threshold, sign/magnitude, mean-preserving tilt, parameter averaging and shared-horizon alternatives remain comparisons with documented failures.',
        'Joint path calibration is coherent but involves risk tradeoffs: the Student path’s endpoint CRPS improves substantially while range/RV/expansion scores do not all improve. The original weekly IV and monthly GJR risk references remain protected. An endpoint calibration success cannot justify promotion of every path statistic.',
        'Operationally, authenticated read-only data retrieval is restored; the57-feature/phase/neutral/V13 interface and both exact V14 current cores now work as late dry-runs. The full ten-model directional chain is not operationally complete: eight dependent configurations and the V23 positioning-derived panel remain gated by fresh overlay input/replay work. November26’s missed09:10 forecasts were not backdated. The original GIFT opening target settled favorably as one genuine observation; V5 end-of-session targets remain pending their guard.',
        'The right classification is retrospective candidate retention with an explicit partial pipeline repair. No new model has independent validation, no forced winner is selected and no trading capital is deployed.',
        evidence('complete-model-comparison.csv','shape-sign-null-ranks.json','pipeline/current-data-dry-run.json','forward-ledger.json','verification-receipt.json'))
    report(23,
        'Finish the remaining current correction inputs first. Reconstruct the V18 timestamped announcement/fundamental/reaction matrix; V19 participant, concentration and innovation state; and V20 five-session smoothing with the original calendar. Replay original correction coefficients and complete laws on historical dates before evaluating new current feature rows. Preserve every current source receipt and fail closed on stale, late or incompletely normalized inputs.',
        'For V21, separate the small monthly three-position-input correction from the weekly constituent/sector-proxy asymmetry head so an unnecessary full stock simulation does not block the monthly parent. Then prepare V22 domestic/foreign-tail and V23 shape/sign transformations from the exact refreshed parents, checking zero mass, donors, timing, laws and model hashes. This work is outstanding in V24, not silently delegated to a future automated process.',
        'At the next eligible real cutoff, refresh the official calendar, completed source vintages and08:55 snapshot; issue only after the full intended panel’s dependencies pass. Keep neutral, protected parents, V23 direction/distribution/shape/sign and simple calibration references distinct but deduplicated. Record actual timestamps and complete laws before seeing targets. Do not turn the present late dry-run into an issue.',
        'Evaluate additional genuine outcomes with predetermined proper-score comparisons. Retain the original5/21 horizons, target guards and December2026 authorization boundary. Preserve the V5 November26 outcome guard at18:00 and the unresolved V23 path/risk targets. Do not create a2027 panel without new authorization.',
        'Statistical follow-up should hold the shape map and bounded calibration design fixed rather than reopen a broad search. Continue monitoring rolling-shape versus original sign-mass CRPS, date-specific information beyond fixed intercept controls, and endpoint-versus-risk tradeoffs under shared path weights. Larger simulations can reduce numerical error only where the saved sensitivity justifies them; they cannot repair the11-window inference limit.',
        'A future study should explicitly model the nonstationary synthetic-null assumptions and retain the cumulative search record. The present bounded nulls are negative evidence, and the first-pass numerical artifacts must stay visible. Any new donor normalization or calibration penalty is a new registered experiment, not a replacement of the current result.',
        evidence('pipeline/frozen-native-configuration-manifest.json','forward-ledger.json','registration.json','shape-sign-null-registration.json','monte-carlo-sensitivity-summary.csv'))
    figures()
    links='\n'.join(f'{i+1}. [V24 {n.replace("_"," ").title()}](V24_{n}.md)' for i,n in enumerate(REPORTS))
    index=f'''# NIFTY V24 research

Conditional probability intelligence, asymmetric return distributions and forecast calibration.

Executed November26,2026 from Git commit d038f744028d656d0c179ffb717ed9eda76e1d6a on branch codex/nifty-v24-research. Primary history remains frozen through November17. All results are research-exposed.

The tested causal intercept correction does not explain most of V23’s monthly probability gain. V23 shape/sign Brier remains0.210496 versus V21’s0.223819. The new rolling-shape CRPS point estimate0.022705 has no established advantage over V23 sign reweighting0.022751. Direct shape/sign nulls and dependence-aware intervals do not establish a new independently validated winner.

Reproduced49,062 V23 and27,911 matched-expert laws. Generated28,438 new endpoint laws,5,208 six-horizon laws and5,784 complete path cases. Completed39 direct null refits/reselections, training deletions, donor delays, paired21/42-session intervals and numerical checks.

Both V14 native cores now pass fresh-data dry-runs after exact historical replay. Eight downstream native configurations still lack certified current corporate/positioning/proxy correction states. The full native panel is not ready. All17 original issues are preserved, the GIFT opening target is resolved, and no forecast was backdated or order placed.

## The23 reports

{links}

## Inspectable evidence

- [Original user brief](MISSION.md)
- [Reproduction instructions](README.md)
- [Original registration](registration.json)
- [All-model comparisons](complete-model-comparison.csv)
- [Paired bounded-family intervals](paired-family-intervals.csv.gz)
- [Complete endpoint laws](probability-laws.npz)
- [Direct shape/sign null ranks](shape-sign-null-ranks.json)
- [Native pipeline status](pipeline/current-data-dry-run.json)
- [Forward ledger](forward-ledger.json)
- [Verification](verification-receipt.json)
- [Integrity manifest](manifest.json)
- [V23 research index](../../../nifty_forecast_v23/2026-11-26/run-001/NIFTY_V23_RESEARCH.md)

![Monthly proper-score gains and uncertainty](monthly-calibration-and-shape.png)
'''
    (OUT/'NIFTY_V24_RESEARCH.md').write_text(prose_spaces(dedent(index).strip())+'\n',encoding='utf-8')
    readme='''# V24 reproduction

Use Python with numpy,pandas,scipy,scikit-learn,joblib,requests,matplotlib,lightgbm,pydantic-settings. This checkout was executed on Python3.14.4 with one BLAS/OMP thread. Exact installed versions are in environment.json. Run from the repository root. Complete data and all prior research remain in their original version folders.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:PYTHONDONTWRITEBYTECODE='1'
C:\\Python3\\python.exe -X utf8 -W ignore -m research.nifty_forecast_v24.verify --final
```

The verification command reads existing results, tests the contracts, rechecks predecessor custody and writes only V24 verification/manifest/code_snapshot outputs. It does not issue a forecast or place an order. Rebuilding reports is `python -m research.nifty_forecast_v24.report`.

The original experiment sequence was common→reproduce→experiment→path_calibration→evidence→falsification→state_archive→numerics. The main statistical writers reject completed result files so a new experiment does not overwrite this run; a real refit requires a separately registered V24 run/output root. The code snapshot, normalized-shape amendment and ten-case delayed-control warm-up amendment preserve the superseded implementations/results. Reports and evidence summaries may be deterministically reconstructed from saved laws and case tables without opening a new model search.

`pipeline replay` independently regenerates482 exact historical V14 laws. `native_current` reconstructs57 native columns, the held November phase law, neutral grids and exact weekly V14 core; `monthly_current` reconstructs the current monthly domestic/GJR core. New sources are GET-only, bounded after November17 through completed November25, written separately in V24. They are current retrievals and never historical09:10 receipts. Read-only authentication resolves the existing environment setting or ignored backend/.env; credentials are never included in artifacts.

`pipeline dry-run` records current ready and blocked nodes. The current acquisition helpers intentionally retain the November26 decision/November25 completed-close vintage; a later decision requires a separately dated preparation/output run rather than relabelling this snapshot. `pipeline issue --snapshot PATH` is an exclusive-write, time/clock/source/calendar/hash/freshness-gated transport for fully verified prepared laws; it is not a scheduler or a replacement for missing corporate/positioning/proxy builders. Never invoke it with a dry-run, fabricated timestamps or incomplete node receipts. No V24 issue was made.

Endpoint NPZ files contain concatenated arithmetic-return atoms and exact normalized weights with zero-based offsets; the case CSV supplies the law index. Saved path files contain cumulative log-relative OHLC, generator/method names, days and every1024-path weight vector. Cast saved float32 support back to float64 for exactly the recorded path scoring. Null-case laws are lossless recipes: original benchmark parent index plus exact saved sign probability and the fixed zero-preserving I-projection. Their synthetic-world labels are not operational predictions.

[Research index](NIFTY_V24_RESEARCH.md)
'''
    (OUT/'README.md').write_text(prose_spaces(dedent(readme).strip())+'\n',encoding='utf-8')
    (SRC/'README.md').write_text('# NIFTY V24 research code\n\nForecast calibration and coherent law experiments. Read the immutable run brief and results before changing an experiment.\n\n[Research index](../../artifacts/nifty_forecast_v24/2026-11-26/run-001/NIFTY_V24_RESEARCH.md)\n\n[Reproduction instructions](../../artifacts/nifty_forecast_v24/2026-11-26/run-001/README.md)\n',encoding='utf-8')
    (ROOT/'NIFTY_V24_RESEARCH.md').write_text('# NIFTY V24 research\n\n[Complete23-report research index](artifacts/nifty_forecast_v24/2026-11-26/run-001/NIFTY_V24_RESEARCH.md)\n\nExecuted2025–2026 probability/distribution experiments and exact V14 core pipeline repair. The full downstream native panel remains explicitly gated. No independent validation claim or live trading.\n',encoding='utf-8')
    import importlib.metadata,platform
    save('environment.json',dict(python=platform.python_version(),platform=platform.platform(),packages={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib','requests','matplotlib','lightgbm','pydantic-settings']}))
    print('Wrote23 source-backed V24 reports, indexes, reproduction instructions and three figures.',flush=True)

if __name__=='__main__':main()
