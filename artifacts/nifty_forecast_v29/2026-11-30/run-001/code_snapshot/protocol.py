"""Run once, before new feature-target fits; immutable registration and prior inventory."""
from .common import *
import re, gzip

HYPOTHESES=[
('H01','Does newly completed price information improve a fixed endpoint law?',
 'gap_z=log(open/previous_close)/past21 SD; trend_z=log(mark/open)/SD; reversal_z=(mark relative session high/low midpoint)/SD; log_rv_ratio=log(prefix realized variance / past-only same-clock median)',
 '08:55 and four later clocks; previous17:00 exact replay only','5,21 fixed original endpoint',
 'Offset-logistic ridge10 intercept + four named features; separate bias, single-known-move and bounded log-location ridge125 controls',
 'Exact V23 preauction protected_direction law, never relabel native09:10 as08:55; native protected laws compared after09:10',
 'Later information may improve scores; no monotonic improvement assumed','Brier; CRPS; log loss; calibration; coverage',
 'V17 already tested09:25/10:20; new attribution uses common price numeraire and exact no-update rebasing'),
('H02','Does the opening gap lead to continuation or reversal?',
 'Actual gap, first5/15/30/60 minute log returns; past-only gap20/80 percentiles; GIFT/global sign agreement; no same-day breadth snapshot',
 '09:25,10:20,12:30,15:00 only when prefix completed','remaining regular session, next overnight, next full session,5,21',
 'Fixed ridge125 log-return regression; one signal at a time with intercept/past return/SD controls',
 'Identical price/SD-only baseline; exact248 GIFT opening audit separately',
 'No imposed continuation sign','return MSE; sign Brier; group counts and paired intervals',
 'Gap models existedV17/V19; new fixed incremental lifetime and chronological state audit'),
('H03','Do direction and risk information have different lifetimes?',
 'gap_z,GIFT expected_gap/SD,foreign_sd,allEQ_advance,domestic_rotation_finance,trend_z,log_rv_ratio,iv_prev; one source addition at a time',
 '08:55 and10:20; unavailable current gap/trend excluded08:55','1,2,3,5,10,15,21 cumulative; excludingfirst; bands1,2,3,4-5,6-10,11-15,16-21; DesignB fullfuture sessions starts next day',
 'Logit offset historical frequency ridge10 for sign; log-variance ridge125 with lognormal residual correction for risk',
 'Matched controls using prior return, trailingSD, prior5return; no protected-parent victory inferred from auxiliary scores',
 'Lifetime can be unstable; never force an exponential half-life','Brier,returnMSE,mean-variance QLIKE',
 'V25 daily aggregation/V28 risk curves are known; new direction curves and exclusion/clock contrasts'),
('H04','Do adjacent-clock revisions contain incremental information?',
 'Common-reference delta p,mean,median,CRPS,width,RV; delta known_move from previousclock; persistence and train-only magnitude tertiles',
 '08:55→09:25→10:20→12:30→15:00','same original5/21 endpoint',
 'Adjacent revision attribution plus a ridge10 logistic head with priorclock p offset and delta known_move feature',
 'Previousclock law carried unchanged in endpoint-price units and rebased to new mark',
 'Revision justified only if paired proper scores improve','Brier identity 2*delta_p*(y-p_old)-delta_p²; CRPS; revision calibration slope; distribution and risk change',
 'Forecast overlays existed; V29 new adjacent-clock same-event revision attribution'),
('H05','Can uncertainty predict errors beyond probability near50%?',
 'Base p,p*(1-p),width80; challenger adds standardized-feature OOD distance, family disagreement,clock disagreement, last20 matured calibration residual mean',
 '08:55 and each laterclock; fit each clock separately','5,21 matured-parent outcomes',
 'Chronological ridge20 prediction of realized Brier loss, plus separate CRPS-error model; train-only features/scales',
 'Confidence/width-only error predictor',
 'No assumed confidence ordering','MSE of future Brier/CRPS-error predictions; conditional proper scores/coverage; reliability diagrams',
 'V9/V23/V24 error warnings and confidence tests are replay context; new clock-disagreement addition'),
('H06','Does meaningful family diversity improve reliability or pooling?',
 'Four exact preauction families: V17/clock_structural domestic,V21/anchor_asymmetry corporate,V21/anchor_aggregate_position positioning,V22/direct_factor_only offshore; these share data and are not statistically independent',
 '08:55; clock disagreement fromH01 separately afteropen','5,21 original endpoints',
 'Equal law mixture, quantile-median law, frozen-parent law, chronological nonnegative ridge-probability pool projected onto parent; randomized date-block family labels control',
 'Exact preauction protected_direction; native stronger reference separately',
 'Consensus need not be superior','Brier,CRPS,log loss; disagreement/error associations conditional on confidence and width',
 'Pooling itself is replayV11–V14/V23; only interaction with revision/reliability is new'),
('H07','Does chronological informational selection retain more reliable cases?',
 'FrozenH05 predictedBrier error; confidence-only control; OOD and disagreement diagnostics',
 '08:55 and four laterclocks','5,21',
 'Retain risk below expanding historical predicted-risk quantiles for predetermined100/90/80/70/60% nominal coverage; minimum40 matured forecasts',
 'Same-clock all forecasts and matched confidence-only selection; report actual coverage',
 'No presumed risk-coverage monotonicity','Retained Brier,CRPS,log loss,accuracy,coverage,intervalwidth; retained-v-rejected paired date contributions',
 'Earlier gating/selective warnings existed; new clock-conditional risk-coverage audit, no trading gate'),
('H08','Are updated multihorizon laws coherent and risk revisions useful?',
 'Observed buffered price prefix and past same-clock variance share; Gaussian baseline1024 common paths; IV/GJR controls retained',
 '08:55 plus09:25/10:20/12:30/15:00','same-target1/3/5/10/21; remainingtoday separately; primary5/21',
 'One common-scenario Gaussian law; conditional bridge today close=m+sqrt(1-fraction)*original firstclose; subsequent daily increments unchanged; complete OHLC prefix/suffix union',
 'Exact unchanged Gaussian EGARCH, weekly rawIV, monthly Student/GJR; no pooled independent endpoint law called a joint law',
 'Same-day information may improve near-term risk; not assumed monthly','RVCRPS,MAE,QLIKE,expansion/contraction; range/DD/touch; coherence identities; endpointCRPS',
 'V17 unknown-suffix paths andV27 first-hour risk are known; new four-clock common-scenario coherence audit')]

