from .common import *

def main():
    assert not (OUT/'registration.json').exists()
    novelty=[
      dict(id='H1',prior='V24–26 shape/sign constraints; V30 H5 changes paths with sign masses fixed but arithmetic means unconstrained; V30 H6 tail tilt is not semivariance allocation',new='One affine probability tilt toward downside share, orthogonal to joint sign-cell masses and arithmetic means at5/21; compare same signal under nested constraints'),
      dict(id='H2',prior='V30 sign/mean-preserving tail weights did not fix expected variance; flat/historical term controls fixed time allocation budget',new='Additional exact expected variance constraints at5/21 isolate upside/downside allocation, not total risk level'),
      dict(id='H3',prior='V30 upside lead trades against downside, no qualified candidate; completed Gaussian stronger monthly control',new='Conditional transfer gate after H1/H2 only; total RV practical gain .0005, endpoint/downside/calibration protected; secondary tails cannot select candidate')]
    write('audit/novelty-matrix.csv',pd.DataFrame(novelty))
    reg=dict(registered_utc=now(),primary_hypotheses=novelty,scope=['2025-01-01','2026-11-17'],population='Original265weekly/217monthly; originalearly/later;15:00eligible263/217;18:15265/217. PrimaryCnextfullsessionsi+1..i+h. No2027.',construction='Single primary bounded affine scenario reweighting. stat=down21/(down21+up21)-.5. Orthogonally residualize onto four joint5/21 sign indicators and standardized arithmetic endpoint returns5/21; budget version adds expected annualized variance5/21. Normalize residual by maxabs. w=(1+gamma*t)/N, |gamma|<=.5. Rank-deficient SVD projection allowed, no relaxed moments; residual infeasible or tolerance failure -> exactparentfallback. Support/OHLC unchanged.',constraints=dict(sign_cells=1e-10,arithmetic_means=1e-10,expected_variance=1e-10,minimum_weight_ratio=.5),features=['past21 daily downside variance share minus .5, excludes current session at both clocks','signed known_move squared / trailing_sigma squared, clipped[-4,4], snapshot cutoff14:59 at15 or current completed18:00 eligible at18:15','inherited asof08:55 iv_skew; no fresh intraday optionquotes'],head='One shared C21 downside-share residual head per parent/clock. Ridge125 incl intercept regularization as inherited V29; training-only robust transform, halfshrink. Min40 matured originalparent forecastcases, max252. gamma=.5*tanh(.5*predictedshare_residual/max(direction_share_slope,.01)). No hyperparameter/feature search. Same prediction used in signonly,mean/sign,budget controls. Fallback parent until40. Fit labels mature18:00; origin<decisionday.',normalization='Before any scoring, freeze per-horizon up/down scales as median annualized semivariance of all full2025 windows ending by2025-09-30, floor1e-6; every evaluation origin starts after this. Same scales across parent/clock/model. Primary joint=.5*(upCRPS/upscale+downCRPS/downscale). Energy uses Euclidean distance on same normalized pair.',practical=dict(joint_score=.01,energy=.01,marginal_semivariance='1% of frozen side scale; rawthreshold saved before fit',rv_crps=.0005,endpoint_crps=.0001),parents='15:00 exactV30Gaussian and rawIVCpaths;18:15 exactordinaryrefreshedGaussian plusrawIV. StaleGaussian18 retained exploratory. Each candidate must also beat strongest eligible alternative parent on same dates (rawIVweekly;Gaussianmonthly,refreshedat18).',arms=['parent','V30_sign_asymmetry_replay','V30_unconstrained_transform_engineering','sign_only','mean_sign','budget','fixed_mean_sign_gamma+.25','fixed_budget_gamma+.25','historical_mean_sign_allmatured','rolling_mean_sign_last60matured','random_timing_mean_sign_frommaturedpast','symmetric_mirror_secondary','shareonly_symmetric/historical/rolling_secondary'],acceptance='ForH1mean_sign/H2budget: jointgain>=.01,aggregate/laterpositive,both21/42circularblock95%lowerbounds>0,>=60%phasespositive; beat strongesteligibleotherparent and fixedownconstraintgamma+.25 with practicaljointgain and positive21/42lowerbounds; beat historicalrollingallocation on jointpointscore; energy nonworse; downsideCRPSdeterioration<=1%frozenscale;endpointCRPSdeterioration<=.0001;80%sidecoverageabsoluteerror mayworsen<=.02; sign/mean exact andbudgetexactwhereapplicable; conditionalreselectionrank<=.05. H3onlyafterH1/H2pass:RVgain>=.0005,bothblocklowerbounds>0,later>0,endpoint/downside/calibrationguardrails. Atmostonecandidate maxjointgain amongpassingH1/H2 plusH3; elseNO_CANDIDATE_QUALIFIES.',uncertainty='999circularblockreplicates length21and42,paired,seed313011; originalsessionpositionmodhphases; matchedcohorts.',null='99common21/42alternating-dateblockconditionalresidualpermutationworlds; upstreamscenariolaws/constraintdirections/calibrationscalesfixed. Refit actualridgehead andnormalizers withmaturitymask, repeatchoicesoverall4eligibleparentclockcells×2horizons×2primaryconstraintarms; no featurechoice exists. Recomputehistorical/rolling/randomcontrols fromnullmaturedlabels whereused. Rankmaxjointgain perhypothesis andglobal, notprobabilityofvalidity.',secondary='C1/2/3/10; bands1,2–3,4–5,6–10,11–21; tailsendpoint±2%weekly±5%monthly;touch±1.5%weekly±4%monthly. CloseDDlowerbound,OHLCenvelopeupperbound. Preserve support and varianceidentity. Energy diagnostic does not create second selector.',convergence='Predeclared every50thoriginalorigin; nested512/1024/2048draws. Keep trainedheadfixed, reconstructconstraintdirection perpanel; exactrefreshedsimulator process/donors fixed.',attribution='ReplayV30 pathtransform andsignweights exactly; quantifymean5/21,jointsign,variance/up/down,skew/tails/quantiles. Compare nestedconstraints and diagnostic mean shifts; no causal fraction inferredfromobservational correlation.',prospective='Protocolonly, no operationalissue. Postfreezealreadyexposed notpristineholdout. Remaining2026 insufficient independentmonthlyevidence; no2027targets.',no_operations=True)
    save('registration.json',reg)
    mission=Path(r'C:\Users\dipanshu.namdev\.codex\attachments\6531303f-3ca3-439d-a1a5-e8d9bfaa9d4f\Pasted text.txt').read_text(encoding='utf-8');target('MISSION.md').write_text(mission,encoding='utf-8')
    inv=[]
    for v in range(24,31):
      for prefix in [f'artifacts/nifty_forecast_v{v}',f'research/nifty_forecast_v{v}']:
       for p in sorted((ROOT/prefix).rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and 'forward_runtime' not in p.parts:inv.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    write('audit/predecessor-before.csv',pd.DataFrame(inv))
    # Fully read/parse the sealed predecessor, including every narrative and law container.
    inspected=[]
    for p in sorted(V30.rglob('*')):
      if not p.is_file():continue
      b=p.read_bytes();kind='payloadread'
      if p.suffix=='.md':text=b.decode('utf-8');kind=f'complete narrative {len(text)} chars'
      elif p.suffix=='.json':json.loads(b);kind='JSONparsed'
      elif p.name.endswith(('.csv','.csv.gz')):a=read_csv(p);kind=f'table {a.shape}'
      elif p.suffix=='.npz':
       with np.load(p) as a:kind=';'.join(f'{k}:{a[k].shape}' for k in a.files)
      inspected.append(dict(path=p.relative_to(ROOT).as_posix(),inspection=kind,sha256=hashlib.sha256(b).hexdigest()))
    write('audit/V30-complete-inventory.csv',pd.DataFrame(inspected))
    m=read_csv(V30/'database/daily.csv',index_col=0);r=m.daily_log.to_numpy();scales=[]
    for h in HORIZONS:
      vals=[]
      for end in range(h,len(m)):
       if m.index[end]>'2025-09-30':break
       rr=r[end-h+1:end+1];vals.append([252*np.mean(np.maximum(rr,0)**2),252*np.mean(np.minimum(rr,0)**2)])
      su,sd=np.maximum(np.median(vals,axis=0),1e-6);scales.append(dict(horizon=h,up_scale=su,down_scale=sd,up_practical=.01*su,down_practical=.01*sd,calibration_last='2025-09-30',n=len(vals)))
    write('registration-frozen-scales.csv',pd.DataFrame(scales))
    print('V31 three hypotheses registered; predecessor entries',len(inv),'V30 inventory',len(inspected),flush=True)

if __name__=='__main__':main()
