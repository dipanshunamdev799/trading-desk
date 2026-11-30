"""Bound the V25 experiments before fitting any new model."""
from .common import *
def main():
    if (OUT/'registration.json').exists():return
    brief=Path(r'C:\Users\dipanshu.namdev\.codex\attachments\715a7017-0460-4c12-9a30-30ce42385164\Pasted text.txt')
    (OUT/'MISSION.md').write_bytes(brief.read_bytes())
    hypotheses=[
      ('H01','Prequential daily innovations','Zero/historical/Beta/AR/structural/rth controls; all daily predictive errors formed before outcomes','Daily Brier,CRPS; mean and magnitude separate','8 fixed daily mechanisms; no penalty sweep'),
      ('H02','Likelihood score recursion','Student6 GAS location, scale and joint two-gain update versus static and GJR','Daily log score/CRPS; original5/21 Brier/CRPS','Three GAS specifications; gains bounded and fitted on past only'),
      ('H03','Innovation asymmetry','Gaussian, Student6, skew-Student and prequential empirical standardized innovations','Daily and original-horizon proper scores','Four shape families; fixed asymmetry shrinkage, not selected from full evaluation'),
      ('H04','Persistent external states','Strongly regularized one-factor AR/VAR with joint return/state residual draws','State error and incremental endpoint proper scores','Persistence,mean-reversion,estimated,random/shifted/reversed controls; max4state dimensions'),
      ('H05','Label maturity and efficiency','Equivalent6-input heads learned on1/3/5/21 or date-balanced pooled labels','Original horizons; coefficient/parameter stability','One fixed Ridge125 penalty on normalized per-day returns; direct controls'),
      ('H06','Recursive distribution generation','Fixed state,dynamic volatility,dynamic location,joint evolution and empirical innovations','Original5/21 and true1/3/5/10/15/21 prefixes','At most24 primary recursive/static/control specs,1024draws,common random numbers'),
      ('H07','Predictability decay','Constant versus fixed half-life5 decay versus learned state persistence','Six nonoverlapping path segments and cumulative5/21','Fixed decay,training-only persistence; no retrospectively chosen decay'),
      ('H08','Direct/iterated mixtures','Fixed25% daily law plus75% protected direct reference','Brier,CRPS with same-clock matched parents','At most3 fixed mixture pairs; no learned mixture weight'),
      ('H09','Parameter and simulation uncertainty','16 block-refitted parameter draws held fixed across each path','Brier/log loss/CRPS; Monte Carlo versus estimation spread','1024/4096/16384 draws on6 representative origins,2seeds; no precision-driven model selection'),
      ('H10','Controlled synthetic mechanisms','Eight environments: null,persistent,temporary,scale-only,leverage,latent shifts,breaks,misspecification','Parameter recovery and endpoint probability/distribution/coverage','12 fixed seeds,analytical Gaussian generated-law controls; separate from market evidence'),
      ('H11','Recursive refit/reselection falsification','39 blocked residual/state alignment worlds; refit daily coefficients and state persistence then rerun full recursive forecast','Selected gain versus zero-drift GJR; bounded family only','4 recursive mechanisms;39nulls,512draws common random numbers; not cumulativeV1–V25 adjustment')]
    save('registration.json',dict(registered_at_utc=now(),seed=SEED,hypotheses=[dict(id=a,mechanism=b,experiment=c,metrics=d,budget=e) for a,b,c,d,e in hypotheses],
        bounds=[FIRST,FREEZE],information='Native09:10 primary; existing archived preauction08:55 inputs. Daily labels mature18:00 IST on the completed session; every training label strictly precedes the snapshot.',
        fits='One daily baseline and six-state structural regularized heads; first60 labels warm-up; rolling252 daily memory. Monthly parameter refits for GARCH/GAS; no pre2025 state.',
        future_information='No actual future feature rows enter recursive generation: state held, decayed, excluded or simulated from training-only joint innovations. Structural regression coefficients fixed across path; GAS/GJR states update only with simulated returns.',
        uncertainty='Shared circular21/42session block bootstrap999replicates,centered standardized family bounds separately by horizon/metric/reference; all original53/11 disjoint windows and all phases retained.',
        safety='No broker orders, no pre2025 observations or fitted states, no2027 targets, preserveV1–V24, no backdated issues.',
        novelty='Daily prequential forecast-error library, fitted likelihood-score recursion and matched label-efficiency study; GJR,Kalman,EW Ridge,session decomposition,recursive simulation and state transitions already existed and are controls rather than newly claimed inventions.'))
    print('Registered11 materially distinct V25 hypotheses.',flush=True)
if __name__=='__main__':main()