def main():
    if (OUT/'registration.json').exists():raise RuntimeError('Registration exists; preserve it')
    # Record everything previously preserved, including untracked research, without changing it.
    rows=[]
    for prefix in ['artifacts/nifty_forecast_v24','artifacts/nifty_forecast_v25','artifacts/nifty_forecast_v26','artifacts/nifty_forecast_v27','artifacts/nifty_forecast_v28','research/nifty_forecast_v24','research/nifty_forecast_v25','research/nifty_forecast_v26','research/nifty_forecast_v27','research/nifty_forecast_v28']:
        for p in sorted((ROOT/prefix).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and 'forward_runtime' not in p.parts:rows.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    write('audit/predecessor-hashes-before.csv',pd.DataFrame(rows))
    # Read every V28 linked local payload in full. Numeric arrays/tables parsed rather than dumped to stdout.
    inventory=[]
    for p in sorted(V28.rglob('*')):
        if not p.is_file():continue
        b=p.read_bytes();r=dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        if p.suffix=='.npz':
            with np.load(p,allow_pickle=False) as z:r['contents']=';'.join(f'{k}:{z[k].shape}' for k in z.files)
        elif p.name.endswith(('.csv','.csv.gz')):
            t=read_csv(p);r['contents']=f'{len(t)} rows; '+','.join(t.columns)
        elif p.suffix=='.json':
            a=json.loads(b);r['contents']=f'{type(a).__name__}; entries={len(a)}'
        else:r['contents']='full byte/text read'
        inventory.append(r)
    write('audit/v28-complete-artifact-inventory.csv',pd.DataFrame(inventory))
    hyps=[]
    for id,q,features,clock,horizon,model,parent,effect,metrics,novelty in HYPOTHESES:
        hyps.append(dict(id=id,question=q,features=features,clock=clock,horizon=horizon,model=model,parent=parent,expected_effect=effect,metrics=metrics,novelty=novelty,
          practical_threshold='Brier .002; endpoint CRPS .0001; annualizedRV CRPS .0005; auxiliary MSE/error-prediction relative reduction5%; varianceQLIKE .01',
          later='Positive same-metric gain in original later cohort; no later selection',block21='Paired date-clustered circular-block95% lower bound>0',block42='Same rule block42',
          phases='At least60% of available disjoint phase gains positive at each primary horizon',
          null='99 worlds: common date block21/42 residual permutations; repeat all registered clock/model/horizon choices within track; conditional on fixed upstream parents',
          reselection='Use maximum standardized paired improvement across every eligible registered arm/clock/horizon; no winner-only null',
          pass_fail='All aggregate,later,bothblocks,phase,practical,calibration,distribution,null,timing,strongparent gates required; otherwise NO PROMOTION—EXPLORATORY ONLY; deployment forbidden even if all gates pass'))
    save('registration.json',dict(registered_utc=now(),max_primary_hypotheses=8,hypotheses=hyps,
       immutable=True,primary_bounds=['2025-01-01','2026-11-17'],postfreeze_last='2026-11-27',
       clocks=dict(buffer='One full minute: only bars close<=decision-1minute; no same-minute incomplete bar',previous1700='Exact archived previous17 law and prior-session prices only',native0910='Protected native references retain09:10; not certified08:55'),
       designs=dict(A='Original endpoint i+h-1 at all clocks; common event P_endpoint>P_previous_close. Also rebase full law to clock mark for current-reference outputs.',B='h full future sessions i+1,...,i+h; return mark→close(i+h) explicitly includes remaining current interval; additionally close(i)→close(i+h) excludes it. Remaining today separate.'),
       estimation=dict(min_matured=40,max_memory=252,penalties='Logistic10; return/logvariance125; error20',missing='Training medians only; authentic absent clocks excluded; unavailablevolume/VWAP/intradaybreadth not fabricated'),
       controls=['exactno-update rebasing','bias','knownmoveonly','location','neutral','historical','delay5','same-dateblock randomized families/features','future source poison','exactduplicate invariance'],
       null_worlds=99,bootstrap_repetitions=999,blocks=[21,42],no_orders=True,no_operational_issues=True,no_scheduler_changes=True,
       cumulative_research_exposure='V1–V28 and this entire frozen tape already examined; null ranks are conditional diagnostics, not pristine holdout evidence'))
    mission=Path(r'C:\Users\dipanshu.namdev\.codex\attachments\a27e4380-1bde-43d9-b48e-652c8b18932d\Pasted text.txt')
    target('MISSION.md').write_text(mission.read_text(encoding='utf-8'),encoding='utf-8')
    write('audit/novelty-matrix.csv',pd.DataFrame([dict(id=x['id'],question=x['question'],novelty=x['novelty'],parent=x['parent']) for x in hyps]))
    print('Registered eight hypotheses before new fits/scores; predecessor entries',len(rows),'V28 files fully inspected',len(inventory),flush=True)

if __name__=='__main__':main()
