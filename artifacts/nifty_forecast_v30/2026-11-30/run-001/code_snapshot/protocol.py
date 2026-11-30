from .common import *
import gzip

DESIGNS=[
('H1','Completely future risk update','log(prefix minute variance / past same-clock median), known_move²/pastSD², negative known_move indicator','Bounded common logvariance correction: ridge125 to log(actual future variance / parent expected variance), half shrink, clip[-.5,.5]','V17 suffix/V27 state substitution/V29 nowcast known; new C-only labels on exact strongest risk parents'),
('H2','Future variance term structure','H1 features; early(1:5) vs late(6:21) future logvariance ratio residual','H1 amplitude plus ridge125 half-shrunk front/back tilt clipped±.35; time tilt t(k)=1-2*k/20; joint sign-cell mass preserved','V25 aggregation/V28 decay known; new future-band targets and exact parent conditioning'),
('H3','Shock propagation','H1 shock amplitude; past60-session log HF variance AR1 clipped[0,.9]','Compare persistentH1, first-future-only, fixedrho.5 and pastAR geometrically decaying corrections; reselect all actual choices in nulls','V28 decay methods replay; genuinely different C-only target; no novel decay method claim'),
('H4','Implied-realized disagreement','log((iv_prev²/252)/parent firstfuture expected r²), iv_term, iv_skew; carried08:55 EOD-derived inputs','Same bounded ridge125/half shrink/±.5 logvariance head asH1; no fresh options quotes or risk-neutral physical equivalence','V12 options/V27IV known; new C-only conditional physical calibration versus exactIV/Gaussian'),
('H5','Future downside/upside asymmetry','H1 features; target log((future downside meanr²+1e-8)/(upside+1e-8)) minus parent ratio','Ridge125 half-shrink; opposite sign incremental scales exp(±.15*tanh(pred)); exact parent joint5/21 sign-cell masses preserved','V24–26 geometry known; future-only semivariance target; no-leverage remains exposed control'),
('H6','Mean/direction-preserving conditional shape and direction-neutral risk','H1 delta; bounded tail tilt gamma=.25*tanh(delta); abs future21 logreturn standardized by parent SD','Exponential tail tilt with exact parent arithmetic means and sign probabilities at5/21 held by four-constraint entropy projection; fixedgamma.25 and randomizedgamma controls; mirrored parent/update risk audit','V24shape/signprojection known; new C-only tail weighting on protected parents with mean/sign constraints; mirroring itself replay')]

def main():
    if (OUT/'registration.json').exists():raise RuntimeError('Already registered')
    prior=[]
    for v in range(24,30):
        for prefix in [f'artifacts/nifty_forecast_v{v}',f'research/nifty_forecast_v{v}']:
            for p in sorted((ROOT/prefix).rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts and 'forward_runtime' not in p.parts:prior.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size))
    write('audit/predecessor-before.csv',pd.DataFrame(prior))
    inv=[]
    for p in sorted(V29.rglob('*')):
        if not p.is_file():continue
        b=p.read_bytes();detail='full payload read'
        if p.suffix=='.json':json.loads(b);detail='JSON parsed'
        elif p.name.endswith(('.csv','.csv.gz')):t=read_csv(p);detail=f'{len(t)} rows; '+','.join(t.columns)
        elif p.suffix=='.npz':
            with np.load(p,allow_pickle=False) as z:detail=';'.join(f'{k}:{z[k].shape}' for k in z.files)
        inv.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),inspection=detail))
    write('audit/v29-complete-inventory.csv',pd.DataFrame(inv))
    hyps=[dict(id=i,question=q,features=f,model=m,novelty=n,target='C: next fullsessions i+1..i+h, excludes current day entirely; primary5/21, others exploratory',clock='Primary15:00 and completed18:15; early09:25/10:20/12:30 exploratory; premarket08:55/native09:10 exact references',parent='ExactV26GaussianEGARCH and exactV28rawIVStudent6 coherent paths; separate parent for each contrast',sample='Original265weekly/217monthly intended origins; C matured targets only; unscoreable final origins explicitly excluded; min40 maturedparent cases, max252, exact fallback',practical='RVCRPS .0005; endpointCRPS .0001; semivarianceCRPS1e-5; band meanvariance QLIKE .01; logloss nonworse;80%coverage error may worsen at most.02; sign masses1e-10 and H6means1e-8',falsification='no update, firstonly, fixeddecay, random/delay controls, fixedshape, constantvariance/historicaltermstructure, mirror signneutral baseline',null='99 common date21/42-block conditional worlds; refit actual heads and repeat actual choices over2parents,2clocks,2primaryhorizons and registered arms; upstream parents fixed',pass_fail='Aggregate practical gain,latergain>0,both21/42paired95% lowerbounds>0,>=60% disjointphasespositive,calibration/distribution preserved,conditionalmax rank<=.05,no timing failure; all required. NO PROMOTION regardless.',reselection='Max practical-standardized improvement across every eligible primary choice in each hypothesis; global diagnostic separate') for i,q,f,m,n in DESIGNS]
    save('registration.json',dict(registered_utc=now(),hypotheses=hyps,max_primary=6,primary_bounds=['2025-01-01','2026-11-17'],models='Small fixed designs; no tuning grid',A='Original windowi..i+h-1, partlyobserved; original close-to-close squared-return target',B='Remaining today mark→officialclose, theni+1..i+h-1; segment squared return variance. Never subtract prefix² from daily².',C='Exactlyhwhole future cashsessionsi+1..i+h; reference currentofficialclose is not yet known intraday, but futureincrements are forecast randomvariables',HFQV='Separately additive minuteQVdiagnostic; not mislabeled as dailyCTCsquare or forecastfromOHLCalone',clocks='Minuteclose<=decision-1min; completed18:15 uses current completeOHLC/minutes; optionsstillcarried08:55 vintages',simulation='1024 common scenarios extended22sessions with original21drawpanel prefix intact; full22neededforC21; 512/1024 nested sensitivity and2048 convergenceonpredeclared every50th origin',candidate_rule='Atmostone. Freeze highest meanC-onlyRVCRPS practical-standardized gain onlyifallgatespassatboth5/21 againsteachprotectedparentatoneprimaryclock; else explicitNO_CANDIDATE. No forecastissuance.',prospective='Protocolonly; no neworigin forecast is recorded/issued byV30. Previouslyexamined postfreeze data notholdout. No2027 targets.',no_operational_writes=True))
    write('audit/novelty-matrix.csv',pd.DataFrame(hyps)[['id','question','novelty','parent','target']])
    target('MISSION.md').write_text(Path(r'C:\Users\dipanshu.namdev\.codex\attachments\6831ce4f-74c3-4b77-99b8-a3ccb895eddd\Pasted text.txt').read_text(encoding='utf-8'),encoding='utf-8')
    print('Six hypotheses registered before new fits/scores',len(prior),'predecessor entries',flush=True)

if __name__=='__main__':main()
